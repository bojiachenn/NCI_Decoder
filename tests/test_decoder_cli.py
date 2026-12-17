"""Drive Decoder.mode_1() (file mode) end-to-end on temp log files.

input() and clear_terminal are monkeypatched, cwd is a temp dir (mode_1 writes
NCI_output/<name>_d.txt relative to cwd), same approach as
web/scripts/gen_log_golden.py.
"""
import builtins
import contextlib
import io

import pytest

import Decoder
from nci_decoder import Decoder_Main

# NXP HDLL frames (2-byte header + op code + payload + CRC-16-CCITT-FALSE), see Nxp_pkg/__ctrl__.py HDLL()
HDLL_GET_VERSION_CMD = "0004F10000006EEF"   # sets HDLL_CMD = 'F1'
HDLL_DL_OK_RSP = "0004000000008716"         # DL_OK: decoded according to the previous op code


def _nxp_line(direction, hex_str):
    tag = "NxpNciX" if direction == "TX" else "NxpNciR"
    return f"10-15 12:00:00.000  1234  5678 D NxpNciX : {tag}: len = {len(hex_str)//2} > {hex_str}\n"


def _run_mode_1(monkeypatch, tmp_path, paths, vendor="Nxp", filt="remain_all"):
    answers = iter([str(p) for p in paths] + ["-1"])
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(builtins, "input", lambda *a: next(answers))
    monkeypatch.setattr(Decoder, "clear_terminal", lambda: None)
    monkeypatch.setattr(Decoder, "config", {"vendor": vendor, "chip_model": "None", "filter": filt})
    with contextlib.redirect_stdout(io.StringIO()):
        Decoder.mode_1()


def _output(tmp_path, name):
    raw = (tmp_path / "NCI_output" / (name + "_d.txt")).read_bytes()
    return raw.decode("utf-8")   # must be valid UTF-8 (raises otherwise)


@pytest.fixture(autouse=True)
def _reset_nxp_state():
    Decoder_Main.reset_state("Nxp")
    yield
    Decoder_Main.reset_state("Nxp")


def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def test_non_ascii_passthrough_line_preserved_and_output_is_utf8(monkeypatch, tmp_path):
    marker = "中文測試 ✓ kaomoji (o´∀`o) 日本語"
    log = _write(tmp_path, "a.log", f"plain line {marker}\n" + _nxp_line("TX", "20000101"))
    _run_mode_1(monkeypatch, tmp_path, [log])
    out = _output(tmp_path, "a.log")
    assert f"plain line {marker}" in out.splitlines()
    assert "CORE_RESET_CMD" in out
    assert "Error" not in out


@pytest.mark.parametrize("filt", ["   ", "\t"])
def test_whitespace_only_filter_from_config_keeps_all(monkeypatch, tmp_path, filt):
    log = _write(tmp_path, "b.log", "some other line\n" + _nxp_line("TX", "20000101"))
    _run_mode_1(monkeypatch, tmp_path, [log], filt=filt)   # used to raise IndexError
    out = _output(tmp_path, "b.log")
    assert "Filter: ['remain_all']" in out
    assert "some other line" in out
    assert "CORE_RESET_CMD" in out


def _two_file_hdll_run(monkeypatch, tmp_path):
    f1 = _write(tmp_path, "f1.log", _nxp_line("TX", HDLL_GET_VERSION_CMD))
    f2 = _write(tmp_path, "f2.log", _nxp_line("RX", HDLL_DL_OK_RSP))
    _run_mode_1(monkeypatch, tmp_path, [f1, f2])
    return _output(tmp_path, "f1.log"), _output(tmp_path, "f2.log")


def test_state_reset_between_files(monkeypatch, tmp_path):
    out1, out2 = _two_file_hdll_run(monkeypatch, tmp_path)
    assert "DL_GET_VERSION" in out1
    assert "DL_STATUS_OK" in out2
    # with the default pre-op ('00') DL_OK has no version fields
    assert "HW version" not in out2
    for out in (out1, out2):
        assert "Error" not in out


def test_state_leaks_between_files_without_reset(monkeypatch, tmp_path):
    # Control: proves the test above actually exercises cross-file state.
    monkeypatch.setattr(Decoder_Main, "reset_state", lambda vendor: None)
    _, out2 = _two_file_hdll_run(monkeypatch, tmp_path)
    assert "HW version" in out2


def test_unexpected_error_restores_stdout_and_continues(monkeypatch, tmp_path):
    bad = _write(tmp_path, "bad.log", "line one\nline two\n" + _nxp_line("TX", "20000101"))
    good = _write(tmp_path, "good.log", _nxp_line("TX", "20000101"))
    real = Decoder.log_profiles.extract_candidate
    calls = {"n": 0}

    def boom(line, profile):
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("boom")
        return real(line, profile)

    monkeypatch.setattr(Decoder.log_profiles, "extract_candidate", boom)
    answers = iter([str(bad), str(good), "-1"])
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(builtins, "input", lambda *a: next(answers))
    monkeypatch.setattr(Decoder, "clear_terminal", lambda: None)
    monkeypatch.setattr(Decoder, "config", {"vendor": "Nxp", "chip_model": "None", "filter": "remain_all"})
    console = io.StringIO()
    with contextlib.redirect_stdout(console):
        Decoder.mode_1()
        assert Decoder.sys.stdout is console    # not left pointing at bad.log_d.txt
    text = console.getvalue()
    assert "failed while decoding" in text and "RuntimeError: boom" in text
    assert "line one" in _output(tmp_path, "bad.log")      # partial output flushed + file closed
    assert "CORE_RESET_CMD" in _output(tmp_path, "good.log")  # next file still decoded



_ST = "07-06 09:54:12.3{:02d}   843  4342 D StNfcHal: {}"


def test_mode_1_never_drops_hex_of_undecodable_or_unfinished_packets(monkeypatch, tmp_path):
    st = _write(tmp_path, "st.log", "\n".join(_ST.format(i, s) for i, s in enumerate([
        "(#00001) Tx 20 00 01 01 02",        # longer than declared
        "(#00002) Tx 20 04 06 03 01 01 02",  # restarted before complete
        "(#00002) Tx 20 00 01 01",
        "(#00003) Rx (hidden)",              # restarted hidden packet
        "(#00003) Rx 40 00 01 00",
        "(#00004) Rx 61 05 0a 01 02",        # hidden segment over a visible fragment
        "(#00004) rx (hidden)",
        "(#00005) Rx 61 05",                 # header incomplete at EOF
        "(#00006) Rx",                       # nothing at EOF
        "(#00007) Rx 61 05 0a 01 02 03 04 05",  # lowercase, incomplete at EOF
        "(#00008) Rx (hidden)",              # visible continuation of a hidden packet
        "(#00008) rx 40 00 01 00",
        "(#00009) rx (hidden)",              # hidden packet with visible parts, then restarted
        "(#00009) rx 03 04",
        "(#00009) Rx 40 00 01 00",
    ])) + "\n")
    nxp = _write(tmp_path, "nxp.log", "08-21 06:14:35.850   628  4212 I NxpNciR : len =   5 > 6105050102\n")
    _run_mode_1(monkeypatch, tmp_path, [st], vendor="St")
    _run_mode_1(monkeypatch, tmp_path, [nxp], vendor="Nxp")
    lines = _output(tmp_path, "st.log").splitlines()
    assert lines[4:7] == ["07-06 09:54:12.300  DH --> NFCC  << ERROR_UNKNOWN_DATA >>  2000010102",
                          "Error: Unknown raw data!", "#end"]
    for want in [
        "[INCOMPLETE: packet #00002 restarted before reaching its declared length (7 of 9 byte(s), raw 20040603010102)]",
        "[REDACTED: packet #00003 payload hidden by HAL]",
        "[REDACTED: packet #00004 payload hidden by HAL, visible segment(s) (5 byte(s), raw 61050A0102)]",
        "[INCOMPLETE: packet #00005 never reached its declared length (2 byte(s), raw 6105)]",
        "[INCOMPLETE: packet #00006 never reached its declared length (0 byte(s))]",
        "[INCOMPLETE: packet #00007 never reached its declared length (8 of 13 byte(s), raw 61050A0102030405)]",
        "[REDACTED: packet #00008 payload hidden by HAL, visible segment(s) (4 byte(s), raw 40000100)]",
        "[REDACTED: packet #00009 payload hidden by HAL, visible segment(s) (2 byte(s), raw 0304)]",
        "Total 12 matche(s) in the file.",
    ]:
        assert want in lines
    assert sum("#00004" in line for line in lines) == 1   # one packet, one line
    assert _output(tmp_path, "nxp.log").splitlines()[4:7] == [
        "08-21 06:14:35.850  DH <-- NFCC  NxpNciR  << ERROR_UNKNOWN_DATA >>  6105050102",
        "Error: Unknown raw data!", "#end"]

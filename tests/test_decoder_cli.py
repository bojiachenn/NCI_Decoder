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


NXP = "10-15 12:00:00.000  1234  5678 I NxpNciR : len = {} > {}\n"
ST = "10-15 12:00:00.000  1234  5678 D StNfcHal: (#{}) {}\n"


def _packets(out):
    """Output without the header, passthrough lines dropped by an unmatched filter."""
    return out.replace("\r\n", "\n").split("\n\n", 1)[1]


@pytest.mark.parametrize("length, text, reason", [
    (7, "20000101ZZ0203", "unexpected text after the hex"),
    (4, "400001000", "unexpected text after the hex"),
    (5, "61Z6020300", "unexpected text after the hex"),
    (5, "topTimer", "unexpected text instead of hex"),
    (7, "20000101", "len = 7, but only 4 byte(s) of hex"),
    (3, "", "len = 3, but only 0 byte(s) of hex"),
    (7, "20000101 ZZ0203", "len = 7, but only 4 byte(s) of hex"),
])
def test_damaged_nxp_line_is_reported_with_its_text(monkeypatch, tmp_path, length, text, reason):
    log = _write(tmp_path, "a.log", NXP.format(length, text))
    _run_mode_1(monkeypatch, tmp_path, [log])
    assert _packets(_output(tmp_path, "a.log")).splitlines() == [
        f"10-15 12:00:00.000  DH <-- NFCC  NxpNciR  << ERROR_UNKNOWN_DATA >>  {text}",
        f"Error: Log line is damaged ({reason}), the packet can't be decoded.",
        "#end", "", "Total 1 matche(s) in the file."]


def test_text_after_a_complete_packet_is_not_damage(monkeypatch, tmp_path):
    log = _write(tmp_path, "a.log", NXP.format(4, "40000100 (note)") + NXP.format(1, "20"))
    _run_mode_1(monkeypatch, tmp_path, [log])
    out = _packets(_output(tmp_path, "a.log"))
    assert "<< CORE_RESET_RSP >>  40000100" in out and "damaged" not in out
    assert "Total 1 matche(s)" in out      # a whole hex shorter than a header is still skipped


def test_damaged_st_segment_spoils_the_whole_packet(monkeypatch, tmp_path):
    log = _write(tmp_path, "s.log", "".join(ST.format(*a) for a in [
        ("00001", "Rx 61 06 02 0"),                 # half an octet left
        ("00002", "LL Rx 6f 02 05 31 20 22b"),      # overwritten by another line
        ("00002", "LL rx 01 02 03"),                # must not start a packet of its own
        ("00003", "Rx 6topTimer"),
        ("00004", "Rx 61 05 0a 01 02"), ("00004", "rx 03 topTimer"), ("00004", "rx 04"),
        ("00005", "Rx 61 06 02 00 00 driver: x"),   # complete, then other text
        ("00006", "Rx 40 00 0Z"), ("00006", "Rx 40 00 01 00"),
        ("00007", "Rx (hidden)"), ("00007", "rx 0Z"),
    ]))
    _run_mode_1(monkeypatch, tmp_path, [log], vendor="St")
    out = _packets(_output(tmp_path, "s.log"))
    note = "10-15 12:00:00.000  DH <-- NFCC  [DAMAGED: packet #{} has a broken log line and can't be decoded (raw {})]"
    assert [l for l in out.splitlines() if l.startswith(("10-15", "[")) or "Total" in l] == [
        "10-15 12:00:00.000  DH <-- NFCC  << RF_DEACTIVATE_NTF >>  6106020000",
        note.format("00006", "40 00 0Z"),
        "10-15 12:00:00.000  DH <-- NFCC  << CORE_RESET_RSP >>  40000100",
        note.format("00001", "61 06 02 0"),
        note.format("00002", "6f 02 05 31 20 22b 01 02 03"),
        note.format("00003", "6topTimer"),
        note.format("00004", "61 05 0a 01 02 03 topTimer 04"),
        note.format("00007", "(hidden) 0Z"),
        "Total 8 matche(s) in the file."]


@pytest.mark.parametrize("encoding", ["utf-16", "utf-16-be", "utf-8-sig"])
def test_log_with_byte_order_mark(monkeypatch, tmp_path, encoding):
    log = tmp_path / "a.log"
    text = "中文 line\n" + NXP.format(4, "40000100")
    log.write_bytes(("\ufeff" + text).encode(encoding) if encoding == "utf-16-be" else text.encode(encoding))
    _run_mode_1(monkeypatch, tmp_path, [log])
    out = _packets(_output(tmp_path, "a.log"))
    assert out.startswith("中文 line\n") and "CORE_RESET_RSP" in out


@pytest.mark.parametrize("data, expected, status", [
    ('{"vendor": "Nxp", "filter": "錯誤 nfc"}'.encode("utf-8"), {"vendor": "Nxp", "filter": "錯誤 nfc"}, 1),
    ('{"vendor": "Nxp"}'.encode("utf-8-sig"), {"vendor": "Nxp"}, 1),
    ('{"vendor": "Nxp"}'.encode("utf-16"), {"vendor": "Nxp"}, 1),
    ('{"filter": "錯誤"}'.encode("cp950"), {"filter": "錯誤"}, 1),
    (b'{"vendor": "Nxp", "chip_model": null, "filter": 5}', {"vendor": "Nxp"}, 1),
    (b'["Nxp"]', {}, 0),
    (b'{"vendor": ', {}, 0),
    (b'{"vendor": "\xff\xff"}', {}, 0),
])
def test_load_config_never_crashes(monkeypatch, tmp_path, data, expected, status):
    monkeypatch.setattr(Decoder, "config", {"vendor": "old"})
    monkeypatch.setattr(Decoder.locale, "getpreferredencoding", lambda *a: "cp950")
    (tmp_path / "config.json").write_bytes(data)
    with contextlib.redirect_stdout(io.StringIO()):
        assert Decoder.load_config(str(tmp_path / "config.json")) == status
    assert Decoder.config == (expected if status else {"vendor": "old"})


def _run_mode_2(monkeypatch, *typed, vendor="Nxp"):
    answers = iter([*typed, "-1"])
    monkeypatch.setattr(builtins, "input", lambda *a: next(answers))
    monkeypatch.setattr(Decoder, "clear_terminal", lambda: None)
    monkeypatch.setattr(Decoder, "config", {"vendor": vendor, "chip_model": "None", "filter": "None"})
    console = io.StringIO()
    with contextlib.redirect_stdout(console):
        Decoder.mode_2()
    return console.getvalue()


@pytest.mark.parametrize("typed", [
    "20000101", "0x20 0x00 0x01 0x01", "0X20,0X00,0X01,0X01", "20\t00\t01\t01", " 20\u300000\u00a001\u200301 ", "\ufeff20000101",
])
def test_mode_2_accepts_any_0x_and_whitespace(monkeypatch, typed):
    out = _run_mode_2(monkeypatch, typed)
    assert "\033[32m20000101\033[0m" in out and "<< CORE_RESET_CMD >>" in out and "Error" not in out


def test_mode_2_unknown_command_does_not_raise(monkeypatch):
    out = _run_mode_2(monkeypatch, "6F2500")
    assert "Error: control code not found (GID Proprietary / OID 25 / NTF) for NXP (SN2x0)" in out
    assert "Unexpected error" not in out


def test_mode_2_starts_from_the_initial_state_and_keeps_it_between_packets(monkeypatch):
    out = _run_mode_2(monkeypatch, HDLL_GET_VERSION_CMD, HDLL_DL_OK_RSP)
    assert "HW version" in out                                               # the CMD typed before it counts
    _run_mode_2(monkeypatch, HDLL_GET_VERSION_CMD)                           # leaves its op code behind
    assert "HW version" not in _run_mode_2(monkeypatch, HDLL_DL_OK_RSP)      # a new visit starts over


def _same_name_logs(tmp_path):
    paths = []
    for folder, packet in (("phoneA", "20000101"), ("phoneB", "40000100"), ("phoneC", "2101020001")):
        (tmp_path / folder).mkdir()
        paths.append(_write(tmp_path / folder, "nfc.log", _nxp_line("TX", packet)))
    return paths


def _results(tmp_path):
    return {p.name: p.read_text(encoding="utf-8").splitlines()[0] for p in (tmp_path / "NCI_output").iterdir()}


def test_logs_with_the_same_name_do_not_overwrite_each_other(monkeypatch, tmp_path):
    a, b, c = _same_name_logs(tmp_path)
    _run_mode_1(monkeypatch, tmp_path, [a, b, c])
    expected = {"nfc.log_d.txt": f"File Path: {a}", "nfc.log_d_2.txt": f"File Path: {b}",
                "nfc.log_d_3.txt": f"File Path: {c}"}
    assert _results(tmp_path) == expected
    # decoding a log again renews its own result, in any order and in a later run
    b.write_text(_nxp_line("TX", "20010100"), encoding="utf-8")
    _run_mode_1(monkeypatch, tmp_path, [c, b, a])
    assert _results(tmp_path) == expected
    assert "CORE_INIT_CMD" in (tmp_path / "NCI_output" / "nfc.log_d_2.txt").read_text(encoding="utf-8")


def test_a_log_keeps_its_result_file_when_another_one_is_deleted(monkeypatch, tmp_path):
    a, b, c = _same_name_logs(tmp_path)
    _run_mode_1(monkeypatch, tmp_path, [a, b])
    (tmp_path / "NCI_output" / "nfc.log_d.txt").unlink()
    _run_mode_1(monkeypatch, tmp_path, [b])
    assert _results(tmp_path) == {"nfc.log_d_2.txt": f"File Path: {b}"}
    _run_mode_1(monkeypatch, tmp_path, [c])
    assert _results(tmp_path) == {"nfc.log_d.txt": f"File Path: {c}", "nfc.log_d_2.txt": f"File Path: {b}"}


def test_same_log_with_another_spelling_of_its_path_is_overwritten(monkeypatch, tmp_path):
    a = _same_name_logs(tmp_path)[0]
    _run_mode_1(monkeypatch, tmp_path, [a, "phoneA/nfc.log", "phoneB/../phoneA/nfc.log"])
    assert list(_results(tmp_path)) == ["nfc.log_d.txt"]


def test_result_of_unknown_origin_is_kept(monkeypatch, tmp_path):
    a = _same_name_logs(tmp_path)[0]
    (tmp_path / "NCI_output").mkdir()
    (tmp_path / "NCI_output" / "nfc.log_d.txt").write_bytes(b"\xff my notes\n")
    _run_mode_1(monkeypatch, tmp_path, [a])
    assert (tmp_path / "NCI_output" / "nfc.log_d.txt").read_bytes() == b"\xff my notes\n"
    assert "CORE_RESET_CMD" in (tmp_path / "NCI_output" / "nfc.log_d_2.txt").read_text(encoding="utf-8")

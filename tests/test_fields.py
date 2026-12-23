import contextlib
import io
import types

import pytest

import nci_decoder  # noqa: F401  (puts the shared modules on sys.path)
import fields
from strict_hex import PayloadTooShort, StrictHex, ValTooShort, strict_val

TABLES = types.SimpleNamespace(tbl_x={"00": "zero", "80-FE": "range"})


def reader(raw):
    return fields.Reader(StrictHex(raw), TABLES)


def printed(fn, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        result = fn(*args)
    return result, buf.getvalue()


def test_reads_advance():
    r = reader("0102030405060708")
    assert (r.hex(), r.le(2), r.hex(2), r.rest(), r.left()) == ("01", 0x0302, "0405", "060708", 3)


def test_peek_and_skip_do_not_check_bounds():
    r = reader("01")
    assert (r.peek(2), r.p) == ("01", 0)
    r.skip(3)
    assert (r.p, r.peek(), r.left()) == (6, "", 0)


def test_a_short_read_reports_what_is_missing_and_stays_put():
    r = reader("0102")
    r.hex()
    with pytest.raises(PayloadTooShort, match=r"need 4 byte\(s\), 1 left"):
        r.show("  * X", 4)
    assert r.p == 2


@pytest.mark.parametrize("raw, call, value, text", [
    ("0A0B", lambda r: r.show("  * L", 2, "(LSB)"), "0A0B", "  * L: 0A0B (LSB)\n"),
    ("00", lambda r: r.enum("  * E", "tbl_x"), "00", "  * E: zero (00)\n"),
    ("81", lambda r: r.enum("  * E", "tbl_x"), "81", "  * E: range (81)\n"),
    ("01", lambda r: r.enum("  * E", "tbl_x"), "01", "  * E: RFU (01)\n"),
    ("0A", lambda r: r.count("  * N"), 10, "  * N: 10\n"),
    ("0A", lambda r: r.count("  * N", show_hex=True), 10, "  * N: 10 (0A)\n"),
    ("", lambda r: list(r.items(2, "Entry")), [0, 1], "\n   ~ [Entry_0] ~  \n\n   ~ [Entry_1] ~  \n"),
])
def test_printed_fields(raw, call, value, text):
    assert printed(call, reader(raw)) == (value, text)


def test_handler_keeps_the_calling_convention():
    asked = []

    @fields.handler(lambda vendor, model: asked.append((vendor, model)) or TABLES)
    def SOME_CMD(r):
        """doc"""
        r.enum("  * E", "tbl_x")

    assert printed(SOME_CMD, StrictHex("0000")) == (2, "  * E: zero (00)\n")
    assert printed(SOME_CMD, StrictHex("0000"), "nxp") == (2, "  * E: zero (00)\n")
    assert asked == [("None", "None"), ("nxp", "None")]
    assert (SOME_CMD.__name__, SOME_CMD.__doc__) == ("SOME_CMD", "doc")


def test_value_helpers():
    assert fields.bits("0A") == "00001010"
    assert fields.le(strict_val("010203"), 2, 2) == 0x0302
    with pytest.raises(ValTooShort, match="Len 1, need at least 2"):
        fields.le(strict_val("01"), 0, 2)
    table = {"00": "off", "01": "on"}
    assert printed(fields.flags, "01", {1: "B", 0: "A"}, table, 6)[1] == "      * B:   on\n      * A:   off\n"

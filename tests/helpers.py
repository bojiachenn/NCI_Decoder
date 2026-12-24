import contextlib
import io

from nci_decoder import Decoder_Main


def decode(hex_str, vendor="None", model="None", mode=2):
    """Call NFC_NCI_DECODER directly and capture everything it prints.

    Mirrors what Decoder.py's mode_1/mode_2 do: normalize whitespace/case and
    self-compute the byte length from the hex string (same as mode_2's own
    logic), rather than trusting any vendor-printed length field.

    mode=2 (default) matches single-hex-string decoding (no raw-echo line);
    pass mode=1 if a test needs to assert on the file-mode raw-echo behavior.

    Exceptions propagate: no input may make the decoder raise.
    """
    raw = hex_str.replace(" ", "").upper()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        Decoder_Main.NFC_NCI_DECODER(len(raw) // 2, raw, vendor, model, mode)
    return buf.getvalue()


def decode_lines(hex_str, **kwargs):
    return decode(hex_str, **kwargs).splitlines()

"""StrictHex: handlers reading past the end of the payload report
"Payload too short" (same text as the web decoder) instead of printing empty
fields or raising ValueError on int('', 16)."""
import pytest

from nci_decoder import Decoder_Main
from strict_hex import PayloadTooShort, StrictHex, peek
from tests.helpers import decode_lines


def test_in_range_slices_unchanged():
	s = StrictHex("A0B1C2")
	assert s[0:2] == "A0"
	assert s[2:6] == "B1C2"
	assert s[:4] == "A0B1"
	assert type(s[0:2]) is str      # slices are plain str (not re-checked)


def test_open_ended_slice_and_index_never_raise():
	s = StrictHex("A0B1")
	assert s[2:] == "B1"
	assert s[4::] == ""
	assert s[1] == "0"


@pytest.mark.parametrize("start, stop, need, left", [
	(4, 6, 1, 0),     # reading 1 octet at the end
	(2, 8, 3, 1),     # wanted 3, only 1 left
	(6, 10, 2, 0),    # start already past the end
])
def test_out_of_range_slice_raises_with_web_message(start, stop, need, left):
	with pytest.raises(PayloadTooShort) as e:
		StrictHex("A0B1")[start:stop]
	assert str(e.value) == f"Payload too short: need {need} byte(s), {left} left"


def test_peek_is_not_bounds_checked():
	assert peek(StrictHex("A0"), 2) == ""
	assert peek(StrictHex("A0B1"), 0, 2) == "A0B1"


@pytest.fixture(autouse=True)
def _reset_nxp_state():
	Decoder_Main.reset_state("Nxp")
	yield
	Decoder_Main.reset_state("Nxp")


def test_forum_handler_truncated_payload():
	# NFCEE_DISCOVER_NTF declaring 2 protocol entries but carrying none (used to raise ValueError)
	assert decode_lines("62 00 03 10 00 02") == [
		"  << NFCEE_DISCOVER_NTF >>  ",
		"  * NFCEE ID: 10  (NFCEE)",
		"  * NFCEE Status: Enabled (00)",
		"  * Number of Protocol Info Entries: 2",
		"Error: Payload too short: need 1 byte(s), 0 left",
		"#end",
	]


def test_nxp_handler_truncated_payload():
	# FIELD_DETECT_NTF without System Code (used to print an empty field + Payload error)
	lines = decode_lines("61 20 02 02 00", vendor="Nxp")
	assert lines[-2:] == ["Error: Payload too short: need 2 byte(s), 0 left", "#end"]
	assert not any("Payload error" in l for l in lines)


def test_hdll_truncated_payload_still_prints_crc():
	decode_lines("00 04 E0 00 00 00 03 FC", vendor="Nxp")          # DL_CHECK_INTEGRITY
	assert decode_lines("00 04 00 00 00 00 87 16", vendor="Nxp") == [   # DL_OK with 3-byte payload
		"  << Nxp HDLL: DL_OK >>  ",
		"  * HDLL RSP: DL_STATUS_OK",
		"Error: Payload too short: need 4 byte(s), 0 left",
		"  * CRC: 8716 (CRC-16-CCITT-FALSE)",
		"#end",
	]


def test_peeked_sub_command_id_does_not_raise():
	# OPTIONAL_CMD only peeks at the Test ID; an empty payload is not an error
	assert decode_lines("2F 3F 00", vendor="Nxp") == ["  << OPTIONAL_CMD >>  ", "#end"]

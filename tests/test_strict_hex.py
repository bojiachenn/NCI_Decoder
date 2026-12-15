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


# --- read_le / parity with the web decoder's read granularity (fuzz_parity.py) ---

from strict_hex import read_le


def test_read_le_reads_all_octets_at_once():
	assert read_le(StrictHex("3412"), 0, 2) == 0x1234
	assert read_le(StrictHex("AA785634"), 2, 3) == 0x345678
	with pytest.raises(PayloadTooShort) as e:
		read_le(StrictHex("AA34"), 2, 2)
	assert str(e.value) == "Payload too short: need 2 byte(s), 1 left"   # not "need 1" for the high byte


def test_tlv_value_printed_before_payload_too_short():
	# A: like JS (peekHex then sub-reader), the partial Val line comes before the error
	assert decode_lines("21 01 04 00 02 00 03")[-3:] == [
		"    * Val: ", "Error: Payload too short: need 3 byte(s), 0 left", "#end"]


@pytest.mark.parametrize("hex_str, error", [
	("6F 35 00", "need 2 byte(s), 0 left"),               # L1_DEBUG_NTF: 2-octet LE time
	("6F 36 00", "need 1 byte(s), 0 left"),               # L2_DEBUG_NTF: tag/length is one octet
	("6F 3D 04 00 05 10 34", "need 2 byte(s), 1 left"),   # RF_SPC_NTF: RSSI is one 2-octet read
	("61 20 01 02", "need 1 byte(s), 0 left"),            # FIELD_DETECT_NTF: RFU octet is read
])
def test_read_granularity_matches_web(hex_str, error):
	# B
	assert decode_lines(hex_str, vendor="Nxp")[-2:] == ["Error: Payload too short: " + error, "#end"]


def test_core_init_rsp_rf_interface_list_is_bounds_checked():
	# C: used to raise ValueError (int('', 16)) on the sub-string
	assert decode_lines("40 01 0E 00 11 1E 0E 00 08 00 02 FF FF 01 01 00 03")[-3:] == [
		"   ~ [RF_IF_0] ~  ", "Error: Payload too short: need 1 byte(s), 0 left", "#end"]


def test_nxp_core_reset_ntf_tolerates_missing_mfg_info_length():
	# D: NXP only (JS: r.done ? 0 : ...); the forum package keeps the field mandatory
	assert decode_lines("60 00 04 02 01 20 02", vendor="Nxp")[-2:] == ["  * Manufacturer ID: 02", "#end"]
	assert decode_lines("60 00 04 02 01 20 02", vendor="None")[-2:] == [
		"Error: Payload too short: need 1 byte(s), 0 left", "#end"]


def test_hdll_frame_with_vendor_without_hdll():
	# E: used to raise AttributeError
	assert decode_lines("00 00 00 AA", vendor="None") == [
		"  << HDLL >>  ",
		"Error: HDLL frames are only decoded with the NXP vendor (current: NFC Forum NCI 2.0).",
		"#end",
	]


@pytest.mark.parametrize("hex_str", [
	"6F 36 07 A6 10 00 20 00 0D 01",       # EMD_DETECTED + 1 octet extra data
	"6F 36 08 A7 10 00 20 00 0E 01 02",    # RFU trig type + 2 octets
])
def test_cma_extra_data_without_sub_fields_is_consumed(hex_str):
	# no sub-fields to decode, but the extra data still counts as read (no Payload error)
	lines = decode_lines(hex_str, vendor="Nxp")
	assert lines[-2].startswith("  * Extra data info: ") and lines[-1] == "#end"


def test_cma_emd_without_extra_data_unchanged():
	assert decode_lines("6F 36 06 A5 10 00 20 00 0D", vendor="Nxp")[-2:] == ["  * Trig type: EMD_DETECTED", "#end"]

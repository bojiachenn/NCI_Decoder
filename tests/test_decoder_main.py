import pytest

from tests.helpers import decode


# Packet layout (see nci_decoder/Decoder_Main.py):
#   octet0: high 3 bits = Message Type (000 DATA/001 CMD/010 RSP/011 NTF),
#           bit 3 = PBF, low 4 bits = GID
#   octet1: OID (control packets) / CR+RFU (DATA packets)
#   octet2: declared payload length in bytes
#
# "20 00 01 01" = CORE_RESET_CMD (NCI Core, OID 00) with 1-byte payload "01".


def test_dispatch_success_core_reset_cmd_vendor_none():
    out = decode("20000101", vendor="None")
    assert "CORE_RESET_CMD" in out
    assert "Payload error" not in out


def test_dispatch_success_core_reset_cmd_vendor_nxp_routes_to_nxp_pkg():
    # Nxp_pkg.NCI_Core.CORE_RESET_CMD is a thin wrapper around the same forum
    # function (Origin.CORE_RESET_CMD(raw, "nxp")) - this just confirms the
    # vendor="Nxp" path actually reaches Nxp_pkg instead of nfc_forum_2_0_pkg.
    out = decode("20000101", vendor="Nxp")
    assert "CORE_RESET_CMD" in out
    assert "Payload error" not in out


PROPRIETARY_NOTE = "  (Proprietary 指令是廠商自訂格式，目前只支援 NXP；其他廠商（例如 ST）的專屬指令尚未實作)"


@pytest.mark.parametrize("hex_str, vendor, where, extra", [
    ("230000", "None", "GID NFCC Management / OID 00 / CMD) for NFC Forum NCI 2.0", []),   # GID without commands
    ("250000", "None", "GID 5 / OID 00 / CMD) for NFC Forum NCI 2.0", []),                 # GID that has no name
    ("8A0000", "None", "GID A / OID 00 / RFU) for NFC Forum NCI 2.0", []),                 # RFU message type
    ("6F2500", "Nxp", "GID Proprietary / OID 25 / NTF) for NXP (SN2x0)", []),
    ("4F0201AA", "St", "GID Proprietary / OID 02 / RSP) for NFC Forum NCI 2.0", [PROPRIETARY_NOTE]),
    ("330000", "None", "GID NFCC Management / OID 00 / CMD) for NFC Forum NCI 2.0", ["PBF: 1"]),
])
@pytest.mark.parametrize("mode", [1, 2])
def test_unknown_command_is_reported_like_the_web_decoder(hex_str, vendor, where, extra, mode):
    assert decode(hex_str, vendor=vendor, mode=mode).splitlines() == [
        "  << ERROR_NOT_FOUND >>  " + (hex_str if mode == 1 else ""),
        f"Error: control code not found ({where}, please check the documentation.", *extra, "#end"]


def test_pb_afi_value_has_one_space():
    for vendor in ("None", "Nxp"):
        assert "    * Val: 00" in decode("20020401100100", vendor=vendor).splitlines()


def test_dispatch_payload_length_mismatch_prints_payload_error():
    # Declares a 2-byte payload (octet2=02) but CORE_RESET_CMD structurally
    # only ever consumes 1 byte, so the post-call length check must fire.
    out = decode("2000020199", vendor="None")
    assert "Payload error" in out


def test_data_packet_branch():
    # octet0=0x00: MT=DATA(000), conn_id=0000 (static DH<->Remote Endpoint).
    # octet1=0x00 satisfies the "top 6 bits of octet1 are zero" DATA guard.
    out = decode("000001AB", vendor="None", mode=1)
    assert "DATA Packet" in out
    assert "Static: DH -- Remote NFC Endpoint" in out
    assert "Payload error" not in out


def test_pbf_flag_branch():
    # Same CORE_RESET_CMD packet as the success case, but with the PBF bit
    # (octet0 bit 3) set to 1.
    out = decode("30000101", vendor="None")
    assert "PBF: 1" in out


def test_hdll_branch_nxp():
    # 2-byte HDLL header + CRC16 framing (Nxp_pkg-only; the forum package has
    # no HDLL table). frame_len=1, op_code=F1 (DL_GET_VERSION), no message
    # bytes, arbitrary 2-byte CRC "0000".
    out = decode("0001F10000", vendor="Nxp", mode=1)
    assert "HDLL: DL_GET_VERSION" in out


def test_unknown_raw_data_fallback():
    # Matches neither the 3-byte-header length check nor the 2-byte HDLL
    # framing check.
    out = decode("FFFFFFFF", vendor="None")
    assert "Unknown raw data" in out


@pytest.mark.parametrize("hex_str, expected", [
    ("6", "Error: NCI raw data invalid (not an even-length hex string)"),
    ("0G0000", "Error: NCI raw data invalid (not an even-length hex string)"),
    ("6000", "Error: Unknown raw data!"),
    ("", "Error: Unknown raw data!"),
])
def test_malformed_input_reports_error_without_raising(hex_str, expected):
    # used to raise ValueError (int('', 16) / int('0G', 16)) - same messages as the web decoder
    assert decode(hex_str, vendor="Nxp").splitlines() == [expected]


@pytest.mark.parametrize("hex_str, expected", [
    ("6105050102", "Error: Unknown raw data!"),   # declared length doesn't match
    ("6000", "Error: Unknown raw data!"),
    ("600", "Error: NCI raw data invalid (not an even-length hex string)"),
])
def test_undecodable_packet_in_mode_1_has_title_with_raw_and_end(hex_str, expected):
    # mode 1 (log file) prints only the timestamp prefix before us, so the raw hex goes in a
    # title line (same text as the web decoder's decodePacket(..., 1))
    assert decode(hex_str, vendor="Nxp", mode=1).splitlines() == [
        "  << ERROR_UNKNOWN_DATA >>  " + hex_str, expected, "#end"]


# --- reset_state ------------------------------------------------------

def test_reset_state_nxp_restores_import_time_globals():
    import importlib
    from nci_decoder import Decoder_Main
    ctrl = importlib.import_module("Nxp_pkg.__ctrl__")
    prop = importlib.import_module("Nxp_pkg.Proprietary")
    core = importlib.import_module("Nxp_pkg.NCI_Core")
    ctrl.HDLL_CMD = "F1"
    prop.PWR_MODE_00, prop.TEST_ID_3F, prop.DPC_TYPE, prop.AST_LOOP = "1", "99", "FF", "01"
    core.RSTN_CFG, core.ULPDET_CFG = "1", "FF"
    Decoder_Main.reset_state("Nxp")
    assert ctrl.HDLL_CMD == "00"
    assert (prop.PWR_MODE_00, prop.TEST_ID_3F, prop.DPC_TYPE, prop.AST_LOOP) == ("0", "32", "02", "00")
    assert (core.RSTN_CFG, core.ULPDET_CFG) == ("0", "00")


def test_reset_state_vendor_without_reset_hook_is_noop():
    from nci_decoder import Decoder_Main
    Decoder_Main.reset_state("None")   # nfc_forum_2_0_pkg has no reset_state()

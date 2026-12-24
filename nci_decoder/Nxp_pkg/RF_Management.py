import Nxp_pkg.__table__ as NFC_table
from nfc_forum_2_0_pkg import RF_Management as Origin
import fields
from fields import bits

handler = fields.handler(lambda vendor, model: NFC_table)

#       Nxp SN2X0       #

# 21 00
def RF_DISCOVER_MAP_CMD(raw):
	"""""""""""""""
		[RF_DISCOVER_MAP_CMD]
	Number of Mapping Configurations:	1 Octet (n)
	Mapping Configuration [1..n]: 		3 Octets
	﹂	RF Protocol:					﹂	1 Octet
	﹂	Mode: 							﹂	1 Octet
	﹂	RF Interface: 					﹂	1 Octet
	"""""""""""""""
	return Origin.RF_DISCOVER_MAP_CMD(raw, "nxp")

# 41 00
def RF_DISCOVER_MAP_RSP(raw):
	"""""""""""""""
		[RF_DISCOVER_MAP_RSP]
    Status: 1 Octet
	"""""""""""""""
	return Origin.RF_DISCOVER_MAP_RSP(raw, "nxp")


	
	



		

			
		
		


# 21 01
def RF_SET_LISTEN_MODE_ROUTING_CMD(raw):
	return Origin.RF_SET_LISTEN_MODE_ROUTING_CMD(raw, "nxp")

# 41 01
def RF_SET_LISTEN_MODE_ROUTING_RSP(raw):
	"""""""""""""""
		[RF_SET_LISTEN_MODE_ROUTING_RSP]
    Status: 1 Octet
	"""""""""""""""
	return Origin.RF_SET_LISTEN_MODE_ROUTING_RSP(raw, "nxp")

# 21 02
def RF_GET_LISTEN_MODE_ROUTING_CMD(raw):
	"""""""""""""""
		[RF_GET_LISTEN_MODE_ROUTING_CMD]
    (Empty)
	"""""""""""""""
	return Origin.RF_GET_LISTEN_MODE_ROUTING_CMD(raw, "nxp")

# 41 02
def RF_GET_LISTEN_MODE_ROUTING_RSP(raw):
	"""""""""""""""
		[RF_SET_LISTEN_MODE_ROUTING_RSP]
    Status: 1 Octet
	"""""""""""""""
	return Origin.RF_GET_LISTEN_MODE_ROUTING_RSP(raw, "nxp")

# 61 02
def RF_GET_LISTEN_MODE_ROUTING_NTF(raw):
	return Origin.RF_GET_LISTEN_MODE_ROUTING_NTF(raw, "nxp")

# 21 03
def RF_DISCOVER_CMD(raw):
	"""""""""""""""
		[RF_DISCOVER_CMD]
	Number of Configurations:		1 Octet (n)
	Configuration [0..n]: 			2 Octets
	﹂	RF Technology and Mode:		﹂	1 Octet
	﹂	Discovery Frequency: 		﹂	1 Octet
	"""""""""""""""
	return Origin.RF_DISCOVER_CMD(raw, "nxp")

# 41 03
def RF_DISCOVER_RSP(raw):
	"""""""""""""""
		[RF_DISCOVER_RSP]
    Status: 1 Octet
	"""""""""""""""
	return Origin.RF_DISCOVER_RSP(raw, "nxp")

		

		

	
		

		





	
		


		

		

		


# 61 03
def RF_DISCOVER_NTF(raw):
	"""""""""""""""
		[RF_DISCOVER_NTF]
    RF Discovery ID: 								1 Octet
    RF Protocol: 									1 Octet
    RF Technology and Mode: 						1 Octet
    Length of RF Technology Specific Parameters:	1 Octet (n)
    RF Technology Specific Parameters: 				0-n Octet(s)
    Notification Type: 								1 Octet
	"""""""""""""""
	return Origin.RF_DISCOVER_NTF(raw, "nxp")

# 21 04
def RF_DISCOVER_SELECT_CMD(raw):
	"""""""""""""""
		[RF_DISCOVER_SELECT_CMD]
    RF Discovery ID:	1 Octet
    RF Protocol: 		1 Octet
    RF Interface:		1 Octet
	"""""""""""""""
	return Origin.RF_DISCOVER_SELECT_CMD(raw, "nxp")

# 41 04
def RF_DISCOVER_SELECT_RSP(raw):
	"""""""""""""""
		[RF_DISCOVER_SELECT_RSP]
    Status:		1 Octet
	"""""""""""""""
	return Origin.RF_DISCOVER_SELECT_RSP(raw, "nxp")
		
# 61 05
def RF_INTF_ACTIVATED_NTF(raw):
	"""""""""""""""
		[RF_INTF_ACTIVATED_NTF]
    RF Discovery ID:								1 Octet
    RF Interface:									1 Octet
    RF Protocol: 									1 Octet
	Activation RF Technology and Mode:				1 Octet
	Max Data Packet Payload Size:					1 Octet
	Initial Number of Credits:						1 Octet
	Length of RF Technology Specific Parameters:	1 Octet
	RF Technology Specific Parameters:				0-n Octet(s)
	Data Exchange RF Technology and Mode:			1 Octet
	Data Exchange Transmit Bit Rate:				1 Octet
	Data Exchange Receive Bit Rate:					1 Octet
	Length of Activation Parameters:				1 Octet
	Activation Parameters:							0-n Octet(s)
	"""""""""""""""
	return Origin.RF_INTF_ACTIVATED_NTF(raw, "nxp")

# 21 06
def RF_DEACTIVATE_CMD(raw):
	"""""""""""""""
		[RF_DEACTIVATE_CMD]
    Deactivation Type:		1 Octet
	"""""""""""""""
	return Origin.RF_DEACTIVATE_CMD(raw, "nxp")
	
# 41 06
def RF_DEACTIVATE_RSP(raw):
	"""""""""""""""
		[RF_DEACTIVATE_RSP]
    Status:		1 Octet
	"""""""""""""""
	return Origin.RF_DEACTIVATE_RSP(raw, "nxp")

# 61 06
def RF_DEACTIVATE_NTF(raw):
	"""""""""""""""
		[RF_DEACTIVATE_NTF]
    Deactivation Type:		1 Octet
    Deactivation Reason:	1 Octet
	"""""""""""""""
	return Origin.RF_DEACTIVATE_NTF(raw, "nxp")
	
# 61 07
def RF_FIELD_INFO_NTF(raw):
	"""""""""""""""
		[RF_FIELD_INFO_NTF]
    RF Field Status:		1 Octet
	"""""""""""""""
	return Origin.RF_FIELD_INFO_NTF(raw, "nxp")
	
# 21 08
def RF_T3T_POLLING_CMD(raw):
	"""""""""""""""
		[RF_T3T_POLLING_CMD]
    SENSF_REQ_PARAMS:		4 Octets
	"""""""""""""""
	return Origin.RF_T3T_POLLING_CMD(raw, "nxp")

# 41 08
def RF_T3T_POLLING_RSP(raw):
	"""""""""""""""
		[RF_T3T_POLLING_RSP]
    Status:		1 Octet
	"""""""""""""""
	return Origin.RF_T3T_POLLING_RSP(raw, "nxp")

# 61 08
def RF_T3T_POLLING_NTF(raw):
	"""""""""""""""
		[RF_T3T_POLLING_RSP]
    Status:					1 Octet
	Number of Responses:	1 Octet (n)
	Responses [1..n]:		m+1 Octets
	﹂	Length:				﹂	1 Octet (m)
	﹂	SENSF_RES: 			﹂	m Octet(s)
	"""""""""""""""
	return Origin.RF_T3T_POLLING_NTF(raw, "nxp")

# 61 09
def RF_NFCEE_ACTION_NTF(raw):
	"""""""""""""""
		[RF_NFCEE_ACTION_NTF]
    NFCEE ID:					1 Octet
	Trigger:					1 Octet
	Supporting Data Length:		1 Octet
	Supporting Data:			n Octet(s)
	"""""""""""""""
	return Origin.RF_NFCEE_ACTION_NTF(raw, "nxp")

# 61 0A
def RF_NFCEE_DISCOVERY_REQ_NTF(raw):
	"""""""""""""""
		[RF_NFCEE_DISCOVERY_REQ_NTF]
	Number of Information Entries:		1 Octet (n)
	Information Entry [1..n]:			x+2 Octets
	﹂	Type:							﹂	1 Octet
	﹂	Length:							﹂	1 Octet (x)
	﹂	Value: 							﹂	x Octet(s)
	"""""""""""""""
	return Origin.RF_NFCEE_DISCOVERY_REQ_NTF(raw, "nxp")

# 21 0B
def RF_PARAMETER_UPDATE_CMD(raw):
	# RF_PARAMETER_UPDATE_CMD is not fully supported as corresponding scenarios can automatically be fulfilled when using ISO-DEP RF Interface.
	"""""""""""""""
		[RF_PARAMETER_UPDATE_CMD]
	Number of Parameters:					1 Octet (n)
	RF Communication Parameters [1..n]:		x+2 Octets
	﹂	ID:									﹂	1 Octet
	﹂	Length:								﹂	1 Octet (x)
	﹂	Value: 								﹂	x Octet(s)
	"""""""""""""""
	return Origin.RF_PARAMETER_UPDATE_CMD(raw, "nxp")

# 41 0B
def RF_PARAMETER_UPDATE_RSP(raw):
	"""""""""""""""
		[RF_PARAMETER_UPDATE_RSP]
    Status:		1 Octet
	Number of Parameters:					1 Octet (n)
	RF Communication Parameters [1..n]:		1 Octets
	"""""""""""""""
	return Origin.RF_PARAMETER_UPDATE_RSP(raw, "nxp")

# 21 0C
@handler
def RF_INTF_EXT_START_CMD(r):
	"""""""""""""""
		[RF_INTF_EXT_START_CMD]
	RF Interface Extension:		1 Octet
	Start Parameter Length:		1 Octet (x)
	Start Parameter: 			x Octet(s)
	"""""""""""""""
	print("[NCI] control message No Support")

# 41 0C
@handler
def RF_INTF_EXT_START_RSP(r):
	"""""""""""""""
		[RF_INTF_EXT_START_RSP]
    Status:		1 Octet
	"""""""""""""""
	print("[NCI] control message No Support")

# 21 0D
@handler
def RF_INTF_EXT_STOP_CMD(r):
	"""""""""""""""
		[RF_INTF_EXT_STOP_CMD]
    RF Interface Extension:		1 Octet
    Stop Parameter Length::		1 Octet (x)
    Stop Parameter:				x Octet(s)
	"""""""""""""""
	print("[NCI] control message No Support")

# 41 0D
@handler
def RF_INTF_EXT_STOP_RSP(r):
	"""""""""""""""
		[RF_INTF_EXT_STOP_RSP]
    Status:		1 Octet
	"""""""""""""""
	print("[NCI] control message No Support")

# 21 0E
@handler
def RF_EXT_AGG_ABORT_CMD(r):
	"""""""""""""""
		[RF_EXT_AGG_ABORT_CMD]
    (Empty)
	"""""""""""""""
	print("[NCI] control message No Support")

# 41 0E
@handler
def RF_EXT_AGG_ABORT_RSP(r):
	"""""""""""""""
		[RF_EXT_AGG_ABORT_RSP]
    Status:		1 Octet
	"""""""""""""""
	print("[NCI] control message No Support")

# 21 0F
@handler
def RF_NDEF_ABORT_CMD(r):
	"""""""""""""""
		[RF_NDEF_ABORT_CMD]
    (Empty)
	"""""""""""""""
	print("[NCI] control message No Support")
	
# 41 0F
@handler
def RF_NDEF_ABORT_RSP(r):
	"""""""""""""""
		[RF_NDEF_ABORT_RSP]
    Status:		1 Octet
	"""""""""""""""
	print("[NCI] control message No Support")

# 21 10
def RF_ISO_DEP_NAK_PRESENCE_CMD(raw):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_CMD]
    (Empty)
	"""""""""""""""
	return Origin.RF_ISO_DEP_NAK_PRESENCE_CMD(raw, "nxp")

# 41 10
def RF_ISO_DEP_NAK_PRESENCE_RSP(raw):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_RSP]
    Status:		1 Octet
	"""""""""""""""
	return Origin.RF_ISO_DEP_NAK_PRESENCE_RSP(raw, "nxp")
	
# 61 10
def RF_ISO_DEP_NAK_PRESENCE_NTF(raw):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_NTF]
    Status:		1 Octet
	"""""""""""""""
	return Origin.RF_ISO_DEP_NAK_PRESENCE_NTF(raw, "nxp")
	
# 21 11
@handler
def RF_SET_FORCED_NFCEE_ROUTING_CMD(r):
	"""""""""""""""
		[RF_SET_FORCED_NFCEE_ROUTING_CMD]
    Forced NFCEE Routing State:		1 Octet
	Forced NFCEE Value Field:		0 or 2 Octet(s)
	﹂	Forced NFCEE				﹂	1 Octet
	﹂	Forced Power State			﹂	1 Octet
	"""""""""""""""
	print("[NCI] control message No Support")
	
# 41 11
@handler
def RF_SET_FORCED_NFCEE_ROUTING_RSP(r):
	"""""""""""""""
		[RF_SET_FORCED_NFCEE_ROUTING_RSP]
    Status:		1 Octet
	"""""""""""""""
	print("[NCI] control message No Support")

# 61 18
@handler
def IOT_RETRY_NTF(r):
	"""""""""""""""
		[IOT_RETRY_NTF]
	WupCounter:		1 Octet		Counter incremented each time a response to WupA is sent
	"""""""""""""""
	r.count("  * WupCounter")

# 61 20
@handler
def FIELD_DETECT_NTF(r):
	"""""""""""""""
		[FIELD_DETECT_NTF]
    Detection:		1 Octet
    RFU Field:		1 Octet
    System Code:	2 Octets
	"""""""""""""""
	detect = r.hex()
	print("  * Detection:", bits(detect), "("+detect+")")
	print("   ~ Bit0 = RFU")
	print("   ~ Bit1 = WupA/ReqA detected")
	print("   ~ Bit2 = WupB/ReqB detected")
	print("   ~ Bit3 = PollReq (typeF) detected")
	print("   ~ Bit6 = RFU")
	print("   ~ Bit7 = RX error detected")
	# RFU: read (bounds-checked) and discarded, like JS r.skip(1, 'RFU')
	r.hex()
	# Bit3 (0x08) = PollReq (typeF) detected; detect_b is MSB-first so test the int
	r.show("  * POLL_REQ SC0-SC1" if int(detect, 16) & 0x08 else "  * System Code", 2)

# 61 21
@handler
def PLL_UNLOCKED_NTF(r):
	"""""""""""""""
		[PLL_UNLOCKED_NTF]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))

# 61 23
@handler
def TxLDO_ERROR_NTF(r):
	"""""""""""""""
		[TxLDO_ERROR_NTF]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))

# 61 28
@handler
def PLL_LOSTLOCK_NTF(r):
	"""""""""""""""
		[PLL_LOSTLOCK_NTF]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))

# 61 29
@handler
def SETTINGS_CHANGE_NTF(r):
	"""""""""""""""
		[SETTINGS_CHANGE_NTF]
	Index:		1 Octet		Index of the current settings change table
	"""""""""""""""
	r.show("  * Index")

# 61 2A
@handler
def RF_FREQ_ERROR_NTF(r):
	"""""""""""""""
		[RF_FREQ_ERROR_NTF]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))

# 61 2B
@handler
def LPDET_ERROR_NTF(r):
	"""""""""""""""
		[LPDET_ERROR_NTF]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))
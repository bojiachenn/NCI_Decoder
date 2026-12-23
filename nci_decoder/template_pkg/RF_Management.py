import nfc_forum_2_0_pkg.__table__ as NFC_table
from nfc_forum_2_0_pkg import RF_Management as Origin

#       模板       #

# 21 00
def RF_DISCOVER_MAP_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DISCOVER_MAP_CMD]
	Number of Mapping Configurations:	1 Octet (n)
	Mapping Configuration [1..n]: 		3 Octets
	﹂	RF Protocol:					﹂	1 Octet
	﹂	Mode: 							﹂	1 Octet
	﹂	RF Interface: 					﹂	1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DISCOVER_MAP_CMD(raw, vendor, model)
	return p_payload

# 41 00
def RF_DISCOVER_MAP_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DISCOVER_MAP_RSP]
    Status: 1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DISCOVER_MAP_RSP(raw, vendor, model)
	return p_payload


	
	



		

			
		
		


# 21 01
def RF_SET_LISTEN_MODE_ROUTING_CMD(raw, vendor="None", model="None"):
	p_payload = Origin.RF_SET_LISTEN_MODE_ROUTING_CMD(raw, vendor, model)
	return p_payload

# 41 01
def RF_SET_LISTEN_MODE_ROUTING_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_SET_LISTEN_MODE_ROUTING_RSP]
    Status: 1 Octet
	"""""""""""""""
	p_payload = Origin.RF_SET_LISTEN_MODE_ROUTING_RSP(raw, vendor, model)
	return p_payload

# 21 02
def RF_GET_LISTEN_MODE_ROUTING_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_GET_LISTEN_MODE_ROUTING_CMD]
    (Empty)
	"""""""""""""""
	p_payload = Origin.RF_GET_LISTEN_MODE_ROUTING_CMD(raw, vendor, model)
	return p_payload

# 41 02
def RF_GET_LISTEN_MODE_ROUTING_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_SET_LISTEN_MODE_ROUTING_RSP]
    Status: 1 Octet
	"""""""""""""""
	p_payload = Origin.RF_GET_LISTEN_MODE_ROUTING_RSP(raw, vendor, model)
	return p_payload

# 61 02
def RF_GET_LISTEN_MODE_ROUTING_NTF(raw, vendor="None", model="None"):
	p_payload = Origin.RF_GET_LISTEN_MODE_ROUTING_NTF(raw, vendor, model)
	return p_payload

# 21 03
def RF_DISCOVER_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DISCOVER_CMD]
	Number of Configurations:		1 Octet (n)
	Configuration [0..n]: 			2 Octets
	﹂	RF Technology and Mode:		﹂	1 Octet
	﹂	Discovery Frequency: 		﹂	1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DISCOVER_CMD(raw, vendor, model)
	return p_payload

# 41 03
def RF_DISCOVER_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DISCOVER_RSP]
    Status: 1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DISCOVER_RSP(raw, vendor, model)
	return p_payload

		

		

	
		

		





	
		


		

		

		


# 61 03
def RF_DISCOVER_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DISCOVER_NTF]
    RF Discovery ID: 								1 Octet
    RF Protocol: 									1 Octet
    RF Technology and Mode: 						1 Octet
    Length of RF Technology Specific Parameters:	1 Octet (n)
    RF Technology Specific Parameters: 				0-n Octet(s)
    Notification Type: 								1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DISCOVER_NTF(raw, vendor, model)
	return p_payload

# 21 04
def RF_DISCOVER_SELECT_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DISCOVER_SELECT_CMD]
    RF Discovery ID:	1 Octet
    RF Protocol: 		1 Octet
    RF Interface:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DISCOVER_SELECT_CMD(raw, vendor, model)
	return p_payload

# 41 04
def RF_DISCOVER_SELECT_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DISCOVER_SELECT_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DISCOVER_SELECT_RSP(raw, vendor, model)
	return p_payload
		
# 61 05
def RF_INTF_ACTIVATED_NTF(raw, vendor="None", model="None"):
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
	p_payload = Origin.RF_INTF_ACTIVATED_NTF(raw, vendor, model)
	return p_payload

# 21 06
def RF_DEACTIVATE_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DEACTIVATE_CMD]
    Deactivation Type:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DEACTIVATE_CMD(raw, vendor, model)
	return p_payload
	
# 41 06
def RF_DEACTIVATE_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DEACTIVATE_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DEACTIVATE_RSP(raw, vendor, model)
	return p_payload

# 61 06
def RF_DEACTIVATE_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_DEACTIVATE_NTF]
    Deactivation Type:		1 Octet
    Deactivation Reason:	1 Octet
	"""""""""""""""
	p_payload = Origin.RF_DEACTIVATE_NTF(raw, vendor, model)
	return p_payload
	
# 61 07
def RF_FIELD_INFO_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_FIELD_INFO_NTF]
    RF Field Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_FIELD_INFO_NTF(raw, vendor, model)
	return p_payload
	
# 21 08
def RF_T3T_POLLING_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_T3T_POLLING_CMD]
    SENSF_REQ_PARAMS:		4 Octets
	"""""""""""""""
	p_payload = Origin.RF_T3T_POLLING_CMD(raw, vendor, model)
	return p_payload

# 41 08
def RF_T3T_POLLING_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_T3T_POLLING_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_T3T_POLLING_RSP(raw, vendor, model)
	return p_payload

# 61 08
def RF_T3T_POLLING_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_T3T_POLLING_RSP]
    Status:					1 Octet
	Number of Responses:	1 Octet (n)
	Responses [1..n]:		m+1 Octets
	﹂	Length:				﹂	1 Octet (m)
	﹂	SENSF_RES: 			﹂	m Octet(s)
	"""""""""""""""
	p_payload = Origin.RF_T3T_POLLING_NTF(raw, vendor, model)
	return p_payload

# 61 09
def RF_NFCEE_ACTION_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_NFCEE_ACTION_NTF]
    NFCEE ID:					1 Octet
	Trigger:					1 Octet
	Supporting Data Length:		1 Octet
	Supporting Data:			n Octet(s)
	"""""""""""""""
	p_payload = Origin.RF_NFCEE_ACTION_NTF(raw, vendor, model)
	return p_payload

# 61 0A
def RF_NFCEE_DISCOVERY_REQ_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_NFCEE_DISCOVERY_REQ_NTF]
	Number of Information Entries:		1 Octet (n)
	Information Entry [1..n]:			x+2 Octets
	﹂	Type:							﹂	1 Octet
	﹂	Length:							﹂	1 Octet (x)
	﹂	Value: 							﹂	x Octet(s)
	"""""""""""""""
	p_payload = Origin.RF_NFCEE_DISCOVERY_REQ_NTF(raw, vendor, model)
	return p_payload

# 21 0B
def RF_PARAMETER_UPDATE_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_PARAMETER_UPDATE_CMD]
	Number of Parameters:					1 Octet (n)
	RF Communication Parameters [1..n]:		x+2 Octets
	﹂	ID:									﹂	1 Octet
	﹂	Length:								﹂	1 Octet (x)
	﹂	Value: 								﹂	x Octet(s)
	"""""""""""""""
	p_payload = Origin.RF_PARAMETER_UPDATE_CMD(raw, vendor, model)
	return p_payload

# 41 0B
def RF_PARAMETER_UPDATE_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_PARAMETER_UPDATE_RSP]
    Status:		1 Octet
	Number of Parameters:					1 Octet (n)
	RF Communication Parameters [1..n]:		1 Octets
	"""""""""""""""
	p_payload = Origin.RF_PARAMETER_UPDATE_RSP(raw, vendor, model)
	return p_payload

# 21 0C
def RF_INTF_EXT_START_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_INTF_EXT_START_CMD]
	RF Interface Extension:		1 Octet
	Start Parameter Length:		1 Octet (x)
	Start Parameter: 			x Octet(s)
	"""""""""""""""
	p_payload = Origin.RF_INTF_EXT_START_CMD(raw, vendor, model)
	return p_payload

# 41 0C
def RF_INTF_EXT_START_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_INTF_EXT_START_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_INTF_EXT_START_RSP(raw, vendor, model)
	return p_payload

# 21 0D
def RF_INTF_EXT_STOP_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_INTF_EXT_STOP_CMD]
    RF Interface Extension:		1 Octet
    Stop Parameter Length::		1 Octet (x)
    Stop Parameter:				x Octet(s)
	"""""""""""""""
	p_payload = Origin.RF_INTF_EXT_STOP_CMD(raw, vendor, model)
	return p_payload

# 41 0D
def RF_INTF_EXT_STOP_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_INTF_EXT_STOP_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_INTF_EXT_STOP_RSP(raw, vendor, model)
	return p_payload

# 21 0E
def RF_EXT_AGG_ABORT_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_EXT_AGG_ABORT_CMD]
    (Empty)
	"""""""""""""""
	p_payload = Origin.RF_EXT_AGG_ABORT_CMD(raw, vendor, model)
	return p_payload

# 41 0E
def RF_EXT_AGG_ABORT_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_EXT_AGG_ABORT_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_EXT_AGG_ABORT_RSP(raw, vendor, model)
	return p_payload

# 21 0F
def RF_NDEF_ABORT_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_NDEF_ABORT_CMD]
    (Empty)
	"""""""""""""""
	p_payload = Origin.RF_NDEF_ABORT_CMD(raw, vendor, model)
	return p_payload
	
# 41 0F
def RF_NDEF_ABORT_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_NDEF_ABORT_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_NDEF_ABORT_RSP(raw, vendor, model)
	return p_payload

# 21 10
def RF_ISO_DEP_NAK_PRESENCE_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_CMD]
    (Empty)
	"""""""""""""""
	p_payload = Origin.RF_ISO_DEP_NAK_PRESENCE_CMD(raw, vendor, model)
	return p_payload

# 41 10
def RF_ISO_DEP_NAK_PRESENCE_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_ISO_DEP_NAK_PRESENCE_RSP(raw, vendor, model)
	return p_payload
	
# 61 10
def RF_ISO_DEP_NAK_PRESENCE_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_NTF]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_ISO_DEP_NAK_PRESENCE_NTF(raw, vendor, model)
	return p_payload
	
# 21 11
def RF_SET_FORCED_NFCEE_ROUTING_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_SET_FORCED_NFCEE_ROUTING_CMD]
    Forced NFCEE Routing State:		1 Octet
	Forced NFCEE Value Field:		0 or 2 Octet(s)
	﹂	Forced NFCEE				﹂	1 Octet
	﹂	Forced Power State			﹂	1 Octet
	"""""""""""""""
	p_payload = Origin.RF_SET_FORCED_NFCEE_ROUTING_CMD(raw, vendor, model)
	return p_payload
	
# 41 11
def RF_SET_FORCED_NFCEE_ROUTING_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[RF_SET_FORCED_NFCEE_ROUTING_RSP]
    Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.RF_SET_FORCED_NFCEE_ROUTING_RSP(raw, vendor, model)
	return p_payload
import nfc_forum_2_0_pkg.__table__ as NFC_table
from nfc_forum_2_0_pkg import NCI_Core as Origin

#       模板       #

# 20 00
def CORE_RESET_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_RESET_CMD]
	Reset Type: 1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_RESET_CMD(raw, vendor, model)
	return p_payload

# 40 00
def CORE_RESET_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_RESET_RSP]
    Status: 1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_RESET_RSP(raw, vendor, model)
	return p_payload

# 60 00
def CORE_RESET_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_RESET_NTF]
    Reset Trigger: 								1 Octet
    Configuration Status: 						1 Octet
    NCI Version: 								1 Octet
    Manufacturer ID: 							1 Octet
    Manufacturer Specific Information Length: 	1 Octet
    Manufacturer Specific Information: 			5 Octets
	﹂	Model ID: 								﹂	1 Octet
	﹂	Hw Ver nb: 								﹂	1 Octet
	﹂	ROM Code Ver nb: 						﹂	1 Octet
	﹂	FLASH Ver: 								﹂	2 Octet
	"""""""""""""""
	p_payload = Origin.CORE_RESET_NTF(raw, vendor, model)
	return p_payload

# 20 01
def CORE_INIT_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_INIT_CMD]
	Feature Enable: 2 Octets
	"""""""""""""""
	p_payload = Origin.CORE_INIT_CMD(raw, vendor, model)
	return p_payload

# 40 01
def CORE_INIT_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_INIT_RSP]
	Status:														1 Octet
	NFCC Features:												4 Octets
	Max Logical Connections:									1 Octet
	Max Routing Table Size:										2 Octets
	Max Control Packet Payload Size:							1 Octet
	Max Data Packet Payload Size of the Static HCI Connection:	1 Octet
	Number of Credits of the Static HCI Connection:				1 Octet
	Max NFC-V RF Frame Size: 									2 Octets
	Number of Supported RF Interfaces: 							1 Octet (n)
	Supported RF Interface [1..n]:								x+2 Octets
	﹂	Interface: 												﹂	1 Octet
	﹂	Number of Extensions: 									﹂	1 Octet (x)
	﹂	Extension List [0..x]:									﹂	x Octet(s)
	"""""""""""""""
	p_payload = Origin.CORE_INIT_RSP(raw, vendor, model)
	return p_payload

# 20 02
def CORE_SET_CONFIG_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_SET_CONFIG_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter [1..n]: 		m+2 Octets
	﹂	ID:					﹂	1 Octet
	﹂	Len: 				﹂	1 Octet (m)
	﹂	Val:				﹂	m Octet(s)
	"""""""""""""""
	p_payload = Origin.CORE_SET_CONFIG_CMD(raw, vendor, model)
	return p_payload

# 40 02
def CORE_SET_CONFIG_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_SET_CONFIG_RSP]
	Status: 				1 Octet
	Number of Parameters: 	1 Octet (n)
	Parameter ID [0..n]: 	1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_SET_CONFIG_RSP(raw, vendor, model)
	return p_payload

# 20 03
def CORE_GET_CONFIG_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_GET_CONFIG_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter ID [0..n]: 	1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_GET_CONFIG_CMD(raw, vendor, model)
	return p_payload

# 40 03
def CORE_GET_CONFIG_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_GET_CONFIG_RSP]
	Status: 				1 Octet
	Number of Parameters: 	1 Octet (n)
	Parameter [1..n]: 		m+2 Octets
	﹂	ID:					﹂	1 Octet
	﹂	Len: 				﹂	1 Octet (m)
	﹂	Val:				﹂	m Octet(s)
	"""""""""""""""
	p_payload = Origin.CORE_GET_CONFIG_RSP(raw, vendor, model)
	return p_payload

# 20 04
def CORE_CONN_CREATE_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_CONN_CREATE_CMD]
	Destination Type: 							1 Octet
	Number of Destination-specific Parameters: 	1 Octet (n)
	Destination-specific Parameter [0..n]: 		m+2 Octets
	﹂	Type:									﹂	1 Octet
	﹂	Len: 									﹂	1 Octet (m)
	﹂	Val:									﹂	m Octet(s)
	"""""""""""""""
	p_payload = Origin.CORE_CONN_CREATE_CMD(raw, vendor, model)
	return p_payload

# 40 04
def CORE_CONN_CREATE_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_CONN_CREATE_RSP]
	Status: 						1 Octet
	Max Data Packet Payload Size:	1 Octet
	Initial Number of Credits:		1 Octet
	Conn ID:						1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_CONN_CREATE_RSP(raw, vendor, model)
	return p_payload

# 20 05
def CORE_CONN_CLOSE_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_CONN_CLOSE_CMD]
	Conn ID:	1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_CONN_CLOSE_CMD(raw, vendor, model)
	return p_payload

# 40 05
def CORE_CONN_CLOSE_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_CONN_CLOSE_RSP]
	Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_CONN_CLOSE_RSP(raw, vendor, model)
	return p_payload

# 60 06
def CORE_CONN_CREDITS_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_CONN_CREDITS_NTF]
	Number of Entries:	1 Octet (n)
	Entry [1..n]: 		2 Octets
	﹂	Conn ID:		﹂	1 Octet
	﹂	Credits: 		﹂	1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_CONN_CREDITS_NTF(raw, vendor, model)
	return p_payload

# 60 07
def CORE_GENERIC_ERROR_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_GENERIC_ERROR_NTF]
	Status:		1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_GENERIC_ERROR_NTF(raw, vendor, model)
	return p_payload

# 60 08
def CORE_INTERFACE_ERROR_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_INTERFACE_ERROR_NTF]
	Status:		1 Octet
	Conn ID:	1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_INTERFACE_ERROR_NTF(raw, vendor, model)
	return p_payload

# 20 09
def CORE_SET_POWER_SUB_STATE_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_SET_POWER_SUB_STATE_CMD]
	Power State:	1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_SET_POWER_SUB_STATE_CMD(raw, vendor, model)
	return p_payload

# 40 09
def CORE_SET_POWER_SUB_STATE_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[CORE_SET_POWER_SUB_STATE_RSP]
    Status: 1 Octet
	"""""""""""""""
	p_payload = Origin.CORE_SET_POWER_SUB_STATE_RSP(raw, vendor, model)
	return p_payload

import nfc_forum_2_0_pkg.__table__ as NFC_table
from nfc_forum_2_0_pkg import NFCEE_Management as Origin

#       模板       #

# 22 00
def NFCEE_DISCOVER_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_DISCOVER_CMD]
    (Empty)
	"""""""""""""""
	return Origin.NFCEE_DISCOVER_CMD(raw, vendor, model)

# 42 00
def NFCEE_DISCOVER_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_DISCOVER_RSP]
    Status:				1 Octet
	Number of NFCEEs:	1 Octet
	"""""""""""""""
	return Origin.NFCEE_DISCOVER_RSP(raw, vendor, model)

# 62 00
def NFCEE_DISCOVER_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_DISCOVER_NTF]
    NFCEE ID: 									1 Octet
	NFCEE Status: 								1 Octet
	Number of Protocol Information Entries: 	1 Octet (n)
	Supported NFCEE Protocols [0..n]:  			n Octet(s)
	Number of NFCEE Information TLVs: 			1 Octet
	NFCEE Information TLV [0..m]: 				x+2 Octet
	﹂	Type:									﹂	1 Octet
	﹂	Length:									﹂	1 Octet (x)
	﹂	Value: 									﹂	x Octet(s)
	NFCEE Power Supply: 						1 Octet
	"""""""""""""""
	return Origin.NFCEE_DISCOVER_NTF(raw, vendor, model)

# 22 01
def NFCEE_MODE_SET_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_MODE_SET_CMD]
    NFCEE ID:			1 Octet
	NFCEE Mode:			1 Octet
	"""""""""""""""
	return Origin.NFCEE_MODE_SET_CMD(raw, vendor, model)

# 42 01
def NFCEE_MODE_SET_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_MODE_SET_RSP]
    Status:		1 Octet
	"""""""""""""""
	return Origin.NFCEE_MODE_SET_RSP(raw, vendor, model)
		
# 62 01
def NFCEE_MODE_SET_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_MODE_SET_NTF]
    Status:		1 Octet
	"""""""""""""""
	return Origin.NFCEE_MODE_SET_NTF(raw, vendor, model)

# 62 02
def NFCEE_STATUS_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_STATUS_NTF]
    NFCEE ID:			1 Octet
	NFCEE Status:		1 Octet
	"""""""""""""""
	return Origin.NFCEE_STATUS_NTF(raw, vendor, model)

# 22 03
def NFCEE_POWER_AND_LINK_CNTRL_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_POWER_AND_LINK_CNTRL_CMD]
    NFCEE ID:								1 Octet
	NFCEE Power and Link Configuration:		1 Octet
	"""""""""""""""
	return Origin.NFCEE_POWER_AND_LINK_CNTRL_CMD(raw, vendor, model)
			
# 42 03
def NFCEE_POWER_AND_LINK_CNTRL_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_POWER_AND_LINK_CNTRL_RSP]
    Status:		1 Octet
	"""""""""""""""
	return Origin.NFCEE_POWER_AND_LINK_CNTRL_RSP(raw, vendor, model)
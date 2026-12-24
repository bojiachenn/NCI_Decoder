import nfc_forum_2_3_pkg.__table__ as NFC_table
import fields
from range_lookup import lookup

handler = fields.handler(lambda vendor, model: NFC_table)

def NFCEE_ID(r, label):
	"""label: 80 (name of the ID or of its range)"""
	nfcee_id = r.hex()
	int(nfcee_id, 16)	# a missing ID (too short Value of a TLV) is an error, not RFU
	print(label+":", nfcee_id, "("+lookup(NFC_table.tbl_nfcee_id, nfcee_id)+")")

# 22 00
@handler
def NFCEE_DISCOVER_CMD(r):
	"""""""""""""""
		[NFCEE_DISCOVER_CMD]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))

# 42 00
@handler
def NFCEE_DISCOVER_RSP(r):
	"""""""""""""""
		[NFCEE_DISCOVER_RSP]
    Status:				1 Octet
	Number of NFCEEs:	1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
	r.count("  * Number of NFCEEs")

# 62 00
@handler
def NFCEE_DISCOVER_NTF(r):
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
	NFCEE_ID(r, "  * NFCEE ID")
	r.enum("  * NFCEE Status", "tbl_nfcee_disc_status")

	n = r.count("  * Number of Protocol Info Entries")
	if(n != 0):
		protos = fields.Reader(r.show("  * Supported NFCEE Protocols", n))
		for i in range(n):
			protos.choice("    * Protocol "+str(i), NFC_table.tbl_nfcee_proto)

	for _ in r.items(r.count("  * Number of NFCEE Info TLVs"), "NFCEE Info TLV", gap=""):
		tlv_type = r.hex()
		print("    * Type: "+lookup(NFC_table.tbl_tlv_type, tlv_type, "RFU ("+tlv_type+")"))
		v = fields.Reader(r.show("    * Val", r.count("    * Len")), NFC_table)

		if(tlv_type == "02"):
			v.show("      * PMm", 8)
			for j in range(v.count("      * Number of Entries")):
				print("       ~ [Entry_"+str(j)+"] ~   ")
				v.show("        * System Code", 2)
				v.show("        * Idm", 8)

		elif(tlv_type == "04"):
			v.show("      * NDEF max size", 4)
			v.power_state("      * Power State", 40)
			persistent = fields.bits(v.hex())[7] == "1"
			print("      * NDEF-NFCEE characteristics: NDEF message is "+("" if persistent else "not ")+"persistent.")

	r.choice("  * NFCEE Power Supply", {"00": "NFCC no control", "01": "NFCC control"})

# 22 01
@handler
def NFCEE_MODE_SET_CMD(r):
	"""""""""""""""
		[NFCEE_MODE_SET_CMD]
    NFCEE ID:			1 Octet
	NFCEE Mode:			1 Octet
	"""""""""""""""
	NFCEE_ID(r, "  * NFCEE ID")
	r.choice("  * NFCEE Mode", {"00": "Disable", "01": "Enable"})

# 42 01
@handler
def NFCEE_MODE_SET_RSP(r):
	"""""""""""""""
		[NFCEE_MODE_SET_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
		
# 62 01
@handler
def NFCEE_MODE_SET_NTF(r):
	"""""""""""""""
		[NFCEE_MODE_SET_NTF]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 62 02
@handler
def NFCEE_STATUS_NTF(r):
	"""""""""""""""
		[NFCEE_STATUS_NTF]
    NFCEE ID:			1 Octet
	NFCEE Status:		1 Octet
	"""""""""""""""
	NFCEE_ID(r, "  * NFCEE ID")
	r.choice("  * NFCEE Status", NFC_table.tbl_nfcee_status)

# 22 03
@handler
def NFCEE_POWER_AND_LINK_CNTRL_CMD(r):
	"""""""""""""""
		[NFCEE_POWER_AND_LINK_CNTRL_CMD]
    NFCEE ID:								1 Octet
	NFCEE Power and Link Configuration:		1 Octet
	"""""""""""""""
	NFCEE_ID(r, "  * NFCEE ID")
	r.choice("  * NFCEE Power and Link Cfg", {
		"00": "NFCC decides (default state).",
		"01": "NFCEE Power Supply always On.",
		"02": "NFCC to NFCEE Communication link always active when the NFCEE is powered on.",
		"03": "NFCEE Power supply and NFCC to NFCEE communication link are always on.",
	})
			
# 42 03
@handler
def NFCEE_POWER_AND_LINK_CNTRL_RSP(r):
	"""""""""""""""
		[NFCEE_POWER_AND_LINK_CNTRL_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
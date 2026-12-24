import __pkg_import__ as pkg_import
import fields
from range_lookup import lookup
from strict_hex import StrictHex

handler = fields.handler(pkg_import.tbl_import)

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
	r.enum("  * Status", "tbl_status_codes")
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
	r.nfcee_id("  * NFCEE ID")
	r.enum("  * NFCEE Status", "tbl_nfcee_disc_status")

	n = r.count("  * Number of Protocol Info Entries")
	if(n != 0):
		# read one octet at a time (bounds-checked) and print the line once complete
		protos = [r.hex() for _ in range(n)]
		print("  * Supported NFCEE Protocols:", "".join(f"{lookup(r.tables.tbl_nfcee_proto, p)} ({p}), " for p in protos))
	else:
		print()

	m = r.count("  * Number of NFCEE Info TLVs")
	if(m != 0):
		print("  * NFCEE Information:")
	for _ in r.items(m, "NFCEE Info TLV"):
		tlv_type = r.enum("    * Type", "tbl_tlv_type")
		tlv_val = r.show("    * Val", r.count("    * Len"))
		# bounds-checked like the payload itself: a Value shorter than its sub-fields
		# reports "Payload too short" (relative to the Value) instead of empty fields
		v = fields.Reader(StrictHex(tlv_val), r.tables)

		if(tlv_type == "02"):
			v.show("      * PMm", 8)
			for j in range(v.count("      * Number of Entries")):
				print("       ~ [Entry_"+str(j)+"] ~   ")
				v.show("        * System Code", 2)
				v.show("        * Idm", 8)

		elif(tlv_type == "04"):
			ndef_size = v.hex(4)
			print("      * NDEF max size:", fields.le(ndef_size, 0, 4), "Bytes", "("+ndef_size+")")
			v.power_state("      * Power State", 43)
			persistent = fields.bits(v.hex())[7] == "1"
			print("      * NDEF-NFCEE characteristics:", "Persistent" if persistent else "Not persistent")

	print()
	r.choice("  * NFCEE Power Supply", {
		"00": "NFCC control power supply for any NFCEE_UICCx",
		"01": "NFCC control power supply for NFCEE_eSE and NFCEE_NDEF",
	})

# 22 01
@handler
def NFCEE_MODE_SET_CMD(r):
	"""""""""""""""
		[NFCEE_MODE_SET_CMD]
    NFCEE ID:			1 Octet
	NFCEE Mode:			1 Octet
	"""""""""""""""
	r.nfcee_id("  * NFCEE ID")
	r.choice("  * NFCEE Mode", {"00": "Disable", "01": "Enable"})

# 42 01
@handler
def NFCEE_MODE_SET_RSP(r):
	"""""""""""""""
		[NFCEE_MODE_SET_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
		
# 62 01
@handler
def NFCEE_MODE_SET_NTF(r):
	"""""""""""""""
		[NFCEE_MODE_SET_NTF]
    Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")

# 62 02
@handler
def NFCEE_STATUS_NTF(r):
	"""""""""""""""
		[NFCEE_STATUS_NTF]
    NFCEE ID:			1 Octet
	NFCEE Status:		1 Octet
	"""""""""""""""
	r.nfcee_id("  * NFCEE ID")
	r.enum("  * NFCEE Status", "tbl_nfcee_status")

# 22 03
@handler
def NFCEE_POWER_AND_LINK_CNTRL_CMD(r):
	"""""""""""""""
		[NFCEE_POWER_AND_LINK_CNTRL_CMD]
    NFCEE ID:								1 Octet
	NFCEE Power and Link Configuration:		1 Octet
	"""""""""""""""
	r.nfcee_id("  * NFCEE ID")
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
	r.enum("  * Status", "tbl_status_codes")
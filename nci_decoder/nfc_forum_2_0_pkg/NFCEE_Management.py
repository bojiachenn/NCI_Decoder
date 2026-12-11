# import nfc_forum_pkg.__table__ as NFC_table
import __pkg_import__ as pkg_import
import range_lookup
from strict_hex import StrictHex

# 22 00
def NFCEE_DISCOVER_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_DISCOVER_CMD]
    (Empty)
	"""""""""""""""
	# print("NFCEE_DISCOVER_CMD")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0
	print('{0:^25}'.format("(Empty)"))
	# print("")
	return p_payload

# 42 00
def NFCEE_DISCOVER_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_DISCOVER_RSP]
    Status:				1 Octet
	Number of NFCEEs:	1 Octet
	"""""""""""""""
	# print("NFCEE_DISCOVER_RSP")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0
	
	status = raw[p_payload:(p_payload+2*1)]	
	print("  * Status: "+NFC_table.tbl_status_codes.get(status,"RFU"), "("+status+")")
	p_payload = p_payload + 2*1
	
	num_nfcee  =raw[p_payload:(p_payload+2*1)]	
	n = int(num_nfcee,16)
	print("  * Number of NFCEEs:", n)
	p_payload = p_payload + 2*1
	# print("")
	return p_payload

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
	# print("NFCEE_DISCOVER_NTF")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0

	nfcee_id = raw[p_payload:(p_payload+2*1)]
	nfcee_id_range = range_lookup.find_range_key(NFC_table.tbl_nfcee_id, int(nfcee_id, 16))
	print("  * NFCEE ID:", nfcee_id, NFC_table.tbl_nfcee_id.get(nfcee_id, ""), NFC_table.tbl_nfcee_id.get(nfcee_id_range, ""))
	p_payload = p_payload + 2*1
	
	nfcee_status = raw[p_payload:(p_payload+2*1)]
	print("  * NFCEE Status: "+NFC_table.tbl_nfcee_disc_status.get(nfcee_status,"RFU")+" ("+nfcee_status+")")
	p_payload = p_payload + 2*1

	num_proto_info = raw[p_payload:(p_payload+2*1)]
	n = int(num_proto_info, 16)
	print("  * Number of Protocol Info Entries:", n)
	p_payload = p_payload + 2*1

	if(n != 0):
		# read one octet at a time (bounds-checked) and print the line once complete
		protos = ""
		for i in range(n):
			nfcee_proto = raw[p_payload:(p_payload+2*1)]
			protos += range_lookup.lookup(NFC_table.tbl_nfcee_proto, nfcee_proto) + " (" + nfcee_proto + "), "
			p_payload = p_payload + 2*1
		print("  * Supported NFCEE Protocols:", protos)
	else:
		print()

	num_nfcee_info_tlv = raw[p_payload:(p_payload+2*1)]	
	m = int(num_nfcee_info_tlv, 16)
	print("  * Number of NFCEE Info TLVs:", m)
	p_payload = p_payload + 2*1
	
	if(m != 0):
		print("  * NFCEE Information:")
		for i in range(m):
			print()
			print("   ~ [NFCEE Info TLV_"+str(i)+"] ~  ")
			tlv_type = raw[p_payload:(p_payload+2*1)]
			tlv_type = range_lookup.find_range_key(NFC_table.tbl_tlv_type, int(tlv_type, 16)) or tlv_type
			print("    * Type: "+NFC_table.tbl_tlv_type.get(tlv_type,"RFU"), "("+raw[p_payload:(p_payload+2*1)]+")")
			p_payload = p_payload + 2*1		

			tlv_len = raw[p_payload:(p_payload+2*1)]
			x = int(tlv_len, 16)
			print("    * Len:", x)
			p_payload = p_payload + 2*1	

			# bounds-checked like the payload itself: a Value shorter than its sub-fields
			# reports "Payload too short" (relative to the Value) instead of empty fields
			tlv_val = StrictHex(raw[p_payload:(p_payload+2*x)])
			print("    * Val: "+tlv_val)

			if(tlv_type == "02"):
				print("      * PMm: "+tlv_val[0:16])
				num_entry = int(tlv_val[16:18],16)
				print("      * Number of Entries:", num_entry)
				for j in range(num_entry):
					print("       ~ [Entry_"+str(j)+"] ~   ")
					print("        * System Code: "+tlv_val[18 + 2*10*j : 18 + 2*10*j + 2*2])
					print("        * Idm: "+tlv_val[18 + 2*10*j + 2*2 : 18 + 2*10*j + 2*10])
					# print("")

			elif(tlv_type == "04"):
				ndef_size = tlv_val[0:8]
				print("      * NDEF max size:", int(ndef_size[6:8] + ndef_size[4:6] + ndef_size[2:4] + ndef_size[0:2], 16), "Bytes", "("+ndef_size+")")
				pwr_state = tlv_val[8:10]
				pwr_state_b = bin(int(pwr_state,16))[2::].zfill(8)
				print("      * Power State: "+pwr_state_b+" ("+pwr_state+")")
				for j in range (5,-1,-1):
					print('{0:<43}'.format("       ~ "+NFC_table.tbl_pwr_state.get(j,"RFU")+":"), end="")
					if(pwr_state_b[7-j:8-j] == "1"):
						print('{0:<10}'.format("Apply"))
					else:
						print('{0:<10}'.format("Not apply"))
				ndef_nfcee_char = tlv_val[10:12]
				ndef_nfcee_char_b0 = bin(int(ndef_nfcee_char,16))[2::].zfill(8)[7:8]
				if(ndef_nfcee_char_b0 == "0"):
					print("      * NDEF-NFCEE characteristics:", "Not persistent")
				elif(ndef_nfcee_char_b0 == "1"):
					print("      * NDEF-NFCEE characteristics:", "Persistent")

			p_payload = p_payload + 2*x	
			
			# if(i < m-1):
			# 	print("")
	print()
	nfcee_pwr_sup = raw[p_payload:(p_payload+2*1)]
	if(nfcee_pwr_sup == "00"):
		print("  * NFCEE Power Supply: "+"NFCC control power supply for any NFCEE_UICCx")
	elif(nfcee_pwr_sup == "01"):
		print("  * NFCEE Power Supply: "+"NFCC control power supply for NFCEE_eSE and NFCEE_NDEF")
	else:
		print("  * NFCEE Power Supply: "+"RFU"+" ("+nfcee_pwr_sup+")")
	p_payload = p_payload + 2*1	
	# print("")
	return p_payload

# 22 01
def NFCEE_MODE_SET_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_MODE_SET_CMD]
    NFCEE ID:			1 Octet
	NFCEE Mode:			1 Octet
	"""""""""""""""
	# print("NFCEE_MODE_SET_CMD")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0
	
	nfcee_id = raw[p_payload:(p_payload+2*1)]
	nfcee_id_range = range_lookup.find_range_key(NFC_table.tbl_nfcee_id, int(nfcee_id, 16))
	print("  * NFCEE ID:", nfcee_id, NFC_table.tbl_nfcee_id.get(nfcee_id, ""), NFC_table.tbl_nfcee_id.get(nfcee_id_range, ""))
	p_payload = p_payload + 2*1

	nfcee_mode = raw[p_payload:(p_payload+2*1)]
	if(nfcee_mode == "00"):
		print("  * NFCEE Mode: "+"Disable")
	elif(nfcee_mode == "01"):
		print("  * NFCEE Mode: "+"Enable")
	else:
		print("  * NFCEE Mode: "+"RFU"+" ("+nfcee_mode+")")
	p_payload = p_payload + 2*1	
	# print("")
	return p_payload

# 42 01
def NFCEE_MODE_SET_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_MODE_SET_RSP]
    Status:		1 Octet
	"""""""""""""""
	# print("NFCEE_MODE_SET_RSP")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0
	
	status = raw[p_payload:(p_payload+2*1)]	
	print("  * Status: "+NFC_table.tbl_status_codes.get(status,"RFU"), "("+status+")")
	p_payload = p_payload + 2*1
	# print("")
	return p_payload
		
# 62 01
def NFCEE_MODE_SET_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_MODE_SET_NTF]
    Status:		1 Octet
	"""""""""""""""
	# print("NFCEE_MODE_SET_NTF")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0
	
	status = raw[p_payload:(p_payload+2*1)]	
	print("  * Status: "+NFC_table.tbl_status_codes.get(status,"RFU"), "("+status+")")
	p_payload = p_payload + 2*1
	# print("")
	return p_payload

# 62 02
def NFCEE_STATUS_NTF(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_STATUS_NTF]
    NFCEE ID:			1 Octet
	NFCEE Status:		1 Octet
	"""""""""""""""
	# print("NFCEE_STATUS_NTF")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0
	
	nfcee_id = raw[p_payload:(p_payload+2*1)]
	nfcee_id_range = range_lookup.find_range_key(NFC_table.tbl_nfcee_id, int(nfcee_id, 16))
	print("  * NFCEE ID:", nfcee_id, NFC_table.tbl_nfcee_id.get(nfcee_id, ""), NFC_table.tbl_nfcee_id.get(nfcee_id_range, ""))
	p_payload = p_payload + 2*1

	nfcee_status = raw[p_payload:(p_payload+2*1)]
	print("  * NFCEE Status: "+range_lookup.lookup(NFC_table.tbl_nfcee_status, nfcee_status), "("+nfcee_status+")")
	p_payload = p_payload + 2*1	
	# print("")
	return p_payload

# 22 03
def NFCEE_POWER_AND_LINK_CNTRL_CMD(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_POWER_AND_LINK_CNTRL_CMD]
    NFCEE ID:								1 Octet
	NFCEE Power and Link Configuration:		1 Octet
	"""""""""""""""
	# print("NFCEE_POWER_AND_LINK_CNTRL_CMD")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0
	
	nfcee_id = raw[p_payload:(p_payload+2*1)]
	nfcee_id_range = range_lookup.find_range_key(NFC_table.tbl_nfcee_id, int(nfcee_id, 16))
	print("  * NFCEE ID:", nfcee_id, NFC_table.tbl_nfcee_id.get(nfcee_id, ""), NFC_table.tbl_nfcee_id.get(nfcee_id_range, ""))
	p_payload = p_payload + 2*1

	nfcee_cfg = raw[p_payload:(p_payload+2*1)]
	if(nfcee_cfg == "00"):
		print("  * NFCEE Power and Link Cfg: "+"NFCC decides (default state).")
	elif(nfcee_cfg == "01"):
		print("  * NFCEE Power and Link Cfg: "+"NFCEE Power Supply always On.")
	elif(nfcee_cfg == "02"):
		print("  * NFCEE Power and Link Cfg: "+"NFCC to NFCEE Communication link always active when the NFCEE is powered on.")
	elif(nfcee_cfg == "03"):	
		print("  * NFCEE Power and Link Cfg: "+"NFCEE Power supply and NFCC to NFCEE communication link are always on.")
	else:
		print("  * NFCEE Power and Link Cfg: "+"RFU"+" ("+nfcee_cfg+")")
	p_payload = p_payload + 2*1	
	# print("")
	return p_payload
			
# 22 03
def NFCEE_POWER_AND_LINK_CNTRL_RSP(raw, vendor="None", model="None"):
	"""""""""""""""
		[NFCEE_POWER_AND_LINK_CNTRL_RSP]
    Status:		1 Octet
	"""""""""""""""
	# print("NFCEE_POWER_AND_LINK_CNTRL_RSP")
	NFC_table = pkg_import.tbl_import(vendor, model)
	p_payload = 0
	
	status = raw[p_payload:(p_payload+2*1)]	
	print("  * Status: "+NFC_table.tbl_status_codes.get(status,"RFU"), "("+status+")")
	p_payload = p_payload + 2*1
	# print("")
	return p_payload
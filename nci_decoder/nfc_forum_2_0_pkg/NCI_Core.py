import __pkg_import__ as pkg_import
import fields
from range_lookup import lookup
from strict_hex import ValTooShort, strict_val, val_too_short_line

handler = fields.handler(pkg_import.tbl_import)

# 20 00
@handler
def CORE_RESET_CMD(r):
	"""""""""""""""
		[CORE_RESET_CMD]
	Reset Type: 1 Octet
	"""""""""""""""
	r.enum("  * Reset Type", "tbl_cfg_status")

# 40 00
@handler
def CORE_RESET_RSP(r):
	"""""""""""""""
		[CORE_RESET_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")

# 60 00
@handler
def CORE_RESET_NTF(r):
	"""""""""""""""
		[CORE_RESET_NTF]
    Reset Trigger: 								1 Octet
    Configuration Status: 						1 Octet
    NCI Version: 								1 Octet
    Manufacturer ID: 							1 Octet
    Manufacturer Specific Information Length: 	1 Octet
    Manufacturer Specific Information: 			n Octets
	"""""""""""""""
	r.enum("  * Reset Trigger", "tbl_rst_trig")
	r.enum("  * Config Status", "tbl_cfg_status")
	r.enum("  * NCI Version", "tbl_nci_ver")
	mfg_id = r.hex()
	print("  * Manufacturer ID:", "Info is not available." if mfg_id == "00" else mfg_id)
	n = int(r.hex(), 16)
	if(n != 0):
		r.show("  * Manufacturer Specific Info", n)

# 20 01
@handler
def CORE_INIT_CMD(r):
	"""""""""""""""
		[CORE_INIT_CMD]
	Feature Enable: 2 Octets
	"""""""""""""""
	r.show("  * Feature Enable", 2, "-- RFU")

# 40 01
@handler
def CORE_INIT_RSP(r):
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
	r.enum("  * Status", "tbl_status_codes")

	nfcc_feature = r.show("  * NFCC Features", 4) # +" --refer to table 10"
	oct_0, oct_1, oct_2, oct_3 = (fields.bits(nfcc_feature[i:i+2]) for i in range(0, 8, 2))
	def feature(name, text):
		print('{0:<40}'.format("     ~ "+name+": ")+text)
	def features(octet, table, first, last):
		for i in range(first, last-1, -1):
			feature(lookup(table, i), "Support" if octet[7-i] == "1" else "Not support")

	print("\n    * Octet 0: "+oct_0)
	feature("Active Communication Mode", "Support" if oct_0[3] == "1" else "Not support")
	feature("HCI Network Support", "Implements as defined in [ETSI_102622]" if oct_0[4] == "1" else "Not implement")
	feature("Discovery Cfg Mode", {
		"00": "The DH is the only entity that configs the NFCC.",
		"01": "The NFCC can receive configs from the DH and other NFCEEs.",
	}.get(oct_0[5:7], "RFU"))
	feature("Discovery Freq Cfg", "Supported in RF_DISCOVER_CMD" if oct_0[7] == "1" else "Ignored in RF_DISCOVER_CMD")
	print("\n    * Octet 1: "+oct_1)
	features(oct_1, r.tables.tbl_nfcc_feat_oct1, 6, 1)
	print("\n    * Octet 2: "+oct_2)
	features(oct_2, r.tables.tbl_nfcc_feat_oct2, 3, 0)
	print("\n    * Octet 3: "+oct_3+" -- Proprietary")
	# print('{0:<40}'.format("     ~ "+"Octet_3 is reserved for proprietary capabilities"))
	print()

	max_logical_conn = r.hex()
	if(int(max_logical_conn, 16) >= 15 and r.vendor == "None"): # 0x0F - 0xFF
		print("  * Max Logical Connections: RFU ("+max_logical_conn+")")
	else: # 0x00 - 0x0E
		print("  * Max Logical Connections:", int(max_logical_conn, 16), "("+max_logical_conn+")")
	r.count("  * Max Routing Table Size", show_hex=True, n=2)
	max_ctl_pkg_size = r.hex()
	if(int(max_ctl_pkg_size, 16) < 32): # Invalid
		print("  * Max Control Packet Payload Size: Invalid size ("+max_ctl_pkg_size+")")
	else: # 32 - 255
		print("  * Max Control Packet Payload Size:", int(max_ctl_pkg_size, 16), "("+max_ctl_pkg_size+")")
	r.count("  * Max Data Packet Payload Size of the Static HCI Connection", show_hex=True)
	r.count("  * Number of Credits of the Static HCI Connection", show_hex=True)
	r.count("  * Max NFC-V RF Frame Size", show_hex=True, n=2)

	n = r.count("  * Number of Supported RF Interfaces")
	print("  * Supported RF Interface: "+r.rest())   # bounds-checked like the payload (JS reads the list from the main reader)
	for _ in r.items(n, "RF_IF"):
		r.enum("    * Interface", "tbl_rf_if")
		for j in range(r.count("    * Number of Extensions")):
			r.enum("    * Extension "+str(j), "tbl_rf_if_exten")

# 20 02
@handler
def CORE_SET_CONFIG_CMD(r):
	"""""""""""""""
		[CORE_SET_CONFIG_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter [1..n]: 		m+2 Octets
	﹂	ID:					﹂	1 Octet
	﹂	Len: 				﹂	1 Octet (m)
	﹂	Val:				﹂	m Octet(s)
	"""""""""""""""
	CONFIG_PARAMS(r)

# 40 02
@handler
def CORE_SET_CONFIG_RSP(r):
	"""""""""""""""
		[CORE_SET_CONFIG_RSP]
	Status: 				1 Octet
	Number of Parameters: 	1 Octet (n)
	Parameter ID [0..n]: 	1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
	n = r.count("  * Number of Params")
	if(n != 0):
		print("  * Set Param ID:")
	for i in range(n):
		r.enum("    * ID "+str(i), "tbl_cfg_para")

# 20 03
@handler
def CORE_GET_CONFIG_CMD(r):
	"""""""""""""""
		[CORE_GET_CONFIG_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter ID [0..n]: 	1 Octet
	"""""""""""""""
	n = r.count("  * Number of Params")
	print("  * Get Param ID:")
	for i in range(n):
		r.enum("    * ID "+str(i), "tbl_cfg_para")

# 40 03
@handler
def CORE_GET_CONFIG_RSP(r):
	"""""""""""""""
		[CORE_GET_CONFIG_RSP]
	Status: 				1 Octet
	Number of Parameters: 	1 Octet (n)
	Parameter [1..n]: 		m+2 Octets
	﹂	ID:					﹂	1 Octet
	﹂	Len: 				﹂	1 Octet (m)
	﹂	Val:				﹂	m Octet(s)
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
	CONFIG_PARAMS(r)

# 20 04
@handler
def CORE_CONN_CREATE_CMD(r):
	"""""""""""""""
		[CORE_CONN_CREATE_CMD]
	Destination Type: 							1 Octet
	Number of Destination-specific Parameters: 	1 Octet (n)
	Destination-specific Parameter [0..n]: 		m+2 Octets
	﹂	Type:									﹂	1 Octet
	﹂	Len: 									﹂	1 Octet (m)
	﹂	Val:									﹂	m Octet(s)
	"""""""""""""""
	r.enum("  * Destination Type", "tbl_dest_type")
	for _ in r.items(r.count("  * Number of Destination-specific Params"), "Dest-spec Parameter"):
		ds_type = r.enum("    * Type", "tbl_d_spec_type")
		ds_val = r.show("    * Val", r.count("    * Len"))
		octet0, octet1 = ds_val[0:2], ds_val[2:4]

		# RF Discovery ID(Table 67) + RF Protocol(Table 133)
		if(ds_type == "00"):
			print("      * RF Discovery ID: "+lookup(r.tables.tbl_rf_dis_id, octet0), "("+octet0+")")
			print("      * RF Protocol: "+lookup(r.tables.tbl_rf_proto, octet1), "("+octet1+")")

		# NFCEE ID(Table 116) + NFCEE Interface Protocol(Table 136)
		elif(ds_type == "01"):
			nfcee_id_text = lookup(r.tables.tbl_nfcee_id, octet0)
			if(nfcee_id_text.startswith("(") and nfcee_id_text.endswith(")")):
				nfcee_id_text = nfcee_id_text[1:-1]
			print("      * NFCEE ID: "+nfcee_id_text, "("+octet0+")")
			print("      * NFCEE Interface Protocol: "+lookup(r.tables.tbl_nfcee_proto, octet1), "("+octet1+")")

		else:
			print("      ~ Type "+ds_type+":", "For proprietary use" if int(ds_type, 16) >= 0xA0 else "RFU")

# 40 04
@handler
def CORE_CONN_CREATE_RSP(r):
	"""""""""""""""
		[CORE_CONN_CREATE_RSP]
	Status: 						1 Octet
	Max Data Packet Payload Size:	1 Octet
	Initial Number of Credits:		1 Octet
	Conn ID:						1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
	r.count("  * Max Data Packet Payload Size")
	num_credits = r.hex()
	print("  * Initial Number of Credits:", r.tables.tbl_init_credits.get(num_credits, int(num_credits, 16)))
	print("  * Conn ID:", CONN_ID_TEXT(r.hex(), r.tables))

# 20 05
@handler
def CORE_CONN_CLOSE_CMD(r):
	"""""""""""""""
		[CORE_CONN_CLOSE_CMD]
	Conn ID:	1 Octet
	"""""""""""""""
	print("  * Conn ID:", CONN_ID_TEXT(r.hex(), r.tables))

# 40 05
@handler
def CORE_CONN_CLOSE_RSP(r):
	"""""""""""""""
		[CORE_CONN_CLOSE_RSP]
	Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")

# 60 06
@handler
def CORE_CONN_CREDITS_NTF(r):
	"""""""""""""""
		[CORE_CONN_CREDITS_NTF]
	Number of Entries:	1 Octet (n)
	Entry [1..n]: 		2 Octets
	﹂	Conn ID:		﹂	1 Octet
	﹂	Credits: 		﹂	1 Octet
	"""""""""""""""
	for _ in r.items(r.count("  * Number of Entries"), "Entry"):
		print("    * Conn ID:", CONN_ID_TEXT(r.hex(), r.tables))
		r.count("    * Credits")

# 60 07
@handler
def CORE_GENERIC_ERROR_NTF(r):
	"""""""""""""""
		[CORE_GENERIC_ERROR_NTF]
	Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")

# 60 08
@handler
def CORE_INTERFACE_ERROR_NTF(r):
	"""""""""""""""
		[CORE_INTERFACE_ERROR_NTF]
	Status:		1 Octet
	Conn ID:	1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
	print("  * Conn ID:", CONN_ID_TEXT(r.hex(), r.tables))

# 20 09
@handler
def CORE_SET_POWER_SUB_STATE_CMD(r):
	"""""""""""""""
		[CORE_SET_POWER_SUB_STATE_CMD]
	Power State:	1 Octet
	"""""""""""""""
	pwr_state = r.choice("  * Power State", {
		"00": "Switched On State",
		"01": "Switched On Sub-State 1",
		"02": "Switched On Sub-State 2",
		"03": "Switched On Sub-State 3",
	})
	if(pwr_state in ("00", "01", "02", "03")):
		print("    * Screen:", "On" if pwr_state in ("00", "02") else "Off")
		print("    * Device:", "Unlocked" if pwr_state in ("00", "01") else "Locked")

# 40 09
@handler
def CORE_SET_POWER_SUB_STATE_RSP(r):
	"""""""""""""""
		[CORE_SET_POWER_SUB_STATE_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")


def CONFIG_PARAMS(r):
	"""Shared by CORE_SET_CONFIG_CMD and CORE_GET_CONFIG_RSP: Number of Parameters, then ID, Len and Val of each."""
	for _ in r.items(r.count("  * Number of Params"), "Param"):
		para_id = r.enum("    * ID", "tbl_cfg_para")
		m = r.count("    * Len")
		if (m != 0):
			VALUE_OF_CFG_PARA(para_id, r.hex(m), r.tables)

def CONN_ID_TEXT(conn_id, NFC_table):
	# Conn ID is the low 4 bits of the octet (upper bits are RFU)
	conn = int(conn_id, 16) & 0x0F
	return str(conn)+" ("+NFC_table.tbl_conn_id.get(bin(conn)[2::].zfill(4), "Dynamically assigned by the NFCC")+")"

def BIT_RATE_TEXT(val, NFC_table):
	# Table 132: defined value, 80-FE proprietary, anything else RFU
	text = lookup(NFC_table.tbl_bit_rates, val, None)
	if(text is not None):
		return text
	try:
		n = int(val, 16) if len(val) == 2 else -1
	except ValueError:
		n = -1
	if(n >= 0x80 and n <= 0xFE):
		return "For proprietary use"
	return "RFU"

# 1-octet bit-field parameters: decoded from the first octet only if Len > 1
CFG_BITFIELD_1OCT = ('02', '13', '2A', '30', '31', '32', '38', '3C', '50', '5C', '62', '82', '85')

# All parameters defined as 1 octet of which only the first is decoded if Len > 1
CFG_1OCT = CFG_BITFIELD_1OCT + ('60',)

# Parameters that print their "* Val:" line themselves; it is the plain hex value for all others
CFG_WITH_OWN_VAL_LINE = ('00', '10', '18', '21', '3E', '52', '53', '55', '5B', '60', '68', '80', '81', '83')

def VALUE_OF_CFG_PARA(id, val, NFC_table, body=None):
	"""body: a vendor's own VALUE_OF_CFG_PARA_BODY (it can hand the parameters it does not change back to this one)."""
	len_warning = None
	if(id in CFG_1OCT and len(val) > 2):
		len_warning = "      * Warning: Len "+str(len(val)//2)+", expected 1 (raw "+val+")"
		val = val[0:2]
	try:
		(body or VALUE_OF_CFG_PARA_BODY)(id, strict_val(val), NFC_table)
	except ValTooShort as e:
		print(val_too_short_line(e, val))
	if(len_warning is not None):
		print(len_warning)

def VALUE_OF_CFG_PARA_BODY(id, val, NFC_table):
	if(id in CFG_BITFIELD_1OCT):
		val_b = fields.bits(val)
		print("    * Val:", val_b, "("+val+")")
	elif(id not in CFG_WITH_OWN_VAL_LINE):
		print("    * Val:", val)

	# Common Discovery Parameters
	if(id == '00'): # TOTAL_DURATION
		print("    * Val:", int(val[2:4]+val[0:2], 16), "ms", "("+val+")")
	elif(id == '02'): # CON_DISCOVERY_PARAM
		print('{0:<20}'.format("     ~ Polling Mode:"), "Enabled" if val_b[7] == '1' else "Disabled")
		print('{0:<20}'.format("     ~ DH-NFCEE:"), "Disabled" if val_b[6] == '1' else "Enabled")
	elif(id == '03'): # POWER_STATE
		print("     ~ Current CORE_GET_CONFIG_CMD apply for Switched Off State" if val == '02' else "     ~ RFU")
	# Poll Mode – Discovery Parameters (NFC-A, NFC-B, NFC-F, ISO-DEP, NFC-V)
	elif(id == '08' or id == '11' or id == '19'): # PA_BAIL_OUT, PB_BAIL_OUT, PF_BAIL_OUT
		tech = {'08': 'NFC-A', '11': 'NFC-B', '19': 'NFC-F', }[id]
		print("     ~ Bail out when "+tech+" Technology has been detected:", {'00': "Not apply", '01': "Apply"}.get(val, "RFU"))
	elif(id == '09' or id == '14' or id == '1A' or id == '2F'): # PA_DEVICES_LIMIT, PB_DEVICES_LIMIT, PF_DEVICES_LIMIT, PV_DEVICES_LIMIT
		print("     ~ As defined in [ACTIVITY] for the Collision Resolution Activity.")
	elif(id == '10'): # PB_AFI
		print("    * Val:", val)
		print("     ~ Application family identifier (as defined in [DIGITAL]).")
	elif(id == '12'): # PB_ATTRIB_PARAM1
		print("     ~ The values and coding of this parameter SHALL be as defined in [DIGITAL] for Param 1 of the ATTRIB command.")
	elif(id == '13'): # PB_SENSB_REQ_PARAM
		print("     ~ Extended SENSB_RES:", "Support" if val_b[3] == '1' else "Not support")
	elif(id == '18' or id == '21' or id == '3E' or id == '5B' or id == '68'): # PF_BIT_RATE, PI_BIT_RATE, LB_BIT_RATE, LI_A_BIT_RATE, PACM_BIT_RATE
		print("    * Val:", BIT_RATE_TEXT(val, NFC_table), "("+val+")")
	elif(id == '20'): # PI_B_H_INFO
		print("     ~ Higher layer INF field of the ATTRIB Command (as defined in [DIGITAL]).")
	# Poll Mode – NFC-DEP Discovery Parameters
	elif(id == '28'): # PN_NFC_DEP_PSL
		print("     ~ Bit Rates and Length Reduction:", {'00': "Highest available", '01': "Maintain"}.get(val, "RFU"))
	elif(id == '29'): # PN_ATR_REQ_GEN_BYTES
		print("     ~ General Bytes for ATR_REQ.")
	elif(id == '2A' or id == '62'): # PN_ATR_REQ_CONFIG, LN_ATR_RES_CONFIG
		print("     ~ NOTE: Needs to be always set to 0x30 for LLCP")
		print("     ~ Value for LR:", val_b[2:4])
	# Listen Mode – NFC-A Discovery Parameters
	elif(id == '30'): # LA_BIT_FRAME_SDD
		print("     ~ Bit Frame SDD value to be sent in Byte 1 of SENS_RES. This is a 5-bit value.")
	elif(id == '31'): # LA_PLATFORM_CONFIG
		print("     ~ Platform Configuration value to be sent in Byte 2 of SENS_RES. This is a 4-bit value.")
	elif(id == '32'): # LA_SEL_INFO
		print("     ~ NFC-DEP Protocol:", "Supported" if val_b[1] == '1' else "Not supported")
		print("     ~ ISO-DEP Protocol:", "Supported" if val_b[2] == '1' else "Not supported")
	elif(id == '33'): # LA_NFCID1
		print("     ~ NFCID1 as defined in [DIGITAL].")
	# Listen Mode – NFC-B Discovery Parameters
	elif(id == '38'): # LB_SENSB_INFO
		print("     ~ ISO-DEP Protocol:", "Supported" if val_b[7] == '1' else "Not supported")
	elif(id == '39'): # LB_NFCID0
		print("     ~ NFCID0 as defined in [DIGITAL].")
	elif(id == '3A'): # LB_APPLICATION_DATA
		print("     ~ Application Data (Bytes 6-9) of SENSB_RES (as defined in [DIGITAL]).")
	elif(id == '3B'): # LB_SFGI
		print("     ~ Start-Up Frame Guard Time, as defined in [DIGITAL].")
	elif(id == '3C'): # LB_FWI_ADC_FO
		print("     ~ Frame Waiting time Integer:", int(val_b[0:4], 2), "("+val_b[0:4]+")")
		print("     ~ b3 of ADC Coding field of SENSB_RES (Byte 12) as defined in [DIGITAL]", "("+val_b[5]+")") # [DIGITAL] counts bits from 1: its b3 is b2 of Table 37
		print("     ~ If set to 1b DID MAY be used. Otherwise it SHALL NOT be used.", "("+val_b[7]+")")
	# Listen Mode – T3T Discovery Parameters
	elif(int(id, 16) >= 64 and int(id, 16) <= 79): # LF_T3T_IDENTIFIERS_1~16 (0x40~0x4F)
		print("     ~ System Code of T3T Emulation:", val[0:4])
		print("     ~ NFCID2 for the T3T Platform:", val[4:20])
		if(len(val) > 20): # NCI 1.x: 10 octets, no PAD field
			print("     ~ PAD0, PAD1, MRTI_check, MRTI_update and PAD2 of SENSF_RES:", val[20:36])
	elif(id == '52'): # LF_T3T_MAX
		if(int(val, 16) <= 16):
			print("    * Val:", int(val, 16))
		else:
			print("    * Val:", "RFU", "("+val+")")
	elif(id == '53'): # LF_T3T_FLAGS
		octets_b = [fields.bits(val[0:2]), fields.bits(val[2:4])]
		print("    * Val:", *octets_b, "("+val+")")
		for i in range(16):
			enabled = octets_b[i//8][7 - i%8] == '1'
			print('{0:<30}'.format("     ~ LF_T3T_IDENTIFIERS_"+str(i+1)+":"), "Enabled" if enabled else "Disabled")
	elif(id == '55'): # LF_T3T_RD_ALLOWED
		if(val in ('00', '01')):
			print("    * Val:", val)
			print("     ~ The NFCC "+("SHALL NOT" if val == '00' else "MAY")+" include RD bytes in its SENSF_RES if it receives a SENSF_REQ with RC set to 0x02.")
		else:
			print("    * Val:", "RFU", "("+val+")")
	# Listen Mode – NFC-F Discovery Parameters
	elif(id == '50'): # LF_PROTOCOL_TYPE
		print("     ~ NFC-DEP Protocol:", "Supported" if val_b[6] == '1' else "Not supported")
	# Listen Mode – ISO-DEP Discovery Parameters
	elif(id == '58'): # LI_A_RATS_TB1
		print("     ~ RATS Response Interface Byte TB(1) (defined in [DIGITAL]).")
	elif(id == '59'): # LI_A_HIST_BY
		print("     ~ Historical Bytes (only applicable for Type 4A Tag) (defined in [DIGITAL]).")
	elif(id == '5A'): # LI_B_H_INFO_RESP
		print("     ~ Higher Layer – Response field of the ATTRIB response (defined in [DIGITAL]).")
	elif(id == '5C'): # LI_A_RATS_TC1
		print("     ~ If set to 1b DID MAY be used. Otherwise it SHALL NOT be used.", "("+val_b[6]+")")
	elif(id == '60'): # LN_WT
		# WT is an exponent (0..14), not milliseconds: RWT = (256*16/fc) * 2^WT (ECMA-340 12.5.1.2.1).
		# Only the low 4 bits count, the others are RFU.
		n = int(val, 16) & 0x0F
		print("    * Val:", n, "("+val+")")
		if(n <= 14):
			ms = (256 * 16) / 13.56e6 * 2 ** n * 1000
			print("     ~ Waiting Time defined in [DIGITAL]: RWT = 256*16/fc * 2^WT = "+"{:.3f}".format(ms)+" ms")
		else:
			print("     ~ Waiting Time defined in [DIGITAL]: RFU (WT > 14)")
		if(val[0] != '0'):
			print("      * Warning: upper 4 bits are RFU, expected 0 (raw "+val+")")
	elif(id == '61'): # LN_ATR_RES_GEN_BYTES
		print("     ~ General Bytes in ATR_RES (defined in [DIGITAL]).")
	# Other Parameters
	elif(id == '80' or id == '81'):
		ntf = {
			'80': "RF_FIELD_INFO_NTF", # RF_FIELD_INFO
			'81': "RF_NFCEE_ACTION_NTF", # RF_NFCEE_ACTION
		}[id]
		if(val in ('00', '01')):
			print("    * Val:", val)
			print("     ~", ntf+":", "Disabled" if val == '00' else "Enabled")
		else:
			print("    * Val:", "RFU", "("+val+")")
	elif(id == '82'): # NFCDEP_OP
		print("     ~ Waiting Time:", "<= 10" if val_b[3] == '1' else "<= WT_(NFCDEP,MAX)")
		if(val_b[4] == '1'):
			print("     ~ All PDUs indicating chaining (MI bit set) SHALL use the maximum number of Transport Data Bytes.")
		if(val_b[5] == '1'):
			print("     ~ Info PDU with no Transport Data Bytes SHALL NOT be sent.")
		if(val_b[6] == '1'):
			print("     ~ NFC-DEP Initiator SHALL use the ATTENTION command only as the error recovery procedure described in [DIGITAL].")
		if(val_b[7] == '1'):
			print("     ~ NFC-DEP Target SHALL NOT send RTOX requests.")
	elif(id == '83'): # LLCP_VERSION
		major = int(val[0:1], 16)
		minor = int(val[1:2], 16)
		print("    * Val:", str(major)+"."+str(minor), "("+val+")")
	elif(id == '85'): # NFCC_CONFIG_CONTROL
		print("     ~ NFCC is "+("not " if val_b[7] == '0' else "")+"allowed to manage RF config.")
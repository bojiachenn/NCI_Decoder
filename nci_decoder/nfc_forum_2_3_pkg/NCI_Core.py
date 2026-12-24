import nfc_forum_2_3_pkg.__table__ as NFC_table
import fields

handler = fields.handler(lambda vendor, model: NFC_table)

# 20 00
@handler
def CORE_RESET_CMD(r):
	"""""""""""""""
		[CORE_RESET_CMD]
	Reset Type: 1 Octet
	"""""""""""""""
	r.choice("  * Reset Type", NFC_table.tbl_cfg_status)

# 40 00
@handler
def CORE_RESET_RSP(r):
	"""""""""""""""
		[CORE_RESET_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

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
	r.choice("  * Rest Trigger", NFC_table.tbl_rst_trig)
	r.choice("  * Config Status", NFC_table.tbl_cfg_status)
	nci_ver = r.hex()
	print("  * NCI Version: ", str(int(nci_ver[0], 16))+"."+str(int(nci_ver[1], 16)), " ("+nci_ver+")", sep="")
	mfg_id = r.hex()
	print("  * Manufacturer ID:", "Info is not available." if mfg_id == "00" else mfg_id)
	r.show("  * Manufacturer Specific Info", int(r.hex(), 16))

# 20 01
@handler
def CORE_INIT_CMD(r):
	"""""""""""""""
		[CORE_INIT_CMD]
	Feature Enable: 2 Octets
	"""""""""""""""
	r.show("  * Feature Enable", 2, "--refer to Table 9")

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
	r.choice("  * Status", NFC_table.tbl_status_codes)

	nfcc_feature = r.show("  * NFCC Features", 4) # +" --refer to table 10"
	oct_0, oct_1, oct_2, oct_3 = (fields.bits(nfcc_feature[i:i+2]) for i in range(0, 8, 2))
	def feature(name, text):
		print('{0:<40}'.format("     ~ "+name+": ")+text)
	def features(octet, table, first, last):
		for i in range(first, last-1, -1):
			feature(table.get(i, "RFU"), "Support" if octet[7-i] == "1" else "Not support")

	print("    * octet0: "+oct_0)
	feature("Removal Detection in Poll Mode", "Support" if oct_0[2] == "1" else "Not support") # new
	feature("Active Communication Mode", "Support" if oct_0[3] == "1" else "Not support")
	feature("HCI Network Support", "As defined in [ETSI_102622]" if oct_0[4] == "1" else "Not implement")
	feature("Discovery Cfg Mode", {
		"00": "The DH is the only entity that configs the NFCC.",
		"01": "The NFCC can receive configs from the DH and other NFCEEs.",
	}.get(oct_0[5:7], "RFU"))
	feature("Discovery Freq Cfg", "Supported in RF_DISCOVER_CMD" if oct_0[7] == "1" else "Ignored in RF_DISCOVER_CMD")
	print("    * octet1: "+oct_1)
	features(oct_1, NFC_table.tbl_nfcc_feat_oct1, 6, 1)
	print("    * octet2: "+oct_2)
	features(oct_2, NFC_table.tbl_nfcc_feat_oct2, 3, 0)
	print("    * octet3: "+oct_3)
	print("     ~ Octet_3 is reserved for proprietary capabilities")

	max_logical_conn = r.hex()
	if(int(max_logical_conn, 16) >= 15 and r.vendor == "None"): # 0x0F - 0xFF
		print("  * Max Logical Connections: RFU ("+max_logical_conn+")")
	else: # 0x00 - 0x0E
		print("  * Max Logical Connections:", int(max_logical_conn, 16))
	print("  * Max Routing Table Size:", int(r.hex(2), 16))
	max_ctl_pkg_size = r.hex()
	if(int(max_ctl_pkg_size, 16) < 32): # Invalid
		print("  * Max Control Packet Payload Size: Invalid size ("+max_ctl_pkg_size+")")
	else: # 32 - 255
		print("  * Max Control Packet Payload Size:", int(max_ctl_pkg_size, 16))
	r.count("  * Max Data Packet Payload Size of the Static HCI Connection")
	r.count("  * Number of Credits of the Static HCI Connection")
	print("  * Max NFC-V RF Frame Size:", int(r.hex(2), 16))

	n = r.count("  * Number of Supported RF Interfaces")
	rf_if = fields.Reader(r.rest())
	print("  * Supported RF Interface: "+rf_if.raw)
	for _ in rf_if.items(n, "RF_IF", gap=""):
		rf_if.choice("    * Interface", NFC_table.tbl_rf_if)
		for j in range(rf_if.count("    * Number of Extensions")):
			rf_if.choice("    * Extension "+str(j), NFC_table.tbl_rf_if_exten)
	r.p += rf_if.p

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
	r.choice("  * Status", NFC_table.tbl_status_codes)
	n = r.count("  * Number of Params")
	if(n != 0):
		print("  * Param ID:")
	for i in range(n):
		r.choice("    * ID "+str(i), NFC_table.tbl_cfg_para)

# 20 03
@handler
def CORE_GET_CONFIG_CMD(r):
	"""""""""""""""
		[CORE_GET_CONFIG_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter ID [0..n]: 	1 Octet
	"""""""""""""""
	n = r.count("  * Number of Params")
	print("  * Param ID:")
	for i in range(n):
		r.choice("    * ID "+str(i), NFC_table.tbl_cfg_para)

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
	r.choice("  * Status", NFC_table.tbl_status_codes)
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
	for _ in r.items(r.count("  * Number of Destination-specific Params"), "Dest-spec Parameter", gap=""):
		ds_type = r.choice("    * Type", NFC_table.tbl_d_spec_type)
		ds_val = r.show("    * Val", r.count("    * Len"))
		octet0, octet1 = ds_val[0:2], ds_val[2:4]

		# RF Discovery ID(Table 67) + RF Protocol(Table 133)
		if(ds_type == "00"):
			print("      * RF Discovery ID:", NFC_table.tbl_rf_dis_id.get(octet0, octet0))
			print("      * RF Protocol: "+NFC_table.tbl_rf_proto.get(octet1, "RFU ("+octet1+")"))

		# NFCEE ID(Table 116) + NFCEE Interface Protocol(Table 136)
		elif(ds_type == "01"):
			if(octet0 in ("00", "01", "FF")):
				print("      * NFCEE ID:", {"00": "DH NFCEE ID", "01": "HCI Network NFCEE ID", "FF": "RFU (FF)"}[octet0])
			else:
				print("      * NFCEE ID: "+octet0)
				print("0x02-0x0F: Reserved for further static IDs.")
				print("0x10-0x7F: NFCEE IDs, for NFCEEs that are outside of the HCI Network. Dynamically assigned by the NFCC.")
				print("0x80-0xFE: HCI-NFCEE IDs, for HCI-NFCEEs that are inside of the HCI Network. Dynamically assigned by the NFCC.")
			print("      * NFCEE Interface Protocol: "+NFC_table.tbl_nfcee_proto.get(octet1, "RFU ("+octet1+")"))

		else:
			print("    * Val: "+ds_val)
			print("0x02-0x9F: RFU")
			print("0xA0-0xFF: For proprietary use")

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
	r.choice("  * Status", NFC_table.tbl_status_codes)
	r.count("  * Max Data Packet Payload Size")
	num_credits = r.hex()
	print("  * Initial Number of Credits:", NFC_table.tbl_init_credits.get(num_credits, int(num_credits, 16)))
	CONN_ID(r, "  * Conn ID:")

# 20 05
@handler
def CORE_CONN_CLOSE_CMD(r):
	"""""""""""""""
		[CORE_CONN_CLOSE_CMD]
	Conn ID:	1 Octet
	"""""""""""""""
	CONN_ID(r, "  * Conn ID:")

# 40 05
@handler
def CORE_CONN_CLOSE_RSP(r):
	"""""""""""""""
		[CORE_CONN_CLOSE_RSP]
	Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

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
	for _ in r.items(r.count("  * Number of Entries"), "Entry", gap=""):
		CONN_ID(r, "    * Conn ID:")
		r.count("    * Credits")

# 60 07
@handler
def CORE_GENERIC_ERROR_NTF(r):
	"""""""""""""""
		[CORE_GENERIC_ERROR_NTF]
	Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 60 08
@handler
def CORE_INTERFACE_ERROR_NTF(r):
	"""""""""""""""
		[CORE_INTERFACE_ERROR_NTF]
	Status:		1 Octet
	Conn ID:	1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
	CONN_ID(r, "  * Conn ID: ")

# 20 09
@handler
def CORE_SET_POWER_SUB_STATE_CMD(r):
	"""""""""""""""
		[CORE_SET_POWER_SUB_STATE_CMD]
	Power State:	1 Octet
	"""""""""""""""
	r.choice("  * Power State", {
		"00": "Switched On State",
		"01": "Switched On Sub-State 1",
		"02": "Switched On Sub-State 2",
		"03": "Switched On Sub-State 3",
	})

# 40 09
@handler
def CORE_SET_POWER_SUB_STATE_RSP(r):
	"""""""""""""""
		[CORE_SET_POWER_SUB_STATE_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)


def CONFIG_PARAMS(r):
	"""Shared by CORE_SET_CONFIG_CMD and CORE_GET_CONFIG_RSP: Number of Parameters, then ID, Len and Val of each."""
	for _ in r.items(r.count("  * Number of Params"), "Param", gap=""):
		para_id = r.choice("    * ID", NFC_table.tbl_cfg_para)
		m = r.count("    * Len")
		if (m != 0):
			VALUE_OF_CFG_PARA(para_id, r.hex(m), NFC_table)

def CONN_ID(r, label):
	conn_id = r.hex()
	print(label, int(conn_id, 16), "("+NFC_table.tbl_conn_id.get(fields.bits(conn_id)[4:], "Dynamically assigned by the NFCC"))

# Parameters that print "* Val: 00001010 (0A)"
CFG_BITFIELD = ('02', '13', '2A', '30', '31', '32', '38', '3C', '50', '5C', '62', '82', '85',
				'69') # WLC-P_CAP_POWER_CLASS
# Parameters that print their "* Val:" line themselves; it is the plain hex value for all others
CFG_WITH_OWN_VAL_LINE = ('00', '10', '18', '21', '3E', '52', '53', '55', '5B', '60', '68', '6A', '6B', '80', '81', '83')

def VALUE_OF_CFG_PARA(id, val, NFC_table):
	if(id in CFG_BITFIELD):
		val_b = fields.bits(val)
		print("    * Val:", val_b, "("+val+")")
	elif(id not in CFG_WITH_OWN_VAL_LINE):
		print("    * Val:", val)

	# Common Discovery Parameters
	if(id == '00'): # TOTAL_DURATION
		print("    * Val:", int(val, 16), "ms")
	elif(id == '02'): # CON_DISCOVERY_PARAM
		print('{0:<20}'.format("     ~ Polling Mode:"), "Enabled" if val_b[7] == '1' else "Disabled")
		print('{0:<20}'.format("     ~ DH-NFCEE:"), "Disabled" if val_b[6] == '1' else "Enabled")
	elif(id == '03'): # POWER_STATE
		print("     ~ The config params of the current CORE_GET_CONFIG_CMD apply for Switched Off State" if val == '02' else "     ~ RFU")
	# Poll Mode – Discovery Parameters (NFC-A, NFC-B, NFC-F, ISO-DEP, NFC-V)
	elif(id == '08' or id == '11' or id == '19'): # PA_BAIL_OUT, PB_BAIL_OUT, PF_BAIL_OUT
		print({
			'00': "     ~ No bail out during Poll Mode in Discovery activity.",
			'01': "     ~ Bail out Poll Mode when NFC Technology has been detected.",
		}.get(val, "     ~ RFU"))
	elif(id == '09' or id == '14' or id == '1A' or id == '2F'): # PA_DEVICES_LIMIT, PB_DEVICES_LIMIT, PF_DEVICES_LIMIT, PV_DEVICES_LIMIT
		print("     ~ As defined in [ACTIVITY] for the Collision Resolution Activity.")
	elif(id == '10'): # PB_AFI
		print("    * Val: ", val)
		print("     ~ Application family identifier (as defined in [DIGITAL]).")
	elif(id == '12'): # PB_ATTRIB_PARAM1
		print("     ~ The values and coding of this parameter SHALL be as defined in [DIGITAL] for Param 1 of the ATTRIB command.")
	elif(id == '13'): # PB_SENSB_REQ_PARAM
		print("     ~ Extended SENSB_RES:", "Support" if val_b[3] == '1' else "Not support")
	elif(id == '18' or id == '21' or id == '3E' or id == '5B' or id == '68'): # PF_BIT_RATE, PI_BIT_RATE, LB_BIT_RATE, LI_A_BIT_RATE, PACM_BIT_RATE
		print("    * Val:", NFC_table.tbl_bit_rates.get(val, "For proprietary use ("+val+")"))
	elif(id == '20'):
		print("     ~ Higher layer INF field of the ATTRIB Command (as defined in [DIGITAL]).")
	# Poll Mode – NFC-DEP Discovery Parameters
	elif(id == '28'): # PN_NFC_DEP_PSL
		print({
			'00': "     ~ Highest available Bit Rates and highest available Length Reduction.",
			'01': "     ~ Maintain the Bit Rates and Length Reduction.",
		}.get(val, "     ~ RFU"))
	elif(id == '29'): # PN_ATR_REQ_GEN_BYTES
		print("     ~ General Bytes for ATR_REQ.")
	elif(id == '2A' or id == '62'): # PN_ATR_REQ_CONFIG, LN_ATR_RES_CONFIG
		print("     ~ Value for LR (as defined in [DIGITAL])")
		print("     ~ NOTE: Needs to be always set to 0x30 for LLCP")
	# Listen Mode – NFC-A Discovery Parameters
	elif(id == '30'): # LA_BIT_FRAME_SDD
		print("     ~ Bit Frame SDD value to be sent in Byte 1 of SENS_RES. This is a 5-bit value.")
	elif(id == '31'): # LA_PLATFORM_CONFIG
		print("     ~ Bit Frame SDD value to be sent in Byte 2 of SENS_RES. This is a 4-bit value.")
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
		print("     ~ b3 of ADC Coding field of SENSB_RES (Byte 12) as defined in [DIGITAL]", "("+val_b[5]+")")
		print("     ~ If set to 1b DID MAY be used. Otherwise it SHALL NOT be used.", "("+val_b[7]+")")
	# Listen Mode – T3T Discovery Parameters
	elif(int(id, 16) >= 64 and int(id, 16) <= 79): # LF_T3T_IDENTIFIERS_1~16 (0x40~0x4F)
		print("     ~ System Code of T3T Emulation:", val[0:4])
		print("     ~ NFCID2 for the T3T Platform:", val[4:20])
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
			enabled = octets_b[1 - i//8][7 - i%8] == '1'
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
		print("    * Val:", int(val, 16), "ms ("+val+")")
		print("     ~ Waiting Time defined in [DIGITAL].")
	elif(id == '61'): # LN_ATR_RES_GEN_BYTES
		print("     ~ General Bytes in ATR_RES (defined in [DIGITAL]).")
	# POLL WLC-P–WLC Parameters (new)
	elif(id == '6A'): # TOT_POWER_STEPS
		print("    * Val:", int(val, 16), "step ("+val+")")
	elif(id == '6B'): # WLC_AUTO_CAPABILITIES
		print("    * Val:", int(val, 16), "step ("+val+")")
		for i, tag in ((3, "T5T"), (4, "T4BT"), (5, "T4AT"), (6, "T3T"), (7, "T2T")):
			if(fields.bits(val)[i] == '1'):
				print("     ~ NFCC as Wireless Charging Poller supports the WLC protocol for "+tag+".")
	# Other Parameters
	elif(id == '80' or id == '81'):
		meanings = {
			'80': { # RF_FIELD_INFO
				'00': "The NFCC is not allowed to send RF Field Info NTF to the DH.",
				'01': "The NFCC is allowed to send RF Field Info NTF to the DH.",
			},
			'81': { # RF_NFCEE_ACTION
				'00': "The NFCC SHALL NOT send RF_NFCEE_ACTION_NTF to the DH.",
				'01': "The NFCC SHALL send RF_NFCEE_ACTION_NTF to the DH upon the triggers described in this section.",
			},
		}[id]
		if(val in meanings):
			print("    * Val:", val)
			print("     ~ "+meanings[val])
		else:
			print("    * Val:", "RFU", "("+val+")")
	elif(id == '82'): # NFCDEP_OP
		print("     ~ Waiting Time:", "10 or less" if val_b[3] == '1' else "WT_(NFCDEP,MAX) or less")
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
	elif(id == '86'): # RF_WLC_STATUS_CONFIG
		print({
			'00': "     ~ The NFCC is not allowed to send RF_WLC_STATUS_NTF Notifications to the DH.",
			'01': "     ~ The NFCC is allowed to send RF_WLC_STATUS_NTF Notifications to the DH.",
		}.get(val, "     ~ 0x02-0x7F RFU, 0x80-0xFF Proprietary"))
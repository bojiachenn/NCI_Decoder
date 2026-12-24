import nfc_forum_2_3_pkg.__table__ as NFC_table
from nfc_forum_2_3_pkg.NFCEE_Management import NFCEE_ID
import fields
from range_lookup import lookup

handler = fields.handler(lambda vendor, model: NFC_table)

def NAME_BY_RANGE(table, value):
	"""Name of the value or of its range; RFU always with the hex value"""
	int(value, 16)	# a missing value is an error, not RFU
	name = lookup(table, value)
	return name if name != "RFU" else "RFU ("+value+")"

def TLV_PARAMS(r, table):
	"""Number of Parameters, then ID, Len and Val of each"""
	for _ in r.items(r.count("  * Number of Params"), "Param", gap=""):
		r.choice("    * ID", table)
		m = r.count("    * Len")
		if (m != 0):
			r.show("    * Val", m)

def WLC_CONDITION(r, meanings):
	status = r.hex()
	other = "Proprietary" if int(status, 16) >= 128 else "RFU"
	print("  * WLC Status Condition:", meanings.get(status, other+" ("+status+")"))

# 21 00
@handler
def RF_DISCOVER_MAP_CMD(r):
	"""""""""""""""
		[RF_DISCOVER_MAP_CMD]
	Number of Mapping Configurations:	1 Octet (n)
	Mapping Configuration [1..n]: 		3 Octets
	﹂	RF Protocol:					﹂	1 Octet
	﹂	Mode: 							﹂	1 Octet
	﹂	RF Interface: 					﹂	1 Octet
	"""""""""""""""
	for _ in r.items(r.count("  * Number of Mapping Configs", show_hex=True), "Mapping Cfg", gap=""):
		r.choice("    * RF Protocol", NFC_table.tbl_rf_proto)
		r.choice("    * Mode", NFC_table.tbl_mode)
		r.choice("    * RF Interface", NFC_table.tbl_rf_if)

# 41 00
@handler
def RF_DISCOVER_MAP_RSP(r):
	"""""""""""""""
		[RF_DISCOVER_MAP_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

@handler
def LISTEN_MODE_ROUTING_INFO(r):
	"""""""""""""""
		共用
		[RF_SET_LISTEN_MODE_ROUTING_CMD]
		[RF_GET_LISTEN_MODE_ROUTING_NTF]
	More:						1 Octet
	Number of Routing Entries:	1 Octet (n)
	Routing Entry [1..n]: 		x+2 Octets
	﹂	Qualifier-Type:			﹂	1 Octet
	﹂	Length: 				﹂	1 Octet (x)
	﹂	Value: 					﹂	x Octet
	"""""""""""""""
	r.choice("  * More", NFC_table.tbl_more)
	for i in r.items(r.count("  * Number of Routing Entries", show_hex=True), "Routing Entry", gap=""):
		q_type = r.hex()
		print("    * Type: "+NFC_table.tbl_L_mode_routing_entry_type.get(q_type[1], "RFU ("+q_type+")"))
		q_type_b = fields.bits(q_type) # ref to Table 52
		if (q_type_b[1] == "1"):
			print("     ~ Routing is blocked for the power modes where it is not supported.")
		if (q_type_b[2] == "1"):
			print("     ~ Match is allowed when the SELECT AID is shorter than the AID in this routing table entry.")
		if (q_type_b[3] == "1"):
			print("     ~ Match is allowed when the SELECT AID is longer than the AID in this routing table entry.")

		x = r.count("    * Len")
		v = fields.Reader(r.show("    * Val", x), NFC_table)
		NFCEE_ID(v, "      * Route")
		v.power_state("      * Power State", 35)

		if (q_type[1] == "0"):
			"""""""""""""""
				[Table 54: Value Field for Technology-based Routing]
			Technology:		1 Octet
			"""""""""""""""
			v.choice("      * Technology", NFC_table.tbl_rf_tech)

		elif (q_type[1] == "1"):
			"""""""""""""""
				[Table 55: Value Field for Protocol-based Routing]
			Protocol:		1 Octet
			"""""""""""""""
			print("      * Protocol: "+NAME_BY_RANGE(NFC_table.tbl_rf_proto, v.hex()))

		elif (q_type[1] == "2"):
			"""""""""""""""
				[Table 56: Value Field for AID-based Routing]
			AID:		    0-16 Octets
			"""""""""""""""
			if(v.p < x):
				print("      * AID: "+v.rest())

		elif (q_type[1] == "3"):
			"""""""""""""""
				[Table 57: Value Field for System Code-based Routing]
			SC Route List:  2n Octets
			"""""""""""""""
			for j in range((x-2)//2):
				v.show("      * SC Route "+str(i), 2)

		elif (q_type[1] == "4"):
			"""""""""""""""
				[Table 58: Value Field for APDU Pattern-based Routing]
			Reference data:	n Octet(s)
			Mask:       	n Octet(s)
			"""""""""""""""
			data_len = (x-2)//2
			print("      * Reference data: "+v.peek())
			v.skip(data_len)
			print("      * Mask: "+v.peek())
			v.skip(data_len)

# 21 01
def RF_SET_LISTEN_MODE_ROUTING_CMD(raw, vendor="None", model="None"):
	return LISTEN_MODE_ROUTING_INFO(raw, vendor, model)

# 41 01
@handler
def RF_SET_LISTEN_MODE_ROUTING_RSP(r):
	"""""""""""""""
		[RF_SET_LISTEN_MODE_ROUTING_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 21 02
@handler
def RF_GET_LISTEN_MODE_ROUTING_CMD(r):
	"""""""""""""""
		[RF_GET_LISTEN_MODE_ROUTING_CMD]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))

# 41 02
@handler
def RF_GET_LISTEN_MODE_ROUTING_RSP(r):
	"""""""""""""""
		[RF_SET_LISTEN_MODE_ROUTING_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 61 02
def RF_GET_LISTEN_MODE_ROUTING_NTF(raw, vendor="None", model="None"):
	return LISTEN_MODE_ROUTING_INFO(raw, vendor, model)

# 21 03
@handler
def RF_DISCOVER_CMD(r):
	"""""""""""""""
		[RF_DISCOVER_CMD]
	Number of Configurations:		1 Octet (n)
	Configuration [0..n]: 			2 Octets
	﹂	RF Technology and Mode:		﹂	1 Octet
	﹂	Discovery Frequency: 		﹂	1 Octet
	"""""""""""""""
	for _ in r.items(r.count("  * Number of Configs", show_hex=True), "Config", gap=""):
		r.choice("    * Mode", NFC_table.tbl_rf_tech_mode)
		freq = int(r.hex(), 16)
		print("    * Discovery Freq:", freq if 1 <= freq <= 10 else "RFU")
	# print("  Note:Discovery Frequency: ")
	# print("  *-- 00/0B-FF: RFU")
	# print("  *-- 01: RF Technology and Mode will be executed in every discovery period")
	# print("  *-- 02-0A: These values are allowed for Poll Mode RF Technology and Mode values.")
	# print("  *--        This value specifies how often the Poll period of the specific RF Technology will be executed.")
	# print("  *--        For example, a value of 10 indicates that this Polling will be executed in every 10th discovery period.")

# 41 03
@handler
def RF_DISCOVER_RSP(r):
	"""""""""""""""
		[RF_DISCOVER_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

def RF_TECH_SPEC_PARA(rf_tech_mode, p):
	"""""""""""""""
		部分共用
		[RF_DISCOVER_NTF]
		[RF_INTF_ACTIVATED_NTF]
	"""""""""""""""
	rf_tech_mode_type = NFC_table.tbl_rf_tech_mode.get(rf_tech_mode,"RFU")
	if(rf_tech_mode_type == "A_PASSIVE_POLL"):
		"""""""""""""""
			[Table 68: Specific Parameters for NFC-A Poll Mode]
    	SENS_RES Response: 			2 Octets
    	NFCID1 Length: 				1 Octet
    	NFCID1: 					4, 7, or 10 Octets
    	SEL_RES Response Length:	1 Octet
    	SEL_RES Response: 			0 or 1 Octet
    	HRx Length: 				1 Octet
    	HRx: 						0 or 2 Octet(s)
		"""""""""""""""
		p.show("  * SENS_RES Response", 2)
		p.show("  * NFCID1", p.count("  * NFCID1 Len"))
		p.show("  * SEL_RES Rsp", p.count("  * SEL_RES Rsp Len"))
		l = p.count("  * HRx Len")
		if(l != 0):
			p.show("  * HRx", l)

	elif(rf_tech_mode_type == "A_PASSIVE_LISTEN"):
		"""""""""""""""
			[Table 69: Specific Parameters for NFC-A Listen Mode]
		(Empty)
		"""""""""""""""
		print("  * There is no RF Technology Specific Parameters")

	elif(rf_tech_mode_type == "B_PASSIVE_POLL"):
		"""""""""""""""
			[Table 70: Specific Parameters for NFC-B Poll Mode]
		SENSB_RES Response Length: 			1 Octet
		SENSB_RES Response: 				11 or 12 Octets
		"""""""""""""""
		p.show("  * SENSB_RES Rsp", p.count("  * SENSB_RES Rsp Len"))

	elif(rf_tech_mode_type == "B_PASSIVE_LISTEN"):
		"""""""""""""""
			[Table 71: Specific Parameters for NFC-B Listen Mode]
		SENSB_REQ Command:		1 Octet
		"""""""""""""""
		p.show("  * SENSB_REQ Command")

	elif(rf_tech_mode_type == "F_PASSIVE_POLL"):
		"""""""""""""""
			[Table 72: Specific Parameters for NFC-F Poll Mode]
		Bit Rate: 					1 Octet
		SENSF_RES Response Length: 	1 Octet
		SENSF_RES Response:			16 or 18 Octets
		"""""""""""""""
		p.choice("  * Bit Rate", {"01": "212 kbps", "02": "424 kbps"})
		p.show("  * SENSF_RES Rsp", p.count("  * SENSF_RES Rsp Len"))

	elif(rf_tech_mode_type == "F_PASSIVE_LISTEN"):
		"""""""""""""""
			[Table 73: Specific Parameters for NFC-F Listen Mode]
		Local NFCID2 Length: 	1 Octet
		Local NFCID2:			0 or 8 Octet(s)
		"""""""""""""""
		p.show("  * Local NFCID2", p.count("  * Local NFCID2 Len"))

	elif(rf_tech_mode_type == "V_PASSIVE_POLL"):
		"""""""""""""""
			[Table 74: Specific Parameters for NFC-V Poll Mode]
		RES_FLAG: 	1 Octet
		DSFID: 		1 Octet
		UID:		8 Octets
		"""""""""""""""
		p.show("  * RES_FLAG")
		p.show("  * DSFID")
		p.show("  * UID", 8)

	elif(rf_tech_mode_type == "ACTIVE_POLL"):
		"""""""""""""""
			[Table 75: Specific Parameters for NFC-ACM Poll Mode]
		ATR_RES Response Length: 	1 Octet (n)
		ATR_RES Response: 			n Octet(s)
		"""""""""""""""
		p.show("  * ATR_RES Rsp", p.count("  * ATR_RES Rsp Len"))

	elif(rf_tech_mode_type == "ACTIVE_LISTEN"):
		"""""""""""""""
			[Table 76: Specific Parameters for NFC-ACM Listen Mode]
		ATR_REQ Command Length: 	1 Octet (n)
		ATR_REQ Command: 			n Octet(s)
		"""""""""""""""
		p.show("  * ATR_REQ Cmd", p.count("  * ATR_REQ Cmd Len"))

	else:
		p.show("  * Proprietary parameters", p.left())

# 61 03
@handler
def RF_DISCOVER_NTF(r):
	"""""""""""""""
		[RF_DISCOVER_NTF]
    RF Discovery ID: 								1 Octet
    RF Protocol: 									1 Octet
    RF Technology and Mode: 						1 Octet
    Length of RF Technology Specific Parameters:	1 Octet (n)
    RF Technology Specific Parameters: 				0-n Octet(s)
    Notification Type: 								1 Octet
	"""""""""""""""
	rf_dis_id = r.hex()
	print("  * RF Discovery ID:", NFC_table.tbl_rf_dis_id.get(rf_dis_id, rf_dis_id))
	r.choice("  * RF Protocol", NFC_table.tbl_rf_proto)
	rf_tech_mode = r.choice("  * Mode", NFC_table.tbl_rf_tech_mode)
	RF_TECH_SPEC_PARA(rf_tech_mode, fields.Reader(r.hex(r.count("  * Len of RF Tech Specific Params"))))
	r.choice("  * NTF Type", {
		"00": "Last NTF (00)",
		"01": "Last NTF (due to NFCC reaching its resource limit) (01)",
		"02": "More NTF to follow (02)",
	})

# 21 04
@handler
def RF_DISCOVER_SELECT_CMD(r):
	"""""""""""""""
		[RF_DISCOVER_SELECT_CMD]
    RF Discovery ID:	1 Octet
    RF Protocol: 		1 Octet
    RF Interface:		1 Octet
	"""""""""""""""
	rf_dis_id = r.hex()
	print("  * RF Discovery ID:", NFC_table.tbl_rf_dis_id.get(rf_dis_id, rf_dis_id))
	rf_proto = r.choice("  * RF Protocol", NFC_table.tbl_rf_proto)
	print("  * RF Interface: "+NFC_table.tbl_rf_if.get(r.hex(), "RFU ("+rf_proto+")"))

# 41 04
@handler
def RF_DISCOVER_SELECT_RSP(r):
	"""""""""""""""
		[RF_DISCOVER_SELECT_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
		
# 61 05
@handler
def RF_INTF_ACTIVATED_NTF(r):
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
	rf_dis_id = r.hex()
	print("  * RF Discovery ID:", NFC_table.tbl_rf_dis_id.get(rf_dis_id, rf_dis_id))
	rf_if = r.choice("  * RF Interface", NFC_table.tbl_rf_if)
	r.choice("  * RF Protocol", NFC_table.tbl_rf_proto)
	activ_rf_tech_mode = r.choice("  * Activation Mode", NFC_table.tbl_rf_tech_mode)
	r.count("  * Max Data Size", show_hex=True)
	num_credits = r.hex()
	print("  * Number of Credits:", "Not used (FF)" if num_credits == "FF" else int(num_credits))

	l = r.count("  * Len of RF Tech Specific Params")
	if(l != 0):
		RF_TECH_SPEC_PARA(activ_rf_tech_mode, fields.Reader(r.hex(l)))

	r.choice("  * Data Mode", NFC_table.tbl_rf_tech_mode)
	r.choice("  * Tx", NFC_table.tbl_bit_rates)
	r.choice("  * Rx", NFC_table.tbl_bit_rates)
	n = r.count("  * Len of Activation Params")

	rf_if_type = NFC_table.tbl_rf_if.get(rf_if,"RFU")
	rf_tech_mode_type = NFC_table.tbl_rf_tech_mode.get(activ_rf_tech_mode,"RFU")
	if((rf_if_type, rf_tech_mode_type) == ("ISO-DEP", "A_PASSIVE_POLL")): # Table 95
		r.show("  * RATS Rsp", r.count("  * RATS Rsp Len", show_hex=True))
	elif((rf_if_type, rf_tech_mode_type) == ("ISO-DEP", "B_PASSIVE_POLL")): # Table 96
		r.show("  * ATTRIB Rsp", r.count("  * ATTRIB Rsp Len", show_hex=True))
	elif((rf_if_type, rf_tech_mode_type) == ("ISO-DEP", "A_PASSIVE_LISTEN")): # Table 98
		r.show("  * RATS Cmd Param")
	elif((rf_if_type, rf_tech_mode_type) == ("ISO-DEP", "B_PASSIVE_LISTEN")): # Table 99
		r.show("  * ATTRIB Cmd", r.count("  * ATTRIB Cmd Len"))
	elif(rf_if_type == "NFC-DEP" and rf_tech_mode_type in ("A_PASSIVE_POLL", "F_PASSIVE_POLL")): # Table 102
		r.show("  * ATR_RES Rsp", r.count("  * ATR_RES Rsp Len"))
	elif(rf_if_type == "NFC-DEP" and rf_tech_mode_type in ("A_PASSIVE_LISTEN", "F_PASSIVE_LISTEN")): # Table 103
		r.show("  * ATR_REQ Cmd", r.count("  * ATR_REQ Cmd Len"))
		r.choice("  * Data Exchange LR", NFC_table.tbl_len_rdu_val)
	elif(n > 0):
		r.show("  * Activation Params", n)

# 21 06
@handler
def RF_DEACTIVATE_CMD(r):
	"""""""""""""""
		[RF_DEACTIVATE_CMD]
    Deactivation Type:		1 Octet
	"""""""""""""""
	r.choice("  * Deactivation Type", NFC_table.tbl_deactivate_type)
	
# 41 06
@handler
def RF_DEACTIVATE_RSP(r):
	"""""""""""""""
		[RF_DEACTIVATE_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 61 06
@handler
def RF_DEACTIVATE_NTF(r):
	"""""""""""""""
		[RF_DEACTIVATE_NTF]
    Deactivation Type:		1 Octet
    Deactivation Reason:	1 Octet
	"""""""""""""""
	r.choice("  * Deactivation Type", NFC_table.tbl_deactivate_type)
	r.choice("  * Deactivation Reason", NFC_table.tbl_deactivate_reason)
	
# 61 07
@handler
def RF_FIELD_INFO_NTF(r):
	"""""""""""""""
		[RF_FIELD_INFO_NTF]
    RF Field Status:		1 Octet
	"""""""""""""""
	print("  * RF Field Status: "+NFC_table.tbl_rf_field_status.get(r.hex(), NFC_table.tbl_rf_field_status['00']))
	
# 21 08
@handler
def RF_T3T_POLLING_CMD(r):
	"""""""""""""""
		[RF_T3T_POLLING_CMD]
    SENSF_REQ_PARAMS:		4 Octets
	"""""""""""""""
	r.show("  * SENSF_REQ_PARAMS", 4)

# 41 08
@handler
def RF_T3T_POLLING_RSP(r):
	"""""""""""""""
		[RF_T3T_POLLING_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 61 08
@handler
def RF_T3T_POLLING_NTF(r):
	"""""""""""""""
		[RF_T3T_POLLING_RSP]
    Status:					1 Octet
	Number of Responses:	1 Octet (n)
	Responses [1..n]:		m+1 Octets
	﹂	Length:				﹂	1 Octet (m)
	﹂	SENSF_RES: 			﹂	m Octet(s)
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
	for _ in r.items(r.count("  * Number of Rsp", show_hex=True), "Rsp", gap=""):
		r.show("    * SENSF_RES", r.count("    * Len", show_hex=True))

# 61 09
@handler
def RF_NFCEE_ACTION_NTF(r):
	"""""""""""""""
		[RF_NFCEE_ACTION_NTF]
    NFCEE ID:					1 Octet
	Trigger:					1 Octet
	Supporting Data Length:		1 Octet
	Supporting Data:			n Octet(s)
	"""""""""""""""
	NFCEE_ID(r, "  * NFCEE ID")
	nfcee_ntf_trig = r.hex()
	print("  * Trigger: "+NAME_BY_RANGE(NFC_table.tbl_nfcee_ntf_trig, nfcee_ntf_trig))
	n = r.count("  * Supporting Data Len")
	data_val = r.hex(n)
	print("  * Supporting Data: ")
	if(nfcee_ntf_trig == "00"):
		print("    * AID: "+data_val)
	elif(nfcee_ntf_trig == "01"):
		print("    * RF Protocol: "+NFC_table.tbl_rf_proto.get(data_val, "RFU ("+data_val+")"))
	elif((nfcee_ntf_trig == "02") | (nfcee_ntf_trig == "05")):
		print("    * RF Technology: "+NFC_table.tbl_rf_tech.get(data_val, "RFU ("+data_val+")"))
	elif(nfcee_ntf_trig == "03"):
		print("    * SC Route: "+data_val)
	elif(nfcee_ntf_trig == "04"):
		print("    * Reference data: "+data_val[:2*(n//2)])
		print("    * Mask: "+data_val[2*(n//2):])

# 61 0A
@handler
def RF_NFCEE_DISCOVERY_REQ_NTF(r):
	"""""""""""""""
		[RF_NFCEE_DISCOVERY_REQ_NTF]
	Number of Information Entries:		1 Octet (n)
	Information Entry [1..n]:			x+2 Octets
	﹂	Type:							﹂	1 Octet
	﹂	Length:							﹂	1 Octet (x)
	﹂	Value: 							﹂	x Octet(s)
	"""""""""""""""
	for _ in r.items(r.count("  * Number Of Info Entries"), "Info Entry", gap=""):
		type_val = r.hex() # Table 85
		print("    * Type: "+lookup(NFC_table.tbl_nfcee_disc_req_type, type_val))
		v = fields.Reader(r.show("    * Val", r.count("    * Len")), NFC_table)
		if((type_val == "00") | (type_val == "01")):
			NFCEE_ID(v, "      * NFCEE")
			print("      * Mode: "+NAME_BY_RANGE(NFC_table.tbl_rf_tech_mode, v.hex()))
			v.choice("      * RF Protocol", NFC_table.tbl_rf_proto)

# 21 0B
@handler
def RF_PARAMETER_UPDATE_CMD(r):
	"""""""""""""""
		[RF_PARAMETER_UPDATE_CMD]
	Number of Parameters:					1 Octet (n)
	RF Communication Parameters [1..n]:		x+2 Octets
	﹂	ID:									﹂	1 Octet
	﹂	Length:								﹂	1 Octet (x)
	﹂	Value: 								﹂	x Octet(s)
	"""""""""""""""
	for i in range(r.count("  * Number of Params", show_hex=True)):
		print("   ~ [RF Communication "+str(i)+"] ~  ")
		id_val = r.choice("  * Type ID", NFC_table.tbl_rf_commu_para_id)
		para = fields.Reader(r.show("  * Val", r.count("  * Len")))
		if(id_val == "00"):	# Table 91
			para.choice("    * Mode", NFC_table.tbl_rf_tech_mode)
		elif(id_val == "01"):
			para.choice("    * Tx", NFC_table.tbl_bit_rates)
		elif(id_val == "02"):
			para.choice("    * Rx", NFC_table.tbl_bit_rates)
		elif(id_val == "03"): # Table 92
			b = fields.bits(para.show("    * NFC-B Data Exchange Config"))
			for name, value in (("Minimum TR0", b[0:2]), ("Minimum TR1", b[2:4]), ("Suppression of EoS", b[4]),
								("Suppression of SoS", b[5]), ("Minimum TR3", b[6:8])):
				print('{0:<25}{1:>2}'.format("     ~ "+name+":", value))

# 41 0B
@handler
def RF_PARAMETER_UPDATE_RSP(r):
	"""""""""""""""
		[RF_PARAMETER_UPDATE_RSP]
    Status:		1 Octet
	Number of Parameters:					1 Octet (n)
	RF Communication Parameters [1..n]:		1 Octets
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
	n = r.count("  * Number of Params")
	print("  * RF Communication Param ID: ")
	for i in range(n):
		r.choice("  * Type ID "+str(i), NFC_table.tbl_rf_commu_para_id)

# 21 0C
@handler
def RF_INTF_EXT_START_CMD(r):
	"""""""""""""""
		[RF_INTF_EXT_START_CMD]
	RF Interface Extension:		1 Octet
	Start Parameter Length:		1 Octet (x)
	Start Parameter: 			x Octet(s)
	"""""""""""""""
	r.choice("  * RF Interface Extension", NFC_table.tbl_rf_if_exten)
	r.show("  * Start Param", r.count("  * Start Param Len"))

# 41 0C
@handler
def RF_INTF_EXT_START_RSP(r):
	"""""""""""""""
		[RF_INTF_EXT_START_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 21 0D
@handler
def RF_INTF_EXT_STOP_CMD(r):
	"""""""""""""""
		[RF_INTF_EXT_STOP_CMD]
    RF Interface Extension:		1 Octet
    Stop Parameter Length::		1 Octet (x)
    Stop Parameter:				x Octet(s)
	"""""""""""""""
	r.choice("  * RF Interface Extension", NFC_table.tbl_rf_if_exten)
	r.show("  * Stop Param", r.count("  * Stop Param Len"))

# 41 0D
@handler
def RF_INTF_EXT_STOP_RSP(r):
	"""""""""""""""
		[RF_INTF_EXT_STOP_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 21 0E
@handler
def RF_EXT_AGG_ABORT_CMD(r):
	"""""""""""""""
		[RF_EXT_AGG_ABORT_CMD]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))

# 41 0E
@handler
def RF_EXT_AGG_ABORT_RSP(r):
	"""""""""""""""
		[RF_EXT_AGG_ABORT_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 21 0F
@handler
def RF_NDEF_ABORT_CMD(r):
	"""""""""""""""
		[RF_NDEF_ABORT_CMD]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))
	
# 41 0F
@handler
def RF_NDEF_ABORT_RSP(r):
	"""""""""""""""
		[RF_NDEF_ABORT_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 21 10
@handler
def RF_ISO_DEP_NAK_PRESENCE_CMD(r):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_CMD]
    (Empty)
	"""""""""""""""
	print('{0:^25}'.format("(Empty)"))

# 41 10
@handler
def RF_ISO_DEP_NAK_PRESENCE_RSP(r):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
	
# 61 10
@handler
def RF_ISO_DEP_NAK_PRESENCE_NTF(r):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_NTF]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
	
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
	state = r.choice("  * Forced NFCEE Routing State", {"00": "Disabled", "01": "Enabled"}, other="Error")
	if(state == "01"):
		NFCEE_ID(r, "  * Forced NFCEE")
		r.power_state("    * Power State", 33)
	
# 41 11
@handler
def RF_SET_FORCED_NFCEE_ROUTING_RSP(r):
	"""""""""""""""
		[RF_SET_FORCED_NFCEE_ROUTING_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# new ctrl msg
# 21 12
@handler
def RF_REMOVAL_DETECTION_CMD(r):
	"""""""""""""""
		[RF_REMOVAL_DETECTION_CMD]
    WAITING_TIME:				1 Octet
	"""""""""""""""
	r.show("  * WAITING_TIME") # p.207 有點看不懂文件

# 41 12
@handler
def RF_REMOVAL_DETECTION_RSP(r):
	"""""""""""""""
		[RF_REMOVAL_DETECTION_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 61 12
@handler
def RF_REMOVAL_DETECTION_NTF(r):
	"""""""""""""""
		[RF_REMOVAL_DETECTION_NTF]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 61 13
@handler
def RF_WLC_STATUS_NTF(r):
	"""""""""""""""
		[RF_WLC_STATUS_NTF]
    WLC Status Condition:				1 Octet
	Length of WPT duration:				1 Octet
	WPT duration:						0-1 Octet
	Length of Transmit Power level:		1 Octet
	Transmit Power level:				0-1 Octet
	Length of Battery level:			1 Octet
	Battery level:						0-1 Octet
	"""""""""""""""
	WLC_CONDITION(r, {
		'00': "Static WPT mode Start",
		'01': "Negotiated WPT mode Start",
		'02': "Communication phase start",
		'03': "NEGO wait error",
		'04': "NEGO wait – timer started",
		'05': "Charging phase start",
		'06': "Stop Pattern detected",
		'07': "FO detected",
		'08': "Unspecified error",
		'09': "Remote NFC Endpoint non-responsive",
	})
	l = int(r.hex(), 16)
	if(l != 0):
		wpt_dura = r.hex(l)
		print("  * WPT duration:", int(fields.bits(wpt_dura)[3:], 2), "("+wpt_dura+")")
	l = int(r.hex(), 16)
	if(l != 0):
		tx_pwr_lv = r.hex(l)
		print("  * Tx Power level::", str(int(tx_pwr_lv, 16))+"%", "("+tx_pwr_lv+")")
	l = int(r.hex(), 16)
	if(l != 0):
		battery_lv = r.hex(l)
		print("  * Battery level::", str(int(battery_lv, 16))+"%", "("+battery_lv+")")

# 21 14
@handler
def GET_WLCP_INFO_PARAM_CMD(r):
	"""""""""""""""
		[GET_WLCP_INFO_PARAM_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter ID [0..n]: 	1 Octet
	"""""""""""""""
	n = r.count("  * Number of Params")
	print("  * Param ID:")
	for i in range(n):
		r.choice("    * ID "+str(i), NFC_table.tbl_wlc_poll_tlv)

# 41 14
@handler
def GET_WLCP_INFO_PARAM_RSP(r):
	"""""""""""""""
		[GET_WLCP_INFO_PARAM_RSP]
	Status: 				1 Octet
	Number of Parameters: 	1 Octet (n)
	Parameter [1..n]: 		m+2 Octets
	﹂	ID:					﹂	1 Octet
	﹂	Len: 				﹂	1 Octet (m)
	﹂	Val:				﹂	m Octet(s)
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)
	TLV_PARAMS(r, NFC_table.tbl_wlc_poll_tlv)

# 21 15
@handler
def WPT_START_CMD(r):
	"""""""""""""""
		[WPT_START_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter [1..n]: 		m+2 Octets
	﹂	ID:					﹂	1 Octet
	﹂	Len: 				﹂	1 Octet (m)
	﹂	Val:				﹂	m Octet(s)
	"""""""""""""""
	TLV_PARAMS(r, NFC_table.tbl_wpt_start_cmd_tlv)

# 41 15
@handler
def WPT_START_RSP(r):
	"""""""""""""""
		[WPT_START_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.choice("  * Status", NFC_table.tbl_status_codes)

# 61 15
@handler
def WPT_START_NTF(r):
	"""""""""""""""
		[WPT_START_NTF]
    WPT End Condition:		1 Octet
	"""""""""""""""
	WLC_CONDITION(r, {'00': "Time completed", '01': "FOD", '02': "Stop Pattern", '03': "Unspecified error"})
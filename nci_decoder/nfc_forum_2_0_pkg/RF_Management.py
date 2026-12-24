import __pkg_import__ as pkg_import
import fields
import range_lookup
from range_lookup import lookup

handler = fields.handler(pkg_import.tbl_import)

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
	for _ in r.items(r.count("  * Number of Mapping Configs", show_hex=True), "Mapping Cfg"):
		r.enum("    * RF Protocol", "tbl_rf_proto")
		r.enum("    * Mode", "tbl_mode")
		r.enum("    * RF Interface", "tbl_rf_if")

# 41 00
@handler
def RF_DISCOVER_MAP_RSP(r):
	"""""""""""""""
		[RF_DISCOVER_MAP_RSP]
    Status: 1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")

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
	r.enum("  * More", "tbl_more")
	for _ in r.items(r.count("  * Number of Routing Entries", show_hex=True), "Routing Entry"):
		q_type = r.hex()
		print("    * Type: "+lookup(r.tables.tbl_L_mode_routing_entry_type, q_type[1]), "("+q_type+")")
		q_type_b = fields.bits(q_type) # ref to Table 52
		if (q_type_b[1] == "1"):
			print("     ~ Routing is blocked for the power modes where it is not supported.")
		if (q_type_b[2] == "1"):
			print("     ~ Match is allowed when the SELECT AID is shorter than the AID in this routing table entry.")
		if (q_type_b[3] == "1"):
			print("     ~ Match is allowed when the SELECT AID is longer than the AID in this routing table entry.")

		x = r.count("    * Len")
		print("    * Val: "+r.peek(x))   # printed (possibly partial) before the bounds-checked read, like JS
		with r.sub(x, "Routing Entry Value") as v:
			route, nfcee_ids = v.hex(1, "Route"), r.tables.tbl_nfcee_id
			route_range = range_lookup.find_range_key(nfcee_ids, int(route, 16))
			print("      * Route:", nfcee_ids.get(route, route), nfcee_ids.get(route_range, ""), "("+route+")")
			v.power_state("      * Power State", 43, align=">")

			if (q_type[1] == "0"):
				"""""""""""""""
					[Table 54: Value Field for Technology-based Routing]
				Technology:		1 Octet
				"""""""""""""""
				v.enum("      * Technology", "tbl_rf_tech")

			elif (q_type[1] == "1"):
				"""""""""""""""
					[Table 55: Value Field for Protocol-based Routing]
				Protocol:		1 Octet
				"""""""""""""""
				v.enum("      * Protocol", "tbl_rf_proto")

			elif (q_type[1] == "2"):
				"""""""""""""""
					[Table 56: Value Field for AID-based Routing]
				AID:		    0-16 Octets
				"""""""""""""""
				if(v.left() > 0):
					v.show("      * AID", v.left())

			elif (q_type[1] == "3"):
				"""""""""""""""
					[Table 57: Value Field for System Code-based Routing]
				SC Route List:  2n Octets
				"""""""""""""""
				for j in range((x-2)//2):
					print("      * SC Route "+str(j)+": "+v.hex(2, "SC Route"))

			elif (q_type[1] == "4"):
				"""""""""""""""
					[Table 58: Value Field for APDU Pattern-based Routing]
				Reference data:	n Octet(s)
				Mask:       	n Octet(s)
				"""""""""""""""
				v.show("      * Reference data", (x-2)//2)
				v.show("      * Mask", (x-2)//2)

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
	r.enum("  * Status", "tbl_status_codes")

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
	r.enum("  * Status", "tbl_status_codes")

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
	for _ in r.items(r.count("  * Number of Configs", show_hex=True), "Config"):
		r.enum("    * Mode", "tbl_rf_tech_mode")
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
	r.enum("  * Status", "tbl_status_codes")

def RF_TECH_SPEC_PARA(rf_tech_mode, p):
	"""""""""""""""
		部分共用
		[RF_DISCOVER_NTF]
		[RF_INTF_ACTIVATED_NTF]
	p: _SubRaw over exactly the declared RF Technology Specific Parameters.
	Branches on the RF Technology and Mode hex code (not the table string:
	NXP's tbl_rf_tech_mode says e.g. "ACTIVE_POLL ( Not supported )").
	"""""""""""""""
	rf_tech_mode = rf_tech_mode.upper()
	if(rf_tech_mode == "00"):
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

	elif(rf_tech_mode == "80"):
		"""""""""""""""
			[Table 69: Specific Parameters for NFC-A Listen Mode]
		(Empty)
		"""""""""""""""
		print("  * There is no RF Technology Specific Parameters")

	elif(rf_tech_mode == "01"):
		"""""""""""""""
			[Table 70: Specific Parameters for NFC-B Poll Mode]
		SENSB_RES Response Length: 			1 Octet
		SENSB_RES Response: 				11 or 12 Octets
		"""""""""""""""
		p.show("  * SENSB_RES Rsp", p.count("  * SENSB_RES Rsp Len"))

	elif(rf_tech_mode == "81"):
		"""""""""""""""
			[Table 71: Specific Parameters for NFC-B Listen Mode]
		SENSB_REQ Command:		1 Octet
		"""""""""""""""
		p.show("  * SENSB_REQ Command")

	elif(rf_tech_mode == "02"):
		"""""""""""""""
			[Table 72: Specific Parameters for NFC-F Poll Mode]
		Bit Rate: 					1 Octet
		SENSF_RES Response Length: 	1 Octet
		SENSF_RES Response:			16 or 18 Octets
		"""""""""""""""
		p.choice("  * Bit Rate", {"01": "212 kbps", "02": "424 kbps"})
		p.show("  * SENSF_RES Rsp", p.count("  * SENSF_RES Rsp Len"))

	elif(rf_tech_mode == "82"):
		"""""""""""""""
			[Table 73: Specific Parameters for NFC-F Listen Mode]
		Local NFCID2 Length: 	1 Octet
		Local NFCID2:			0 or 8 Octet(s)
		"""""""""""""""
		p.show("  * Local NFCID2", p.count("  * Local NFCID2 Len"))

	elif(rf_tech_mode == "06"):
		"""""""""""""""
			[Table 74: Specific Parameters for NFC-V Poll Mode]
		RES_FLAG: 	1 Octet
		DSFID: 		1 Octet
		UID:		8 Octets
		"""""""""""""""
		p.show("  * RES_FLAG")
		p.show("  * DSFID")
		p.show("  * UID", 8)

	elif(rf_tech_mode == "03"):
		"""""""""""""""
			[Table 75: Specific Parameters for NFC-ACM Poll Mode]
		ATR_RES Response Length: 	1 Octet (n)
		ATR_RES Response: 			n Octet(s)
		"""""""""""""""
		p.show("  * ATR_RES Rsp", p.count("  * ATR_RES Rsp Len"))

	elif(rf_tech_mode == "83"):
		"""""""""""""""
			[Table 76: Specific Parameters for NFC-ACM Listen Mode]
		ATR_REQ Command Length: 	1 Octet (n)
		ATR_REQ Command: 			n Octet(s)
		"""""""""""""""
		p.show("  * ATR_REQ Cmd", p.count("  * ATR_REQ Cmd Len"))

	else:
		p.show("  * Proprietary parameters", p.left())

def ACTIVATION_PARA(rf_if, rf_tech_mode, a):
	"""""""""""""""
		[RF_INTF_ACTIVATED_NTF] Activation Parameters (Tables 95-103)
	a: _SubRaw over exactly the declared Activation Parameters (n octets);
	nothing is read when n = 0. Branches on the RF Interface and the
	Activation RF Technology and Mode hex codes.
	"""""""""""""""
	if(a.left() == 0):
		return
	rf_if = rf_if.upper()
	rf_tech_mode = rf_tech_mode.upper()
	rest = "  * Remaining Activation Params"
	if(rf_if == "02" and rf_tech_mode in ("00", "01", "80", "81")): # ISO-DEP
		if(rf_tech_mode == "00"): # Table 95
			a.show("  * RATS Rsp", a.count("  * RATS Rsp Len", show_hex=True))
		elif(rf_tech_mode == "01"): # Table 96
			a.show("  * ATTRIB Rsp", a.count("  * ATTRIB Rsp Len", show_hex=True))
		elif(rf_tech_mode == "80"): # Table 98
			a.show("  * RATS Cmd Param")
		elif(rf_tech_mode == "81"): # Table 99
			a.show("  * ATTRIB Cmd", a.count("  * ATTRIB Cmd Len"))

	elif(rf_if == "03" and rf_tech_mode in ("00", "02", "80", "82")): # NFC-DEP
		if((rf_tech_mode == "00") | (rf_tech_mode == "02")): # Table 102
			a.show("  * ATR_RES Rsp", a.count("  * ATR_RES Rsp Len"))
		else: # Table 103
			a.show("  * ATR_REQ Cmd", a.count("  * ATR_REQ Cmd Len"))
		a.enum("  * Data Exchange LR", "tbl_len_rdu_val")

	else:
		rest = "  * Activation Params"

	if(a.left() > 0):
		a.show(rest, a.left())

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
	print("  * RF Discovery ID:", r.tables.tbl_rf_dis_id.get(rf_dis_id, rf_dis_id))
	r.enum("  * RF Protocol", "tbl_rf_proto")
	rf_tech_mode = r.enum("  * Mode", "tbl_rf_tech_mode")
	with r.sub(r.count("  * Len of RF Tech Specific Params"), "RF Technology Specific Parameters") as p:
		RF_TECH_SPEC_PARA(rf_tech_mode, p)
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
	print("  * RF Discovery ID:", r.tables.tbl_rf_dis_id.get(rf_dis_id, rf_dis_id))
	r.enum("  * RF Protocol", "tbl_rf_proto")
	r.enum("  * RF Interface", "tbl_rf_if")

# 41 04
@handler
def RF_DISCOVER_SELECT_RSP(r):
	"""""""""""""""
		[RF_DISCOVER_SELECT_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
		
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
	print("  * RF Discovery ID:", r.tables.tbl_rf_dis_id.get(rf_dis_id, rf_dis_id))
	rf_if = r.enum("  * RF Interface", "tbl_rf_if")
	r.enum("  * RF Protocol", "tbl_rf_proto")
	activ_rf_tech_mode = r.enum("  * Activation Mode", "tbl_rf_tech_mode")
	r.count("  * Max Data Size", show_hex=True)
	num_credits = r.hex()
	print("  * Number of Credits:", "Not used (FF)" if num_credits == "FF" else int(num_credits, 16))

	l = r.count("  * Len of RF Tech Specific Params")
	if(l != 0):
		with r.sub(l, "RF Technology Specific Parameters") as p:
			RF_TECH_SPEC_PARA(activ_rf_tech_mode, p)

	r.enum("  * Data Mode", "tbl_rf_tech_mode")
	r.enum("  * Tx", "tbl_bit_rates")
	r.enum("  * Rx", "tbl_bit_rates")
	with r.sub(r.count("  * Len of Activation Params"), "Activation Parameters") as a:
		ACTIVATION_PARA(rf_if, activ_rf_tech_mode, a)

# 21 06
@handler
def RF_DEACTIVATE_CMD(r):
	"""""""""""""""
		[RF_DEACTIVATE_CMD]
    Deactivation Type:		1 Octet
	"""""""""""""""
	r.enum("  * Deactivation Type", "tbl_deactivate_type")
	
# 41 06
@handler
def RF_DEACTIVATE_RSP(r):
	"""""""""""""""
		[RF_DEACTIVATE_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")

# 61 06
@handler
def RF_DEACTIVATE_NTF(r):
	"""""""""""""""
		[RF_DEACTIVATE_NTF]
    Deactivation Type:		1 Octet
    Deactivation Reason:	1 Octet
	"""""""""""""""
	r.enum("  * Deactivation Type", "tbl_deactivate_type")
	r.enum("  * Deactivation Reason", "tbl_deactivate_reason")
	
# 61 07
@handler
def RF_FIELD_INFO_NTF(r):
	"""""""""""""""
		[RF_FIELD_INFO_NTF]
    RF Field Status:		1 Octet
	"""""""""""""""
	r.choice("  * RF Field Status", r.tables.tbl_rf_field_status)
	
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
	r.enum("  * Status", "tbl_status_codes")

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
	r.enum("  * Status", "tbl_status_codes")
	for _ in r.items(r.count("  * Number of Rsp", show_hex=True), "Rsp"):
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
	r.nfcee_id("  * NFCEE ID")
	nfcee_ntf_trig = r.enum("  * Trigger", "tbl_nfcee_ntf_trig")
	n = r.count("  * Supporting Data Len")
	data_val = r.hex(n)
	print("  * Supporting Data: ")
	if(nfcee_ntf_trig == "00"):
		print("    * AID: "+data_val)
	elif(nfcee_ntf_trig == "01"):
		print("    * RF Protocol: "+lookup(r.tables.tbl_rf_proto, data_val), "("+data_val+")")
	elif((nfcee_ntf_trig == "02") | (nfcee_ntf_trig == "05")):
		print("    * RF Technology: "+lookup(r.tables.tbl_rf_tech, data_val), "("+data_val+")")
	elif(nfcee_ntf_trig == "03"):
		print("    * SC Route: "+data_val)
	elif(nfcee_ntf_trig == "04"):
		# Table 58: Reference data (n/2 octets) + Mask (n/2 octets)
		half = (n//2)*2
		print("    * Reference data: "+data_val[:half])
		print("    * Mask: "+data_val[half:])
	elif(n > 0):
		# RFU / application specific trigger: raw Supporting Data
		print("    * Data: "+data_val)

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
	for _ in r.items(r.count("  * Number Of Info Entries"), "Info Entry"):
		type_val = r.hex() # Table 85
		print("    * Type: "+lookup(r.tables.tbl_nfcee_disc_req_type, type_val))
		x = r.count("    * Len")
		print("    * Val: "+r.peek(x))   # printed (possibly partial) before the bounds-checked read, like JS
		with r.sub(x, "Information Entry Value") as v:
			if((type_val == "00") | (type_val == "01")):
				v.nfcee_id("      * NFCEE", what="NFCEE ID")
				v.enum("      * Mode", "tbl_rf_tech_mode", what="RF Technology and Mode")
				v.enum("      * RF Protocol", "tbl_rf_proto")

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
		print("\n   ~ [RF Communication "+str(i)+"] ~  ")
		id_val = r.enum("  * Type ID", "tbl_rf_commu_para_id")
		x = r.count("  * Len")
		print("  * Val: "+r.peek(x))   # printed (possibly partial) before the bounds-checked read, like JS
		para_val = r.hex(x)[0:2]
		if(para_val == ""):
			pass # empty value: nothing to decode
		elif(id_val == "00"):	# Table 91
			print("    * Mode: "+lookup(r.tables.tbl_rf_tech_mode, para_val), "("+para_val+")")
		elif(id_val == "01"):
			print("    * Tx: "+lookup(r.tables.tbl_bit_rates, para_val), "("+para_val+")")
		elif(id_val == "02"):
			print("    * Rx: "+lookup(r.tables.tbl_bit_rates, para_val), "("+para_val+")")
		elif(id_val == "03"): # Table 92
			print("    * NFC-B Data Exchange Config: "+para_val)
			b = fields.bits(para_val)
			for name, value in (("Minimum TR0", b[0:2]), ("Minimum TR1", b[2:4]), ("Suppression of EoS", b[4]),
								("Suppression of SoS", b[5]), ("Minimum TR2", b[6:8])):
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
	r.enum("  * Status", "tbl_status_codes")
	n = r.count("  * Number of Params")
	print("  * RF Communication Param ID: ")
	for i in range(n):
		r.enum("  * Type ID "+str(i), "tbl_rf_commu_para_id")

# 21 0C
@handler
def RF_INTF_EXT_START_CMD(r):
	"""""""""""""""
		[RF_INTF_EXT_START_CMD]
	RF Interface Extension:		1 Octet
	Start Parameter Length:		1 Octet (x)
	Start Parameter: 			x Octet(s)
	"""""""""""""""
	r.enum("  * RF Interface Extension", "tbl_rf_if_exten")
	r.show("  * Start Param", r.count("  * Start Param Len"))

# 41 0C
@handler
def RF_INTF_EXT_START_RSP(r):
	"""""""""""""""
		[RF_INTF_EXT_START_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")

# 21 0D
@handler
def RF_INTF_EXT_STOP_CMD(r):
	"""""""""""""""
		[RF_INTF_EXT_STOP_CMD]
    RF Interface Extension:		1 Octet
    Stop Parameter Length::		1 Octet (x)
    Stop Parameter:				x Octet(s)
	"""""""""""""""
	r.enum("  * RF Interface Extension", "tbl_rf_if_exten")
	r.show("  * Stop Param", r.count("  * Stop Param Len"))

# 41 0D
@handler
def RF_INTF_EXT_STOP_RSP(r):
	"""""""""""""""
		[RF_INTF_EXT_STOP_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")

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
	r.enum("  * Status", "tbl_status_codes")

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
	r.enum("  * Status", "tbl_status_codes")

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
	r.enum("  * Status", "tbl_status_codes")
	
# 61 10
@handler
def RF_ISO_DEP_NAK_PRESENCE_NTF(r):
	"""""""""""""""
		[RF_ISO_DEP_NAK_PRESENCE_NTF]
    Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
	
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
		r.nfcee_id("  * Forced NFCEE")
		r.power_state("    * Power State", 33)
	
# 41 11
@handler
def RF_SET_FORCED_NFCEE_ROUTING_RSP(r):
	"""""""""""""""
		[RF_SET_FORCED_NFCEE_ROUTING_RSP]
    Status:		1 Octet
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
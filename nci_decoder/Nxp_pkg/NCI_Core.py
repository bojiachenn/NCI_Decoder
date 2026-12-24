import Nxp_pkg.__table__ as NFC_table
from Nxp_pkg import Proprietary
from nfc_forum_2_0_pkg import NCI_Core as Origin
import fields
from fields import ValueReader, bits, flags, le, signed16
from range_lookup import lookup
from strict_hex import ValTooShort, peek, strict_val, val_too_short_line

handler = fields.handler(lambda vendor, model: NFC_table)

#       Nxp SN2X0       #

STATUS = NFC_table.tbl_general_status   # by octet: '00' Disabled, '01' Enabled
STATUS_N = NFC_table.tbl_general_status_n   # the other way round

RSTN_CFG = '0'
ULPDET_CFG = '00'

# 20 00
def CORE_RESET_CMD(raw):
	"""""""""""""""
		[CORE_RESET_CMD]
	Reset Type: 1 Octet
	"""""""""""""""
	return Origin.CORE_RESET_CMD(raw, "nxp")

# 40 00
def CORE_RESET_RSP(raw):
	"""""""""""""""
		[CORE_RESET_RSP]
    Status: 1 Octet
	"""""""""""""""
	return Origin.CORE_RESET_RSP(raw, "nxp")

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
    Manufacturer Specific Information: 			5 Octets
	﹂	Model ID: 								﹂	1 Octet
	﹂	Hw Ver nb: 								﹂	1 Octet
	﹂	ROM Code Ver nb: 						﹂	1 Octet
	﹂	FLASH Ver: 								﹂	2 Octet
	"""""""""""""""
	rst_trig = r.enum("  * Reset Trigger", "tbl_rst_trig")
	r.enum("  * Config Status", "tbl_cfg_status")
	if(rst_trig == 'A0'):
		r.show("  * dw Assertion Program Counter", 4)
	else:
		r.enum("  * NCI Version", "tbl_nci_ver")
		mfg_id = r.hex()
		print("  * Manufacturer ID:", "Info is not available." if mfg_id == "00" else mfg_id)

		# NCI 2.0 makes this Length mandatory; NXP NFCCs may omit it, so it is tolerated here
		# (same as JS `r.done ? 0 : ...`). The forum package keeps it mandatory.
		n = int(r.hex(), 16) if r.left() else 0
		if(n >= 5):
			r.show("  * Model ID")
			r.show("  * Hw Ver nb")
			r.show("  * ROM Code Ver nb")
			r.show("  * FLASH Ver", 2)
			if(n > 5):
				r.show("  * Manufacturer Specific Info (extra)", n-5)
		elif(n > 0):
			r.show("  * Manufacturer Specific Info", n)

# 20 01
def CORE_INIT_CMD(raw):
	"""""""""""""""
		[CORE_INIT_CMD]
	Feature Enable: 2 Octets
	"""""""""""""""
	return Origin.CORE_INIT_CMD(raw, "nxp")

# 40 01
def CORE_INIT_RSP(raw):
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
	return Origin.CORE_INIT_RSP(raw, "nxp")

# 20 02
@handler
def CORE_SET_CONFIG_CMD(r):
	"""""""""""""""
		[CORE_SET_CONFIG_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter [1..n]: 		m+2 Octets
	﹂	ID:					﹂	1 Octet		(﹂	Register:	        ﹂	2 Octets) # Nxp Prop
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
	# NXP extended IDs (A0xx / A1xx) are 2 octets; the forum handler read every ID as 1 octet.
	r.enum("  * Status", "tbl_status_codes")
	n = r.count("  * Number of Params")
	if(n != 0):
		print("  * Set Param ID:")
	for i in range(n):
		para_id = CONFIG_ID(r)
		print("    * ID "+str(i)+":", lookup(NFC_table.tbl_cfg_para, para_id), "("+para_id+")")

# 20 03
@handler
def CORE_GET_CONFIG_CMD(r):
	"""""""""""""""
		[CORE_GET_CONFIG_CMD]
	Number of Parameters: 	1 Octet (n)
	Parameter ID [0..n]: 	1 Octet		(﹂	Register:	        ﹂	2 Octets) # Nxp Prop
	"""""""""""""""
	n = r.count("  * Number of Params")
	print("  * Get Param ID:")
	for i in range(n):
		para_id = CONFIG_ID(r)
		label = "    * Register:" if len(para_id) == 4 else "    * ID "+str(i)+":"
		print(label, lookup(NFC_table.tbl_cfg_para, para_id), "("+para_id+")")

# 40 03
@handler
def CORE_GET_CONFIG_RSP(r):
	"""""""""""""""
		[CORE_GET_CONFIG_RSP]
	Status: 				1 Octet
	Number of Parameters: 	1 Octet (n)
	Parameter [1..n]: 		m+2 Octets
	﹂	ID:					﹂	1 Octet		(﹂	Register:	        ﹂	2 Octets) # Nxp Prop
	﹂	Len: 				﹂	1 Octet (m)
	﹂	Val:				﹂	m Octet(s)
	"""""""""""""""
	r.enum("  * Status", "tbl_status_codes")
	CONFIG_PARAMS(r)

# 20 04
def CORE_CONN_CREATE_CMD(raw):
	"""""""""""""""
		[CORE_CONN_CREATE_CMD]
	Destination Type: 							1 Octet
	Number of Destination-specific Parameters: 	1 Octet (n)
	Destination-specific Parameter [0..n]: 		m+2 Octets
	﹂	Type:									﹂	1 Octet
	﹂	Len: 									﹂	1 Octet (m)
	﹂	Val:									﹂	m Octet(s)
	"""""""""""""""
	return Origin.CORE_CONN_CREATE_CMD(raw, "nxp")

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
	status = r.enum("  * Status", "tbl_status_codes")
	if(status == '00'):
		r.count("  * Max Data Packet Payload Size")
		num_credits = r.hex()
		print("  * Initial Number of Credits:", NFC_table.tbl_init_credits.get(num_credits, int(num_credits, 16)))
		print("  * Conn ID:", Origin.CONN_ID_TEXT(r.hex(), NFC_table))

# 20 05
def CORE_CONN_CLOSE_CMD(raw):
	"""""""""""""""
		[CORE_CONN_CLOSE_CMD]
	Conn ID:	1 Octet
	"""""""""""""""
	return Origin.CORE_CONN_CLOSE_CMD(raw, "nxp")

# 40 05
def CORE_CONN_CLOSE_RSP(raw):
	"""""""""""""""
		[CORE_CONN_CLOSE_RSP]
	Status:		1 Octet
	"""""""""""""""
	return Origin.CORE_CONN_CLOSE_RSP(raw, "nxp")

# 60 06
def CORE_CONN_CREDITS_NTF(raw):
	"""""""""""""""
		[CORE_CONN_CREDITS_NTF]
	Number of Entries:	1 Octet (n)
	Entry [1..n]: 		2 Octets
	﹂	Conn ID:		﹂	1 Octet
	﹂	Credits: 		﹂	1 Octet
	"""""""""""""""
	return Origin.CORE_CONN_CREDITS_NTF(raw, "nxp")

# 60 07
def CORE_GENERIC_ERROR_NTF(raw):
	"""""""""""""""
		[CORE_GENERIC_ERROR_NTF]
	Status:		1 Octet
	"""""""""""""""
	return Origin.CORE_GENERIC_ERROR_NTF(raw, "nxp")

# 60 08
def CORE_INTERFACE_ERROR_NTF(raw):
	"""""""""""""""
		[CORE_INTERFACE_ERROR_NTF]
	Status:		1 Octet
	Conn ID:	1 Octet
	"""""""""""""""
	return Origin.CORE_INTERFACE_ERROR_NTF(raw, "nxp")

# 20 09
def CORE_SET_POWER_SUB_STATE_CMD(raw):
	"""""""""""""""
		[CORE_SET_POWER_SUB_STATE_CMD]
	Power State:	1 Octet
	"""""""""""""""
	return Origin.CORE_SET_POWER_SUB_STATE_CMD(raw, "nxp")

# 40 09
def CORE_SET_POWER_SUB_STATE_RSP(raw):
	"""""""""""""""
		[CORE_SET_POWER_SUB_STATE_RSP]
    Status: 1 Octet
	"""""""""""""""
	return Origin.CORE_SET_POWER_SUB_STATE_RSP(raw, "nxp")

def CONFIG_ID(r):
	"""Parameter ID: 1 octet, or 2 octets for an NXP register (A0xx / A1xx)."""
	return r.hex(2 if r.peek() in ('A0', 'A1') else 1)

def CONFIG_PARAMS(r):
	"""Shared by CORE_SET_CONFIG_CMD and CORE_GET_CONFIG_RSP: Number of Parameters, then ID, Len and Val of each."""
	for _ in r.items(r.count("  * Number of Params"), "Param"):
		para_id = CONFIG_ID(r)
		is_register = len(para_id) == 4
		print("    * Register:" if is_register else "    * ID:", lookup(NFC_table.tbl_cfg_para, para_id), "("+para_id+")")
		m = r.count("    * Len")
		if (m == 0):
			continue
		if(is_register):
			VALUE_OF_REGISTER(para_id, r.hex(m), m)
		else:
			VALUE_OF_CFG_PARA(para_id, r.hex(m))

def VALUE_OF_CFG_PARA(id, val):
	Origin.VALUE_OF_CFG_PARA(id, val, NFC_table, VALUE_OF_CFG_PARA_BODY)

def VALUE_OF_CFG_PARA_BODY(id, val, NFC_table):
	# Only what NXP prints differently; the forum handler prints everything else
	if(id == '18' or id == '21' or id == '3E' or id == '5B' or id == '68'): # PF_BIT_RATE, PI_BIT_RATE, LB_BIT_RATE, LI_A_BIT_RATE, PACM_BIT_RATE
		print("    * Val:", NFC_table.tbl_bit_rates.get(val, "For proprietary use"), "("+val+")")
	elif(id == '3C'): # LB_FWI_ADC_FO
		val_b = bits(val)
		print("    * Val:", val_b, "("+val+")")
		print("     ~ Frame Waiting time Integer:", int(val_b[0:4], 2), "("+val_b[0:4]+")")
		print("     ~ b3 of ADC Coding field of SENSB_RES (Byte 12) as defined in [DIGITAL]", "("+val_b[5]+")")
		print("     ~ If set to 1b DID MAY be used. Otherwise it SHALL NOT be used.", "("+val_b[7]+")")
	elif(id == '60'): # LN_WT
		print("    * Val:", int(val, 16), "ms ("+val+")")
		print("     ~ Waiting Time defined in [DIGITAL].")
	elif(id == '82'): # NFCDEP_OP
		val_b = bits(val)
		print("    * Val:", val_b, "("+val+")")
		print("     ~ Waiting Time:", "<= 10" if val_b[3] == '1' else "<= WT_(NFCDEP,MAX)")
		for i, rule in ((4, "PDUs chaining (MI bit set) with max Transport Data Bytes"),
						(5, "PDU with no Transport Data Bytes SHALL NOT be sent"),
						(6, "Initiator SHALL use ATTENTION CMD only as error recovery procedure"),
						(7, "NFC-DEP Target SHALL NOT send RTOX requests")):
			print("     ~ "+rule+":", "Apply" if val_b[i] == '1' else "Not apply")
	else:
		Origin.VALUE_OF_CFG_PARA_BODY(id, val, NFC_table)

def _le_int(val):
	"""Little-endian hex string (any length) -> int."""
	return int("".join(val[i:i+2] for i in range(len(val) - 2, -1, -2)), 16)

# registers whose branch prints something else (or something first) instead of the plain value
REGISTERS_WITH_OWN_VAL_LINE = ('A015', 'A00A', 'A010', 'A044', 'A10F', 'A017')

def RSSI_THRESHOLDS(entries):
	"""24 entries of 4 octets; the first 2 are the threshold, least significant first."""
	for i in range(24):
		rssi = entries[i*8:i*8+4]
		print("        * No.{0:>2}: {1:>5} ({2})".format(i, le(rssi, 0, 2), rssi))

def VALUE_OF_REGISTER(tag, val, val_len):
	try:
		VALUE_OF_REGISTER_BODY(tag, strict_val(val), val_len)
	except ValTooShort as e:
		print(val_too_short_line(e, val))

def VALUE_OF_REGISTER_BODY(tag, val, val_len):
	global ULPDET_CFG
	global RSTN_CFG
	v = ValueReader(val, NFC_table)
	if(tag not in REGISTERS_WITH_OWN_VAL_LINE):
		print("    * Val:", val)

	# Table 97. Core configuration parameters
	if(tag == 'A015'): # DEFAULT_POWER
		if(val == '01'):
			print("    * Val:", "Standby State")
		elif(val == '02'):
			print("    * Val:", "Autonomous Mode")
		elif(val == '03'):
			print("    * Val:", "Autonomous Mode"+(" + ULPDET" if ULPDET_CFG == '01' else ""))
		elif(val == '05'):
			print("    * Val:", "Autonomous Mode"+(" + ULPDET With Notification" if ULPDET_CFG == '01' else ""))
		else:
			print("    * Val:", "RFU", "("+val+")")

	elif(tag == 'A00A'): # WAIT_FOR_STABLE_SYSCLOCK
		wait_for_stable = 18.8 * int(val, 16)
		print("    * Val:", val)
		print("      * Guard Time:", wait_for_stable, "μs")

	elif(tag == 'A010'): # CLKGEN
		XtalConfig_b = bits(val[2:4]) # 文件 p.87
		print("    * Val:", val)
		print("      * Calibration Restart on Wake-up:", STATUS.get('0'+XtalConfig_b[7]))
		if(XtalConfig_b[7] == '1'):
			tbl_cap_val = {0: 'no internal cap (2 pF parasitic cap) (default)', 1: '4 pF', 2: '5 pF', 3: '6 pF', 4: '7 pF', 5: '8 pF', 6: '9 pF', 7: '10 pF'}
			print("      * Internal Cap Val:", tbl_cap_val.get(int(XtalConfig_b[4:7], 2)))

	elif(tag == 'A011'): # RF_CLOCK_CFG
		freq = v.enum("      * Input clock freq", "tbl_in_clk_freq")
		cfg_b = bits(v.hex())
		if(cfg_b[0] == '1' and freq == '09'):
			print("      * Reader mode: disable , * Card mode: Clock-less mode")
		elif(cfg_b[0] == '1'):
			print("      * Reader mode: NFC_CLK_XTAL1 / NFC_XTAL2 , * Card mode: Clock-less mode")
		else:
			print("      * Reader mode: NFC_CLK_XTAL1 / NFC_XTAL2 , * Card mode: NFC_CLK_XTAL1 / NFC_XTAL2")
		if(cfg_b[2] == '1'):
			print("       ~ Phone off:", "Force XTAL")
		print("      * Initial delay before check of PLL lock:", v.le(1), "μs")
		print("      * Delay between check of successive check of lock bit:", v.le(1), "μs")
		v.count("      * Number of successive checks")

	elif(tag == 'A00E'): # PMU_CFG 文件 p.88 
		v.show("      * IRQ Enable", 4)
		v.show("      * Power Cfg", 3)
		v.show("      * DCDC Cfg", 5)
		v.show("      * TxLdo Cfg", 4)
		v.show("      * TxLdo Cfg2", 4)
		v.show("      * TxLdo Vddpa Cfg", 4)
		v.show("      * TxLdo delay", 4)
		v.show("      * Startup Wait", 4)

	elif(tag == 'A007'): # RSTN_CFG
		RSTN_CFG = bits(val)[7:8]
		print("    * RSTN_internal:", "Disabled" if RSTN_CFG == '1' else "Enabled")

	elif(tag == 'A08E'): # PHONE_OFF_ALLOWED
		# print("     ~ If A007 = 0x01 ~")
		# print("     ~ If A007 = 0x00 ~")
		print("      * Card Emulation in phone off:", "Enabled" if val == '01' and RSTN_CFG == '1' else "Disabled")

	elif(tag == 'A009'): # TO_BEFORE_STDBY_CFG
		print("      * Time:", _le_int(val)/1000, "s")
		print("       ~ Time-out used to wait after last DH/NFCEE communication before going into standby.")

	elif(tag == 'A01D'): # Lx_DEBUG_CFG
		oct0, oct1 = bits(val[0:2]), bits(val[2:4])
		flags(oct0, {2: "Modulation Detected Notification", 3: "L1 Events", 4: "L2 Reader Events",
					 5: "Felica SystemCode", 6: "Felica RF (all Felica CM events)", 7: "L2 Events CE"}, STATUS, 45)
		flags(oct1, {2: "L2 Events during RF activation ISO14443-3"}, STATUS, 45)
		print("       ~ [L1 Events]: {ISO14443-4, ISO18092}")
		print("       ~ [L2 Events]: Reader {ROW specific}, CE {ISO14443-3, RF Field ON/OFF}")

	elif(tag == 'A0FB'): # HW_RESET_NTF
		print("     ~ If set to 0x04 (and DH did not send SET_NFC_SERVICE_STATUS with 0x00),")
		print("     ~ It enables the sent of CORE_RESET_NTF on each HW reset (Power On Reset) received.")

	# Table 98. Poll Mode configuration
	elif(tag == 'A064'): # EMVCo_PCD_SETTINGS Val 顛倒 (little endian)
		print("      * Polling delay between 2 phases:", le(val, 0, 2) / 1000, "ms")
		print("      * Max nb of WupA/WupB when LPCD is triggered:", int(val[4:6], 16))

	elif(tag == 'A044'): # POLL_PROFILE_SEL_CFG
		val_b = bits(val)
		print("    * Val:", val_b, "("+val+")")
		print("      * Bit 0:", {'0': 'NFC FORUM profile', '1': 'EMVCo PCD profile'}.get(val_b[7:8]))
		print("      * Bit 1:", {'0': 'Removal on Idle deactivation', '1': 'Power OFF on Idle deactivation'}.get(val_b[6:7]))
		print("      * Bit 2:", {'0': 'Removal on discover deactivation', '1': ' Power OFF on discover deactivation'}.get(val_b[5:6]))
		print("      * Bit 3:", "RFU")
		print("      * Bit 4:", {'0': 'Polling Type B first', '1': 'Polling Type A first'}.get(val_b[3:4]))
		print("      * Bit 5:", {'0': 'EMVCo PCD polling (digital)', '1': 'EMVCo PCD polling (analog)'}.get(val_b[2:3]))

	elif(tag == 'A05D'): # FSDI_CFG
		print("      * Frame Size display in RATS / ATTRIB:", int(val, 16))

	elif(tag == 'A106'): # LPCD_FPC Val 顛倒 (little endian)
		print("      * Threshold val:", le(val, 0, 2))

	elif(tag == 'A148'): # RF_PATTERN_CHK
		flags(bits(val[0:2]), {7: "Short RF guard time check feature"}, STATUS)

	elif(tag == 'A14B'): # PLL_FREQ_CHECK
		print("      * RF output freq check:", STATUS.get(val, 'RFU'))

	# Table 99. Listen Mode Configuration
	elif(tag == 'A080'): # TO_RF_OFF_CFG Val 顛倒 (little endian)
		print("      * Time:", le(val, 0, 2), "ms")
		print("       ~ Time-out before restarts a Polling sequence, after it has detected a Field-OFF in Listen Mode.")

	elif(tag == 'A062'): # SLOW_HOST_CFG
		if(val == '00'):
			print("     ~ SN2x0 keeps sending the RF_FIELD_INFO_NTFs in screen Off power mode.")
		elif(val == '01'):
			print("     ~ SN2x0 stops sending the RF_FIELD_INFO_NTFs in screen Off power mode.")
			print("     ~ Unless there is a successful activation by an external reader.")
		else:
			print("     ~ RFU")

	elif(tag == 'A085'): # RF_MISC_SETTINGS Val 顛倒 4003 09 00 01 A085 04 7888AA2C -> 2CAA8878 (little endian) lsb ---> msb
		b_val = "".join(bits(val[p:p+2]) for p in (6, 4, 2, 0))
		print("      * b_val:", b_val)
		flags(b_val, {28: "Uncomplia nt 13.5MHz readers", 27: "SFGT Early Exchange", 25: "PCD Block nb Check",
					  22: "Mute To RATS with non ISO-DEP SAK", 19: "Multiple Tag during collision", 18: "NAK To RATS"}, STATUS, 42)
		flags(b_val, {14: "Illegal Uid 0 (Yangchengtong)", 13: "Non Compliant Mifare Reader",
					  1: "Non Compliant Mifare Reader (Changchun)"}, {'00': 'Not support', '01': 'Support'}, 42)

	elif(tag == 'A10E'): # GUARD_TIMEOUT_Tx2Rx
		for p, label in ((0, "14443-A activ (Tx to Rx)"), (4, "Mifare trans (Rx to Tx)"), (8, "Mifare trans (Tx to Rx)")):
			print("      * FDT "+label+":", "{0:.2f}".format(le(val, p, 2) * (8/13.56)), "µs")

	elif(tag == 'A095'): # NDEF_NFCEE
		flags(bits(val[0:2]), {7: "NDEF NFCEE", 5: "FID E108 write from RF IF", 4: "FID E107 write from RF IF",
							   3: "FID E106 write from RF IF", 2: "FID E105 write from RF IF",
							   1: "FID E104 write from RF IF", 0: "Additional proprietary TLV"}, STATUS, 30)

	elif(tag == 'A110'): # NDEF_NFCEE_CFG2
		flags(bits(val[0:2]), {5: "FID E108 write from Host IF", 4: "FID E107 write from Host IF",
							   3: "FID E106 write from Host IF", 2: "FID E105 write from Host IF",
							   1: "FID E104 write from Host IF"}, STATUS, 31)

	elif(tag == 'A10B'): # AUTONOMOUS_START_TIMEOUT
		if(val == '00' and Proprietary.PWR_MODE_00 != '02' and Proprietary.PWR_MODE_00 != '04'):
			print("      * Autonomous Mode: Disabled")
		else:
			print("      * Autonomous Mode:", "starts afetr guard time", int(val, 16), "seconds.")

	elif(tag == 'A10F'): # ULPDET_CFG
		ULPDET_CFG = val[0:2]
		print("    * Val:", val)
		print("      * ULPDET mode:", STATUS.get(ULPDET_CFG))
		if(ULPDET_CFG == '01'):
			oct1 = bits(val[2:4])
			print("       ~ NFC_GPIO2_AO", {'0': 'is not used during ULPDET mode',
											'1': 'is high when wake up from ULPDET mode, Low when enter in Standby mode.'}.get(oct1[7:8]))
			if(oct1[6:7] == '1'):
				print("       ~ NFC_GPIO2_AO is high when external RF field is ON and low when OFF, in all modes (ULPDET,LPDET).")
			if(oct1[5:6] == '1'):
				print("       ~ NFC_GPIO3_AO is high when card is activated in any RF technology. Set low when NFCC enters standby.")

	elif(tag == 'A096' or tag == 'A111'): # NOTIFY_ALL_AID NOTIFY_ALL_FID
		flags(bits(val), {3: "Action Notification", 4: "Notification in Screen OFF"}, STATUS, 30)

	elif(tag == 'A086' or tag == 'A087'): # RF_BITRATE_LIMIT_A_CFG RF_BITRATE_LIMIT_B_CFG
		status = [STATUS.get('0'+b) for b in bits(val)]
		print("      * Bit Rate Cfg1:", *status[5:8])
		print("      * Bit Rate Cfg2:", *status[1:4])
		print("      * UICC usage:", status[0])

	elif(tag == 'A11B'): # MERGE_SAK
		tbl_merge_sak = {'01': 'Merge between different NFCEE requests.',
				   		 '02': 'Force clear',
				   		 '03': 'Force merge',
						}
		print("      * Handle SAK merge:", tbl_merge_sak.get(val, 'RFU'))

	elif(tag == 'A155'): # RSSI_CONTINUOUS_NTF
		print("      * Byte:", STATUS.get(val[0:2], 'RFU'))
		print("      * Interval between NTFs:", int(val[2:4], 16) * 10, "ms")

	# Table 100. SWP configuration parameters for UICC1 interface
	elif(tag == 'A0C0' or tag == 'A0D1'): # SWP_BITRATE_UICC1 SWP_BITRATE_UICC2
		tbl_swp_baud = {'01': '200',		'02': '416.7',		'03': '833.3',
				  		'04': '910',		'05': '1000',		'06': '1250',
						'07': '1667',
				  	   }
		print("      * Req SWP baud rate:", tbl_swp_baud.get(val, 'RFU'), "kb/s")

	elif(tag == 'A0CB' or tag == 'A0D3'): # SWP_TS1_HIGHV_UICC1 SWP_TS1_HIGHV_UICC2 Val 顛倒 (little endian)
		print("      * Time-out between SIMVCC HIGH and NFC_SIM_SWIO1 HIGH:", v.le(4) / 45 / 1000, "ms")

	elif(tag == 'A0EC' or tag == 'A0D4'): # SWP_UICC1_IF_EN_CFG SWP_UICC2_IF_EN_CFG
		print("      * UICC"+{'A0EC': '1', 'A0D4': '2'}[tag]+" IF:", STATUS.get(val, 'RFU'))

	elif(tag == 'A0F1' or tag == 'A0F8'): # SWP_UICC1_SPECIAL_PWR_MODE_CFG SWP_UICC2_SPECIAL_PWR_MODE_CFG
		print("      * UICC"+{'A0F1': '1', 'A0F8': '2'}[tag]+" Power Mode:", {'00': 'Low', '01': 'Full'}.get(val, 'RFU'))

	elif(tag == 'A0C5'): # SWP_UICC1_ACT_RSET_WAIT
		print("      * Delay before RSET frame:", int(val, 16) * 128, "μs")

	elif(tag == 'A11C'): # SWP_EXT_RESUME
		val_b = bits(val)
		tbl_ext_resume = {'0': 'Extended resume not used.', '1': 'Extended resume may be used, if also supported by UICC.'}
		print("      * UICC1:", tbl_ext_resume.get(val_b[7:8]))
		print("      * UICC2:", tbl_ext_resume.get(val_b[6:7]))

	# Table 101. Mailbox configuration parameters
	elif(tag == 'A0B8'): # SE_APDU_LOGGING_EN_CFG
		flags(bits(val), {7: "APDU Logging"}, STATUS, 33)
		flags(bits(val), {5: "APDU Logging during Mifare CLT"}, STATUS_N, 33)

	elif(tag == 'A0ED'): # NFCEE_eSE_IF_EN_CFG
		tbl_ese_if = {'01': 'NFCEE_eSE', '02': 'NFCEE_eUICC', '03': 'NFCEE_eSE and NFCEE_eUICC'}
		if(val == '00'):
			print("      * NFCEE_eSE IF:", "Disabled")
		else:
			print("      * "+tbl_ese_if.get(val, 'RFU')+" IF:", "Enabled")

	elif(tag == 'A0F9'): # SE_COLD_RESET_NTF
		print("      * eSE cold reset NTF through NFC_GPIO0 pin:", STATUS.get(val))

	elif(tag == 'A08A'): # SE_POWER_ON_TO_WAKE_UP_GUARD_TIME
		print("      * Delay before waking-up the eSE:", v.le(2), "µs")

	elif(tag == 'A08C'): # SE_POWER_OFF_TO_SW_RESET_DELAY_TIME
		print("      * Delay before resetting the mailbox:", v.le(2), "µs")

	elif(tag == 'A08D'): # WAKE_UP_SE_TO_ACT_FRAME_DELAY_TIME
		print("      * Delay before sensing an ACT frame:", v.le(2), "µs")

	elif(tag == 'A089'): # ACT_RESPONSE_GUARD_TIME
		print("      * Max time to send ACK:", v.le(2), "ms")

	elif(tag == 'A08B' or tag == 'A082'): # CLT_F_TIMEOUT CLT_A_TIMEOUT
		print("      * Time-out to abort:", v.le(2), "ms")

	elif(tag == 'A094'): # SE_TEMP_ERROR_DELAY_TIME
		# NXP UM: 1 octet; Bit[0:3] timeout value, Bit[7] = 1 -> value in seconds, Bit[4:6] RFU
		b = v.le(1)
		print("      * Delay after TEMP_ERROR:", b & 0x0F, "s" if b & 0x80 else "(No unit defined)")
		if(len(val) != 2):
			print("      * Warning: Len "+str(len(val)//2)+", expected 1 (raw "+val+")")

	elif(tag == 'A084'): # VBAT_THRESHOLD_PHONE_OFF
		print("      * VBAT threshold:", v.le(2), "mV")

	# Table 102. HCI configuration parameters
	elif(tag == 'A0EF' or tag == 'A0E8' or tag == 'A0F0'): # RF_PARAM_CE_UICC1 RF_PARAM_CE_UICC2 RF_PARAM_CE_eSE
		tbl_pip_status = {'00': 'Not created', '01': 'Created & Closed', '02': 'Open'}

		# Type A
		print("     ~ Card Emulation for Type A ~")
		print("      * Pipe Status:", tbl_pip_status.get(v.hex()))
		v.show("      * MODE parameter")
		v.show("      * UID", v.le(1))
		v.show("      * SAK")
		v.show("      * ATQA", 2)
		v.show("      * App. Data", v.le(1))
		v.show("      * FWI_SFGI")
		v.show("      * CID support")
		v.show("      * CLT support")
		v.show("      * Data Rate Max", 3)

		# Type B
		print("     ~ Card Emulation for Type B ~")
		print("      * Pipe Status:", tbl_pip_status.get(v.hex()))
		v.show("      * MODE parameter")
		v.show("      * PUPI", v.le(1))
		v.show("      * AFI")
		v.show("      * ATQB", 4)
		v.show("      * Higher Layer RSP", v.le(1))
		v.show("      * Data Rate Max", 3)

	elif(tag == 'A11A'): # PHONEOFF_TECH_CONFIG
		flags(bits(val), {7: "CE A", 6: "CE B", 5: "CE F"}, STATUS_N, 8)

	elif(tag == 'A022' or tag == 'A023' or tag == 'A024' or tag == 'A025' or tag == 'A0E9' or tag == 'A012'): 
		# HCI pipe status of Connectivity gate for NFCEE_eSE
		# HCI pipe status of APDU gate for NFCEE_eSE
		# HCI pipe status of connectivity gate for NFCEE_UICC1
		# HCI pipe status of APDU gate for NFCEE_UICC1
		# HCI pipe status of connectivity gate for NFCEE_UICC2
		# HCI pipe status of APDU gate for NFCEE_eUICC
		tbl_pipe = {
			'A022': '      * Connectivity Pipe from NFCEE_eSE:', 
			'A023': '      * APDU Pipe from NFCEE_eSE:', 
			'A024': '      * Connectivity Pipe from NFCEE_UICC1:', 
			'A025': '      * APDU Pipe from NFCEE_UICC1:', 
			'A0E9': '      * Connectivity Pipe from NFCEE_UICC2:', 
			'A012': '      * APDU Pipe from NFCEE_eUICC:',}
		tbl_pipe_status = {'00': 'Deleted', '01': 'Closed', '02': 'Open'}
		print(tbl_pipe.get(tag), tbl_pipe_status.get(val, 'RFU'))

	# Table 103. Mechanism to configure the RF transitions:

	elif(tag == 'A017'): # RF_CUST_PHASE_COMPENSATION
		print("    * Phase:", signed16(v.le(2)) * 0.25, "°")

	elif(tag == 'A068'): # RF_LPCD_CFG
		v.skip(9)

		# tbl_lpcd_cfg = {'8224': 'Enable LPCD', '0224': 'Disable LPCD', '8234': 'Enable Advanced LPCD', 'AA24': 'Enable LPCD with retry poll'}
		mode = v.hex(2)
		lpcd = bits(mode[0:2]) # bit 7
		if(lpcd[0] == '1'): # LPCD on
			retry = lpcd[2] == '1' and lpcd[4] == '1' # retry poll
			print("      * LPCD:", "Enabled", ("with retry poll " if retry else "")+"("+mode+")")

			advanced = bits(mode[2:4])[3] == '1' # bit 4
			# read both octets before printing, so a too-short value never leaves half a line
			hybrid = v.hex()
			print("      * Mode: "+("Advanced " if advanced else "")+("LPCD" if hybrid == '00' else "Hybrid LPCD")) # Adv on
			if(hybrid != '00'):
				print("      * Fall-back Counter:", int(hybrid, 16), "("+hybrid+")")

			v.count("      * Threshold coarse", show_hex=True, n=2)
			v.skip(2+20)
			print("      * LPCD Period:", "{:.2f}".format(v.le(2) * 2.63), "ms")
		else:
			print("      * LPCD:", "Disabled", "("+mode+")")

	elif(tag == 'A034'): # RF_DLMA_CFG
		rssi_thres_ab = val[12:204]
		rssi_thres_f = 	val[208:400]
		print("      * APC_ID_REF_AB:", int(val[8:10], 16))
		print("      * NB_ENTRIES_AB:", int(val[10:12], 16))
		print("      * Type A & B RSSI threshold:") # 96 bytes
		RSSI_THRESHOLDS(rssi_thres_ab)
		print("      * APC_ID_REF_F:", int(val[204:206], 16))
		print("      * NB_ENTRIES_F:", int(val[206:208], 16))
		print("      * Type F RSSI threshold:") # 96 bytes
		RSSI_THRESHOLDS(rssi_thres_f)
		# print("[AN13076] for more details.")

	elif(tag == 'A10A'): # RF_DLMA_CLOCK_LESS_CEF_CFG
		rssi_thres_f = 	val[4:196]
		v.count("      * APC_ID_REF_F")
		v.count("      * NB_ENTRIES_F")
		print("      * Type F RSSI threshold:") # 96 bytes
		RSSI_THRESHOLDS(rssi_thres_f)

	elif(tag == 'A00B'): # RF_DPC_CFG
		b_cfg = bits(v.hex())
		print("      * bConfig:", b_cfg)
		flags(b_cfg, {7: "DPC in Reader"}, STATUS, 29, "        ")
		flags(b_cfg, {4: "Overcurrent prevention"}, STATUS_N, 29, "        ")
		flags(b_cfg, {3: "GPADC threshold detection", 2: "Periodic Timer"}, STATUS, 29, "        ")
		print("      * Target Current:", v.le(2), "mA")
		print("      * Hysteresis:", v.le(1), "mA")
		v.skip(2)

		def nibble(entry, i): # signed number (2's complement)
			return (int(entry[i], 16) ^ 0x8) - 0x8
		print("     ~  #  ~  VDDPA  ~  Target I reduct  ~  MAL change  ~  ASK100 rise/fall  ~  ASK10 rise/fall  ~")
		for i in range(37):
			dpc_entry = v.hex(4)
			ask100 = "{} / {}".format(nibble(dpc_entry, 4), nibble(dpc_entry, 5))
			ask10 = "{} / {}".format(nibble(dpc_entry, 6), nibble(dpc_entry, 7))
			print("      {0:^5} {1:>6.2f} V  {2:>10} mA       {3:^14} {4:^20} {5:^19}".format(
				i, i * 0.05 + 1.5, int(dpc_entry[0:2], 16), (int(dpc_entry[2:4], 16) ^ 0x80) - 0x80, ask100, ask10))
			# print("")
			# print("     ~ DPC Entry {} ~".format(i))
			# # byte 0
			# print("      * Target current reduction:", int(dpc_entry[0:2], 16), "mA")
			# # byte 1
			# print("      * Relative change of modulated amplitude level:", (int(dpc_entry[2:4], 16) ^ 0x80) - 0x80) # signed number (2's complement)
			# # byte 2
			# print("      * ASK100, Relative change of rising edge time const:", "{0:<2}".format((int(dpc_entry[4:5], 16) ^ 0x8) - 0x8), end="") # signed number (2's complement)
			# print("      * falling edge time const:", (int(dpc_entry[5:6], 16) ^ 0x8) - 0x8) # signed number (2's complement)
			# # byte 3 (MSB)
			# print("      * ASK 10, Relative change of rising edge time const:", "{0:<2}".format((int(dpc_entry[6:7], 16) ^ 0x8) - 0x8), end="") # signed number (2's complement)
			# print("      * falling edge time const:", (int(dpc_entry[7:8], 16) ^ 0x8) - 0x8) # signed number (2's complement)

	elif(tag == 'A00D'): # RF_TRANSITION_CFG # 之後擴充~~
		trans_id = val[0:2]
		regi_addr = val[2:4]
		regi_val = val[4:]

		# Register value is little endian of any length; bit fields are taken from it zero-extended to 32 bits
		regi_bytes = [regi_val[i:i+2] for i in range(0, len(regi_val) - 1, 2)]
		b_regi_val = "".join(bin(int(b, 16))[2::].zfill(8) for b in reversed(regi_bytes))
		b32 = b_regi_val.zfill(32)[-32:]
		print("      * Transition ID:", 		NFC_table.tbl_rf_trans_id.get(trans_id, "RFU"), "("+trans_id+")")
		print("      * CLIF register offset:", 	NFC_table.tbl_register.get(regi_addr, "RFU"), "("+regi_addr+")")
		print("      * Register Val:", regi_val, "( "+ b_regi_val +" )")

		if(regi_addr == '50'): # 6
			print("        * GSP_DEFAULT_TX2:", b32[2:7])
			print("        * GSP_DEFAULT_TX1:", b32[7:12])
			print("        * GSP_CM_TX2:", 		b32[12:17])
			print("        * GSP_CM_TX1:", 		b32[17:22])
			print("        * GSP_RM_TX2:", 		b32[22:27])
			print("        * GSP_RM_TX1:", 		b32[27:32])

		elif(regi_addr == '4E' or regi_addr == '4F'): # 6
			tx = {'4E': 'TX1', '4F': 'TX2'}[regi_addr]
			print("        * GSN_DEFAULT_"+tx+":", 	b32[7:12])
			print("        * GSN_MOD_CM_"+tx+":", 	b32[12:17])
			print("        * GSN_CW_CM_"+tx+":", 	b32[17:22])
			print("        * GSN_MOD_RM_"+tx+":", 	b32[22:27])
			print("        * GSN_CW_RM_"+tx+":", 	b32[27:32])

		elif(regi_addr == 'AB'): # 6
			regi_b0 = regi_bytes[0] if len(regi_bytes) > 0 else '00'
			regi_b1 = regi_bytes[1] if len(regi_bytes) > 1 else '00'
			print("        * TX1_SS_TARGET_SCALE:", int(regi_b0, 16), "( "+regi_b0+" )")
			print("        * TX2_SS_TARGET_SCALE:", int(regi_b1, 16), "( "+regi_b1+" )")

		elif(regi_addr == '32'): # 6
			print("        * TX_UNDERSHOOT_PATTERN:", 		b32[0:16])
			print("        * TX_EXTENDED_TRANSMISSION:", 	b32[24:26])
			print("        * TX_UNDERSHOOT_PATTERN_LEN:", 	b32[27:31])
			print("        * TX_UNDERSHOOT_PROT_ENABLE:", 	NFC_table.tbl_general_status.get('0'+b32[31:32]))

		elif(regi_addr == '40'): # 6
			print("        * DGRM_RSSI_TARGET:", 				b32[15:25])
			print("        * DGRM_SIGNAL_DETECT_TH_OVR_VAL:", 	b32[25:32])
	elif(tag == 'A09E'): # RX_CTRL_CFG
		b_cfg = bits(v.hex())
		print("      * Config:", b_cfg)
		flags(b_cfg, {5: "Rx improvements for GreenCar", 4: "Clock-less CeB field strength RSSI conversion"}, STATUS, indent="        ")

		# print("      * Ref Interpolated RSSI measured at 8 A/m:", "{0:.2f}".format(int(val[val_payload:(val_payload+2*2)], 16) / 2048), "mV (Big Endian)")
		print("      * Ref Interpolated RSSI measured at 8 A/m:", "{0:.2f}".format(v.le(2) / 2048), "mV")
		# print("      * LPDET level:", int(val[val_payload:(val_payload+2*2)], 16), "mA (Big Endian)")
		print("      * LPDET:", v.le(2), "mA/m")
		# print("      * NFCLD level:", int(val[val_payload:(val_payload+2*2)], 16), "mA (Big Endian)")
		print("      * NFCLD ON:", v.le(2), "mA/m")
		print("      * NFCLD ON/OFF ratio:", v.le(1), "%")
		print("      * Green Car threshold:", v.le(2), "mA/m")
		print("      * Clock-less CeB:", v.le(2), "mA/m")

	elif(tag == 'A17E'): # ADVANCED_HYBRID_LPCD_CFG
		b_cfg = bits(v.hex()) + bits(v.hex())
		print("      * Config:", b_cfg)
		flags(b_cfg, {15: "POLL_TYPE_A", 14: "POLL_TYPE_B", 13: "POLL_TYPE_F", 12: "POLL_TYPE_V",
					  0: "Advanced Hybrid LPCD"}, STATUS, 24, "        ")

	elif(tag == 'A12E'): # FDT_CONFIG
		print("      * Tx BitPhase Ext Clock:  ", v.hex())
		print("      * Tx BitPhase Clock-less: ", v.hex())
		print("      * Tx BitPhase Bpsk Delay: ", v.hex())
		print("       ~ A variation of +1 in the register means a shift of +1/13.56Mhz s on the FDT time")

# --------------------------------------------------------------------------------

	elif(tag == 'A06A'): # RF_CLK_PLL_DPLL3
		for clock, phases in (("Sys / Xtal clk", v.hex(8)), ("Clock-less", v.hex(8))):
			rf_on, a, b, f = ("{0:.2f} °".format(le(phases, p, 2) / 4) for p in (0, 4, 8, 12))
			print("     ~ "+clock+":")
			print("      * RF ON:", rf_on, " * A:", a, " * B:", b, " * F:", f)

	elif(tag == 'A0A4'): # HFatt. Phase Correction
		v.skip(5)
		print("     ~  HFatt_code  ~  Val  ~  Hex  ~")
		for i in range(64):
			octets = v.hex(2)
			val_hex = octets[2:4] + octets[0:2]
			print("         {0:^9}  {1:6.3f}  {2:^8}".format(i, int(val_hex, 16) * 0.125, val_hex))

	elif(tag == 'A0AF'): # 2.7 Card Mode Cfg
		cfg_ab = val[0:2]
		ref_vddpa_ab = val[6:8]
		cfg_f = val[8:10]
		ref_vddpa_f = peek(val, 14) # optional: only AB when the value has < 8 octets
		b_cfg_ab, b_cfg_f = bits(cfg_ab), bits(cfg_f)
		if(cfg_ab[1:2] == '0' and cfg_f[1:2] == '0'):
			print("      * DLMA:", "Disabled")
			refs = ["      * Ref. VDDPA AB:           ", 1.5 + int(ref_vddpa_ab, 16) * 0.05, "V"]
			if(ref_vddpa_f):
				refs += ["      * Ref. VDDPA F:           ", 1.5 + int(ref_vddpa_f, 16) * 0.05, "V"]
			print(*refs)
		else:
			print("      * DLMA:", "Enable")
			for i, name, mode in ((7, "APC TX", ""), (6, "BPSK", " (m3)"), (5, "Single Driver", " (m1)"), (4, "APC Arbitrary Phase", "")):
				print("      * {0:<25} {1:<11} * {2:<24} {3:<11}".format(
					name+" AB"+mode+":", STATUS.get('0'+b_cfg_ab[i]), name+" F"+mode+":", STATUS.get('0'+b_cfg_f[i])))

			# print("      "+"{0:<40}".format("* APC TX F: "+NFC_table.tbl_general_status.get(b_cfg_f[7:8])))
			# print("      "+"{0:<40}".format("* BPSK F: "+NFC_table.tbl_general_status.get(b_cfg_f[6:7])))
			# print("      "+"{0:<40}".format("* Single Driver F: "+NFC_table.tbl_general_status.get(b_cfg_f[5:6])))
			# print("      "+"{0:<40}".format("* APC Arbitrary Phase F: "+NFC_table.tbl_general_status.get(b_cfg_f[4:5])))
		tbl_rssi = {'0': 'Raw', '1': 'Interpolated'}
		print("      {0:<20}{1:^20}{2:<19}{3:^20}".format("* APC AB uses RSSI:", tbl_rssi.get(b_cfg_ab[3]), "* APC F uses RSSI:", tbl_rssi.get(b_cfg_f[3])))

	elif(tag == 'A0A7'):
		print("      * GSN_MOD_RM:", bits(val[8:10])[3:])
		print("      * GSN_CW_RM:", bits(val[10:12])[3:])
		print("      * GSP_RM:", bits(val[12:14])[3:])
		print("      * TX_SS_TARGET_SCALE:", int(val[16:18], 16))
		print("      * TX_PH_SHIFT_DIV10:", "{0:d} °".format(int(val[18:20], 16) * 9))
		print("      * TX_PH_SHIFT_MOD10:", "{0:.1f} °".format(int(val[20:22], 16) * 0.9))

	elif(tag == 'A0A8'):
		# per bit rate 4 octets: residual carrier, -, time constant, -
		for tech, octets, rates, has_residual in (
				("A", val[0:32], ("A106", "A212", "A424", "A848"), ()),
				("B", val[32:64], ("B106", "B212", "B424", "B848"), ("B106", "B212", "B424", "B848")),
				("F", val[64:80], ("F212", "F424"), ("F212", "F424")),
				("V", val[80:128], ("V100_26", "V10_26", "V100_53", "V10_53", "V100_106", "V100_212"), ("V10_26", "V10_53"))):
			print("     ~ Type "+tech+" ~")
			for i, rate in enumerate(rates):
				line = "      * "+rate+", Time const cfg of falling / rising edge: "+octets[8*i+4:8*i+6]
				if(rate in has_residual):
					line += "      * "+rate+", RESIDUAL carrier: "+octets[8*i:8*i+2]
				print(line)

	elif(tag == 'A098'):
		print("      * Measured LMA phone ON:", v.le(1), "mV")
		print("      * Measured RSSI:", v.le(2))
		print("      * Ref. field strength:", int(v.hex()[0], 16), "A/m") # NXP UM: byte3 Bit[4:7]
		print("      * Ref. VDDPA DLMA OFF:", 1.5 + v.le(1) * 0.05, "V")
		print("      * Measured LMA Type A clock-less mode:", v.le(1), "mV")
		print("      * Measured LMA Type B clock-less mode:", v.le(1), "mV")
		print("      * Measured LMA Type F clock-less mode:", v.le(1), "mV")

	elif(tag == 'A0AB'):
		v.skip(2)
		for i in range(64):
			val_set = v.hex(2)
			print("      * HFatt code {0:>2}:".format(i), "{0:>5}".format(le(val_set, 0, 2)), "set", "("+val_set+")")

	elif(tag == 'A0A9'):
		pre = '0'
		print("     ~  Entry  ~  ID  ~  Equiv TX (Vpp)  ~  VDDPA (V)  ~  TxScaling  ~  Mode 3  ~  DriNum  ~  NCIcmd  ~")
		for i in range(int(val_len/3)):
			entry_val = v.hex(3)
			if(entry_val != pre):
				entry_b = bits(entry_val[0:2])
				entry_vddpa = int(entry_val[2:4], 16) * 0.05 + 1.5
				entry_tx_scaling = int(entry_val[4:6], 16)
				entry_mode_3 = int(entry_b[1])
				entry_dv_num = 2 - int(entry_b[0])
				# print("      * Equiv TX (Vpp):", "{0:.2f}".format((int(entry_val[2:4], 16) * 0.05 + 1.5) * (int(entry_val[4:6], 16) / 255) * (2 - int(bin(int(entry_val[0:1], 16))[2::].zfill(4)[0:1], 2)) * (1 + int(bin(int(entry_val[0:1], 16))[2::].zfill(4)[1:2], 2))))
				equiv_tx = entry_vddpa * (entry_tx_scaling / 255) * entry_dv_num * (1 + entry_mode_3)
				print("          {0:>2}      {1:>2}        {2:>5.2f}            {3:>4.2f}            {4:>3}           {5}          {6}       {7}".format(
					i, int(entry_b[2:], 2), equiv_tx, entry_vddpa, entry_tx_scaling, entry_mode_3, entry_dv_num, entry_val))
				pre = entry_val

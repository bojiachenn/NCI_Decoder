import fields
import Nxp_pkg.__table__ as NFC_table
from range_lookup import lookup

handler = fields.handler(lambda vendor, model: NFC_table)

# Table 13. SN2x0 NFCC-NCI additional commands/notifications

PWR_MODE_00 = '0'
TEST_ID_3F = '32'
DPC_TYPE = '02'
# NOTE: nothing in the decoder ever sets AST_LOOP, so it always stays '00' and the
# READ_TXLDO_CURRENT ('01') / READ_RSSI ('02') branches of READ_OPTION_CMD/RSP (OID 0x32)
# are currently unreachable. The NXP UM is needed to determine the switch condition.
AST_LOOP = '00'

def print_status(r, defined=None, other="Forbidden"):
    """Status without its hex value; `defined` lists the codes the command allows, `other` names the rest."""
    status = r.hex()
    if(defined is None or status in defined):
        print("  * Status:", NFC_table.tbl_status_codes.get(status, "RFU"))
    else:
        print("  * Status:", other)

# 2F 00
@handler
def CORE_SET_POWER_MODE_CMD(r):
    """""""""""""""
		[CORE_SET_POWER_MODE_CMD]
    Mode:       1 Octet     Command to request the SN2x0 NFCC to enable/disable
                            the Standby State
	"""""""""""""""
    global PWR_MODE_00
    PWR_MODE_00 = r.hex()
    print("  * Mode:", {
        '00': "Standby State disabled",
        '01': "Standby State enabled",
        '02': "Autonomous Mode enabled",
        '03': "ULPDET State enabled",
        '04': "Autonomous Mode enabled with Poll",
        '05': "ULPDET enabled with NCI notifications",
    }.get(PWR_MODE_00, "RFU"))


# 4F 00
@handler
def CORE_SET_POWER_MODE_RSP(r):
    """""""""""""""
		[CORE_SET_POWER_MODE_RSP]
    Status:         1 Octet
	"""""""""""""""
    print_status(r)

# 2F 01
@handler
def SET_NFC_SERVICE_STATUS_CMD(r):
    """""""""""""""
		[SET_NFC_SERVICE_STATUS_CMD]
    Mode:       1 Octet
	"""""""""""""""
    print("  * Mode:", {'00': "NFC service OFF", '01': "NFC service ON"}.get(r.hex(), "RFU"))

# 4F 01
@handler
def SET_NFC_SERVICE_STATUS_RSP(r):
    """""""""""""""
		[SET_NFC_SERVICE_STATUS_RSP]
    Status:         1 Octet
	"""""""""""""""
    print_status(r)

# 2F 02
@handler
def NCI_PROPRIETARY_ACT_CMD(r):
    """""""""""""""
		[NCI_PROPRIETARY_ACT_CMD]
    (Empty)
	"""""""""""""""
    print('{0:^25}'.format("(Empty)"))

# 4F 02
@handler
def NCI_PROPRIETARY_ACT_RSP(r):
    """""""""""""""
		[NCI_PROPRIETARY_ACT_RSP]
    Status:         1 Octet
    FW_Build_Nb:    4 Octets
	"""""""""""""""
    print_status(r, ('00', '03'))
    r.show("  * FW_Build_Nb", 4)

# 6F 04
@handler
def APDU_LOGGING_NTF(r):
    """""""""""""""
		[APDU_LOGGING_NTF]
    Logging Opcode:     1 octet     0x60
    RFU Length:         1 octet     Do not Care
    Timestamp:          2 octets    Indicates a timestamp with a maximum recording time of 1024ms with step of 16μs
    Category:           1 octet     0x0B: C-APDU from eSE
                                    0x1B: R-APDU from eSE
                                    0x2B: C-APDU from UICCx
                                    0x3B: R-APDU from UICCx
    APDU Data:          5 octets    First 5 bytes of the C-APDU
                        2 octets    Last 2 bytes of the R-APDU
	"""""""""""""""
    op_code = r.hex()
    print("  * Logging Opcode:", op_code, *(["(Should be 0x60)"] if op_code != '60' else []))

    # Do not Care
    r.skip(1)

    step = r.hex(2) # max: 6400 step = 1024 ms
    time = int(step, 16) * 16   # 1 step = 16 μs
    time_ms = time / 1000       # 1000 μs = 1 ms
    print("  * Timestamp:", time_ms, "ms")

    category = r.hex()
    print("  * Category:", {
        '0B': "C-APDU from eSE",
        '1B': "R-APDU from eSE",
        '2B': "C-APDU from UICCx",
        '3B': "R-APDU from UICCx",
    }.get(category, "Error "+category))

    if(category == '0B' or category == '2B'): # C-APDU
        r.show("  * APDU Data", 5, "(First 5 bytes of the C-APDU)")
    elif(category == '1B' or category == '3B'): # R-APDU
        r.show("  * APDU Data", 2, "(Last 2 bytes of the R-APDU)")
    else: # unknown Category: show whatever is left
        r.show("  * APDU Data", r.left())

# 2F 14
@handler
def RF_GET_TRANSITION_CMD(r):
    """""""""""""""
		[RF_GET_TRANSITION_CMD]
    RF Transition ID:       1 Octet         RF Transition Identifier
    CLIF Register Offset:   1 Octet         Offset of the register to read out from the CLIF
	"""""""""""""""
    r.enum("  * RF Transition ID", "tbl_rf_trans_id")
    r.show("  * CLIF Register Offset")

# 4F 14
@handler
def RF_GET_TRANSITION_RSP(r):
    """""""""""""""
		[RF_GET_TRANSITION_RSP]
    Status:                 1 Octet                 
    RF Transition Length:   1 Octet                 
    RF Transition Value:    1, 2 or 4 Octet(s)      Value coded in Little Endian
    """""""""""""""
    print_status(r, ('00', '01', '06'))
    val = r.hex(r.count("  * RF Transition Len"))
    val_le = ''.join(val[i:i+2] for i in range(len(val)-2, -1, -2)) # Little Endian
    print("  * RF Transition Val:", "0x"+val_le, "(raw "+val+")")

# 6F 17
@handler
def WTX_NTF(r):
    """""""""""""""
		[WTX_NTF]
    (Empty)     Notification indicating that RF communication is in phase of
                WTX(RTOX) REQ/RESP exchange for longer period of time
	"""""""""""""""
    print('{0:^25}'.format("(Empty)"))

# 2F 1C
@handler
def LOW_POWER_TAG_REMOVAL_CMD(r):
    """""""""""""""
		[LOW_POWER_TAG_REMOVAL_CMD]
    (Empty)     Starts the low power tag removal detection command
	"""""""""""""""
    print('{0:^25}'.format("(Empty)"))

# 4F 1C
@handler
def LOW_POWER_TAG_REMOVAL_RSP(r):
    """""""""""""""
	    [LOW_POWER_TAG_REMOVAL_RSP]
    Status:         1 Octet     The NFCC reset the eSE if the eSE is currently powered on.
                                Then it returns STATUS_OK.
    """""""""""""""
    print_status(r, ('00', '01', '09'))

# 6F 1C
@handler
def LOW_POWER_TAG_REMOVAL_NTF(r):
    """""""""""""""
		[LOW_POWER_TAG_REMOVAL_NTF]
    (Empty)     Notify the host that the previously detected target has been
                removed from the NFCC proximity.
	"""""""""""""""
    print('{0:^25}'.format("(Empty)"))

# 2F 1E
@handler
def SYSTEM_ESE_POWER_CYCLE_CMD(r):
    """""""""""""""
		[SYSTEM_ESE_POWER_CYCLE_CMD]
    (Empty)     Command to reset the eSE
	"""""""""""""""
    print('{0:^25}'.format("(Empty)"))

# 4F 1E
@handler
def SYSTEM_ESE_POWER_CYCLE_RSP(r):
    """""""""""""""
		[SYSTEM_ESE_POWER_CYCLE_RSP]
    Status:         1 Octet     The NFCC reset the eSE if the eSE is currently powered on. 
                                Then it returns STATUS_OK.
	"""""""""""""""
    print_status(r, ('00', '01', '09'))

# 2F 1F
@handler
def COLD_RESET_CMD(r):
    """""""""""""""
		[COLD_RESET_CMD]
    RESET by pin:         1 Octet
	"""""""""""""""
    print("  * RESET by pin:", "SE reset "+lookup(NFC_table.tbl_general_status_n, r.hex()))

# 4F 1F
@handler
def COLD_RESET_RSP(r):
    """""""""""""""
		[COLD_RESET_RSP]
    Status:         1 Octet     Status of Cold Reset
	"""""""""""""""
    print_status(r)

# 6F 1F
@handler
def COLD_RESET_NTF(r):
    """""""""""""""
		[COLD_RESET_NTF]
    Status:         1 Octet     Status of Cold Reset
	"""""""""""""""
    print("  * Status:", "successfully done" if r.hex() == '00' else "at least one internal verification failed")

# 2F 21
@handler
def FLUSH_SRAM_AO_TO_FLASH_CMD(r):
    """""""""""""""
		[FLUSH_SRAM_AO_TO_FLASH_CMD]
    (Empty)     Command to save the content of the SRAM Always ON to FLASH.
	"""""""""""""""
    print('{0:^25}'.format("(Empty)"))

# 4F 21
@handler
def FLUSH_SRAM_AO_TO_FLASH_RSP(r):
    """""""""""""""
		[FLUSH_SRAM_AO_TO_FLASH_RSP]
    Status:         1 Octet     The NFCC writes the SRAM Always On content into flash if 
                                content of both areas is different. Then it returns STATUS_OK.
	"""""""""""""""
    print_status(r, ('00', '01', '09', '06'))

# 2F 30
@handler
def TEST_PRBS_CMD(r):
    """""""""""""""
        [TEST_PRBS_CMD]
    PRBS Mode:              1 Octet
    PRBS type:              1 Octet
    Technology to stream:   1 Octet
    Bitrate:                1 Octet
    PRBS series length:     2 Octets
    """""""""""""""
    print("  * PRBS Mode:", {'00': "Firmware generated PRBS", '01': "Firmware generated PRBS"}.get(r.hex(), "RFU"))
    print("  * PRBS Type:", {
        '00': "PRBS9 when Hardware generated PRBS selected",
        '01': "PRBS15 when Hardware generated PRBS selected",
    }.get(r.hex(), "Ignored when Firmware generated PRBS is selected"))
    print("  * Technology to stream:", {'00': "Type A", '01': "Type B", '02': "Type F", '03': "Type V"}.get(r.hex(), "RFU"))
    br = r.hex()
    if(br == '00' or br == '01' or br == '02' or br == '03'):
        print("  * Bitrate:", NFC_table.tbl_bit_rates.get(br))
    else:
        print("  * Bitrate:", "26 Kbit/s" if br == '04' else "RFU")
    r.show("  * PRBS series length", 2)
    
# 4F 30
@handler
def TEST_PRBS_RSP(r):
    """""""""""""""
		[TEST_PRBS_RSP]
    Status:         1 Octet
	"""""""""""""""
    print_status(r, ('00', '05', '06', '09'), other="RFU")

# 2F 32
@handler
def READ_OPTION_CMD(r):
    """""""""""""""
		[READ_TXLDO_CURRENT_CMD]        |       [READ_RSSI_CMD]                 |       [RF_TEST_API_CMD]
    Test ID:            1 Octet (0x08)  |   Test ID:            1 Octet (0x20)  |   HW Regi:      1 Octet
    Wait_Time:          1 Octet         |   Wait_Time:          1 Octet         |   
	"""""""""""""""
    # AST_LOOP is never set anywhere, so the '01'/'02' branches below are currently
    # unreachable; the NXP UM is needed to determine the switch condition.
    if(AST_LOOP == '01'):
        print("  << READ_TXLDO_CURRENT_CMD >>  ")
        print("  * Test ID:", "Read TxLdo current", "("+r.hex()+")")
        print("  * Wait_Time:", int(r.hex(), 16), "µs")

    elif(AST_LOOP == '02'):
        print("  << READ_RSSI_CMD >>  ")
        print("  * Test ID:", "Read RSSI Command", "("+r.hex()+")")
        print("  * Wait_Time:", int(r.hex(), 16), "µs")

    elif(AST_LOOP == '00'):
        print("  << RF_TEST_API_CMD >>  ")
        tbl_hw_regi = {'08': 'GPADC_SENSOR_TXLDO_CURRENT', '0C': 'GPADC_SENSOR_RSSI', '0D': 'GPADC_SENSOR_VDDPA', }
        print("  * HW Regi:", tbl_hw_regi.get(r.hex(), 'RFU'))

# 4F 32
@handler
def READ_OPTION_RSP(r):
    """""""""""""""
		[READ_TXLDO_CURRENT_RSP]        |   	[READ_RSSI_RSP]             |       [RF_TEST_API_RSP]
    Status:             1 Octet         |   Status:             1 Octet     |   Status:             1 Octet
    TXLDO_CURRENT:      2 Octets        |   RSSI_VALUE:         4 Octets    |   HW Regi Val:        2 Octets
                                        |   Interpolated RSSI:  4 Octets    |   
	"""""""""""""""
    # AST_LOOP is never set anywhere, so the '01'/'02' branches below are currently
    # unreachable; the NXP UM is needed to determine the switch condition.
    if(AST_LOOP == '01'):
        print("  << READ_TXLDO_CURRENT_RSP >>  ")
        print_status(r)
        print("  * TXLDO_CURRENT:", r.le(2), "mA")

    elif(AST_LOOP == '02'):
        print("  << READ_RSSI_RSP >>  ")
        print_status(r)
        r.skip(2)
        r.show("  * RSSI_VALUE", 4)
        r.show("  * Interpolated RSSI", 4)

    elif(AST_LOOP == '00'):
        print("  << RF_TEST_API_RSP >>  ")
        print_status(r)
        r.show("  * HW Regi Val", 2)

# 2F 33
@handler
def TEST_PRBS_CARD_CMD(r):
    """""""""""""""
		[TEST_PRBS_CARD_CMD]
    PRBS Mode:                                   1 Octet
    Test Type:                                   1 Octet
    Pseudo random pattern:  (clock-less mode)    1 Octet
    Fixed Pattern:          (clock mode)         16 Octets
	"""""""""""""""
    prbs_mode = r.hex()
    tbl_prbs_mode = {'00': 'Start PRBS Card Mode', '01': 'Stop PRBS Card Mode'}
    print("  * PRBS Mode:", tbl_prbs_mode.get(prbs_mode, 'RFU'))

    if(prbs_mode == '00'):
        tbl_tech = {'00': 'Type A', '01': 'Type B', '10': 'Type F',}
        tbl_bitrate = {'00': '106k', '01': '212k', '10': '424k', '11': '848k', }
        test_type = r.hex()
        test_type_b = fields.bits(test_type)
        print("  * Test Type:", test_type_b, "("+test_type+")")
        print("   ~ {:<20}".format("Sys clk platform:"), NFC_table.tbl_general_status.get('0'+test_type_b[2]))
        print("   ~ {:<20}".format("Clk-less platform:"), NFC_table.tbl_general_status.get('0'+test_type_b[3]))
        print("   ~ {:<20}".format("Technology:"), tbl_tech.get(test_type_b[4:6]))
        print("   ~ {:<20}".format("Bit Rate:"), tbl_bitrate.get(test_type_b[6:8]))

        if(test_type_b[3] == '1'): # Clk-less platform
            r.show("  * Pseudo random pattern")
        if(test_type_b[2] == '1'): # Sys clk platform
            fixed_pattern = r.hex(16)
            print("  Fixed Pattern:", *("0x"+fixed_pattern[i:i+2].upper() for i in range(0, 32, 2)))

# 4F 33
@handler
def TEST_PRBS_CARD_RSP(r):
    """""""""""""""
		[TEST_PRBS_CARD_RSP]
    Status:         1 Octet
	"""""""""""""""
    print_status(r)

# 6F 35
@handler
def L1_DEBUG_NTF(r):
    """""""""""""""
		[L1_DEBUG_NTF]
    Major_Time_Stamp:   2 Octets
    Minor_Time_Stamp:   2 Octets
    RSSI or DLMA:       2 or 4 Octets
    CLIF State:         1 Octet
    Extra Debug data    1 Octet (optional)
	"""""""""""""""
    tbl_tech_mode = {
        '0': 'Not detected yet',
        '1': 'Card Emulation NFC-A',
        '2': 'Card Emulation NFC-B',
        '3': 'Card Emulation NFC-F',
        '8': 'Reader mode NFC-A',
        '9': 'Reader mode NFC-B',
        'A': 'Reader mode NFC-F',
        'F': 'Reader mode NFC-V',
    }
    tbl_TTC_1 = {
        '1': 'ACTIVATED',
        '2': 'DATA_RX',
        '3': 'RX_DESELECT',
        '4': 'RX_WTX',
        '5': 'ERROR',
        '6': 'RX_ACK',
        '7': 'RX_NAK',
        '8': 'DATA_TX',
        'A': 'TX_DESELECT',
        'B': 'TX_WTX',
        'C': 'TX_ACK',
        'D': 'TX_NAK',
        'E': 'EXTENDED',
    }
    tbl_TTC_2 = {
        '1': 'ACTIVATED',
        '2': 'DATA_RX',
        '3': 'RX_READ',
        '4': 'RX_WRITE',
        '5': 'ERROR',
        '6': 'DATA_TX',
        '7': 'TX_READ',
        '8': 'TX_WRITE',
    }
    tbl_TTC_3 = {
        '2': 'DATA_RX',
        '8': 'DATA_TX',
    }

    major_time = r.le(2)
    minor_time = r.le(2)
    print("  * Time:", major_time, "ms", minor_time, "µs")

    val_len = r.left() # remaining bytes
    if(val_len == 3 or val_len == 4): # non-TX event
        r.show("  * RSSI", 2, "(MSB)")
    elif(val_len == 5 or val_len == 6): # TX event
        r.show("  * DLMA", 4, "(LSB)")

    tech_mode, trigger = r.show("  * CLIF State")
    print("    * Tech & Mode:", tbl_tech_mode.get(tech_mode, 'RFU'))
    if(tech_mode in '1289'):
        print("    * Trigger Type:", tbl_TTC_1.get(trigger, 'RFU'))
    elif(tech_mode == 'A'):
        print("    * Trigger Type:", tbl_TTC_2.get(trigger, 'RFU'))
    elif(tech_mode == 'F'):
        print("    * Trigger Type:", tbl_TTC_3.get(trigger, 'RFU'))

    if(val_len == 4 or val_len == 6):
        r.show("  * Extra Debug data")

# 6F 36
@handler
def L2_DEBUG_NTF(r):
    """""""""""""""
		[L2_DEBUG_NTF]
    Tag:                4 Bits
    Length:             4 Bits
    Major_Time_Stamp:   2 Octets
    Minor_Time_Stamp:   2 Octets
    RSSI or DLMA:       2 or 4 Octets 
    CLIF State:         1 Octet              |   FeliCa CMD:   1 Octet   |          FeliCa CMD:     2 Octets
    Extra Debug data    1 Octet (optional)   |                           |          
	"""""""""""""""
    tbl_tag = {
        '1': 'L2 EVENT',
        '2': 'FELICA CMD',
        '3': 'FELICA SYSTEM CODE',
        '4': 'FELICA RSP',
        '5': 'MISC',
        'A': 'CMA',
    }
    tbl_tech_mode = {
        '1': 'Card Emulation NFC-A',
        '2': 'Card Emulation NFC-B',
        '3': 'Card Emulation NFC-F',
        '8': 'Reader mode NFC-A',
        '9': 'Reader mode NFC-B',
        'A': 'Reader mode NFC-F',
        'F': 'Reader mode NFC-V',
    }
    tbl_TTC_1 = {
        '1': 'MODULATION_DETECTED',
        '2': 'DATA_RX',
        '3': 'TIMEOUT/RSSI',
        '4': 'ACTIVE_ISO14443_3',
        '5': 'ERROR',
        '6': 'SENSING',
        '7': 'ACTIVE_ISO14443_4',
        '8': 'RF_ON',
        '9': 'RF_OFF',
        'A': 'DATA_TX',
        'C': 'LPCD_WUP',
    }
    tbl_TTC_2 = {
        '1': 'SLPV_REQ',
        '2': 'INVENTORY_RESP',
        '6': 'INVENTORY_REQ_1_SLOT',
        '7': 'ACTIVATION',
        'A': 'INVENTORY_REQ_16_SLOT',
    }
    tbl_misc_event = {
        '01': 'GENERIC ERROR',
        '02': 'FELICA CM: EMPTY FRAME FROM ESE',
        '03': 'L2 NTF BUFFER OVERFLOW',
        '05': 'FELICA CM: RF ERROR',
    }
    tbl_TT_cma = {
        '03': 'CLT_CMD',
        '04': 'CLT_DATA_RX',
        '05': 'CLT_DATA_TX',
        '06': 'RATS_RECEIVED',
        '07': 'ATQA_SENT',
        '08': 'UID_SENT',
        '0A': 'ATS_SENT',
        '0B': 'HLTA_DETECTED',
        '0C': 'ERROR',
        '0D': 'EMD_DETECTED',
    }

    tag_len = r.hex()   # one octet: high nibble = Tag, low nibble = Length (JS reads it as one byte)
    tag, length = tag_len[0], int(tag_len[1], 16)
    print("  * Tag:", tbl_tag.get(tag, 'RFU'))
    major_time = r.le(2)
    minor_time = r.le(2)
    print("  * Time:", major_time, "ms", minor_time, "µs")

    has_extra = False
    if(tag == '1'): # L2 event
        if(length in (7, 8)): # non-TX event
            r.show("  * RSSI", 2, "(MSB)")
        elif(length in (9, 10)): # TX event
            r.show("  * DLMA", 4, "(LSB)")

        tech_mode, trigger = r.show("  * CLIF State")
        print("    * Tech & Mode:", tbl_tech_mode.get(tech_mode, 'RFU'))
        if(tech_mode in '1289A'):
            print("    * Trigger Type:", tbl_TTC_1.get(trigger, 'RFU'))
        elif(tech_mode == 'F'):
            print("    * Trigger Type:", tbl_TTC_2.get(trigger, 'RFU'))
        has_extra = length in (8, 10)

    elif(tag == '2'): # FELICA CMD
        r.show("  * RSSI", 2, "(MSB)")
        r.show("  * FeliCa CMD")
        has_extra = length == 8

    elif(tag == '3'): # FELICA SYSTEM CODE
        r.show("  * FeliCa CMD", 2)

    elif(tag == '4'): # FELICA RSP
        r.show("  * DLMA", 4, "(LSB)")
        r.show("  * FeliCa RSP")
        r.show("  * RSP status flag", 2)
        has_extra = length == 12

    elif(tag == '5'): # MISC
        print("  * Misc Event trig:", tbl_misc_event.get(r.hex(), 'RFU'))
        has_extra = length == 6

    elif(tag == 'A'): # CMA
        trig_type = r.hex()
        print("  * Trig type:", tbl_TT_cma.get(trig_type, 'RFU'))
        if(length > 5):
            print("  * Extra data info:", r.rest())
            CMA_EXTRA_DATA(r, trig_type, length - 5)

    if(has_extra):
        r.show("  * Extra data info")

def CMA_EXTRA_DATA(r, trig_type, size):
    """Sub-fields of the L2_DEBUG_NTF extra data, by CMA trigger type (tbl_TT_cma)."""
    if(trig_type == '03'):
        state = r.hex()
        if(state in ('08', '09')):
            print("    * Type:", {'08': "CLT_IDLE", '09': "CLT_HALT"}[state], "("+state+")")
    elif(trig_type == '04'):
        print("    * CLT RX Data:", r.hex(min(int(r.hex(), 16), r.left()))) # up to the end of the Tag's data
    elif(trig_type == '05'):
        print("    * CLT TX Data:", r.hex(min(int(r.hex(), 16), r.left()))) # up to the end of the Tag's data
    elif(trig_type == '06'):
        r.show("    * RATS received", 2)
    elif(trig_type == '07'):
        request = r.hex()
        if(request in ('26', '52')):
            print("    * Type:", {'26': "REQA", '52': "WUPA"}[request], "("+request+")")
        r.show("    * ATQA sent", 2)
    elif(trig_type == '08'):
        r.show("    * Anti-Collision Lv")
    elif(trig_type == '0A'):
        r.show("    * APC", 4)
        r.show("    * ATS sent", 5)
    elif(trig_type == '0B'):
        r.show("    * HLTA received", 2)
    elif(trig_type == '0C'):
        print("    * Data received:", r.hex(min(r.le(2), r.left()))) # up to the end of the Tag's data
    else: # 0D EMD_DETECTED / RFU: no sub-fields, the extra data (already printed above) is consumed
        r.skip(min(size, r.left()))

# 2F 3D
@handler
def RF_SPC_CMD(r):
    """""""""""""""
        [RF_SPC_CMD]
    SPC Config:     1 Octet
    """""""""""""""
    tbl_spc_cfg = {'30': 'Configure NFCC for SPC', '31': 'Start SPC algorithm'}
    spc_cfg = r.hex()
    print("  * SPC Cfg:", tbl_spc_cfg.get(spc_cfg, 'RFU'))
    if(spc_cfg == '30'):
        block_nb = r.show("  * Block Nb")
        r.show("  * Algo settings" if block_nb == '00' else "  * PLL settings", r.left())

# 4F 3D
@handler
def RF_SPC_RSP(r):
    """""""""""""""
        [RF_SPC_RSP]
    Status:         1 Octet
    """""""""""""""
    print_status(r)
    
# 6F 3D
@handler
def RF_SPC_NTF(r):
    """""""""""""""
        [RF_SPC_NTF]
    Status:                 1 Octet
    IndexStart:             1 Octet
    IndexEnd:               1 Octet
    RSSI:                   2 Octets
    CustomerPhaseTrim:      2 Octets
    """""""""""""""
    tbl_spc_status = {
        '00': 'SPC_STATUS_OK (OK, phase offset updated)',
        '01': 'SPC_STATUS_RX_PROTECTION (NOK)',
        '02': 'SPC_STATUS_OVERCURRENT (NOK)',
        '04': 'SPC_STATUS_OVERCURRENT_DISCARD (OK, phase offset updated)',
        '08': 'SPC_STATUS_RSSITHRESH_DISCARD',
        'F0': 'RFU',
    }
    print("  * Status:", tbl_spc_status.get(r.hex()))
    r.count("  * IndexStart", show_hex=True)
    r.count("  * IndexEnd", show_hex=True)
    print("  * RSSI:", r.le(2))
    print("  * Phase:", fields.signed16(r.le(2)) * 0.25, "°")

# 2F 3E
@handler
def TEST_SWP_CMD(r):
    """""""""""""""
        [TEST_SWP_CMD]
    Link Identifer:     1 Octet
    """""""""""""""
    print("  * Link ID:", {
        '00': "NFC_SIM_SWIO1 (UICC1)",
        '01': "Mailbox (eSE)",
        '02': "NFC_SIM_SWIO2 (UICC2)",
    }.get(r.hex(), "Forbidden"))

# 4F 3E
@handler
def TEST_SWP_RSP(r):
    """""""""""""""
		[TEST_SWP_RSP]
    Status:         1 Octet     
	"""""""""""""""
    print_status(r, ('00', '05'))

# 6F 3E
@handler
def TEST_SWP_NTF(r):
    """""""""""""""
		[TEST_SWP_NTF]
    Status:         1 Octet     
    Power Mode:     1 Octet    
	"""""""""""""""
    print_status(r, ('00', '03'))
    print("  * Power Mode:", {
        '00': "No SIMVCC",
        '01': "SIMVCC = 1.8V",
        '02': "SIMVCC = 3.3V",
        '03': "SIMVCC undetermined",
    }.get(r.hex(), "RFU"))

# 2F 3F
@handler
def OPTIONAL_CMD(r):
    """""""""""""""
		[AST_UTILITY_CMD]          |        [DPC_HELPER_ACT_CMD]       |        [DPC_HELPER_CMD]           |        [SWITCH_RF_FIELD_CMD]
    Param 1:        1 Octet (0x70) |    Test ID:        1 Octet (0x04) |    Test ID:        1 Octet (0x05) |    Test ID:        1 Octet (0x32)
    Param 2:        1 Octet        |    Reserved:       1 Octet (RFU)  |    Reserved:       1 Octet (RFU)  |    Field Type:     1 Octet
    Input:          1 Octet        |    Reserved:       1 Octet (RFU)  |    Reserved:       1 Octet (RFU)  |    Reserved:       1 Octet (RFU)
	"""""""""""""""
    global TEST_ID_3F
    TEST_ID_3F = r.peek()   # selects the sub-command; not consumed here (JS: peekHex)
    if(TEST_ID_3F == '70'):
        print("  << AST_UTILITY_CMD >>  ")
        print("  * Param 1:", "Antenna Self-Test utility APIs")
        r.skip(1)

        tbl_ast_param2 = {
            '02': 'FORCE_DPC_OFF_CMD',
            '01': 'FORCE_NEW_VDDPA_CMD',
            '00': 'READ_VDDPA_CODE_CMD',
            }
        global DPC_TYPE
        DPC_TYPE = r.hex()
        print("  * Param 2:", tbl_ast_param2.get(DPC_TYPE, 'RFU'))
        r.show("  * Input")

    elif(TEST_ID_3F == "04"):
        print("  << DPC_HELPER_ACT_CMD >>  ")
        print("  * Test ID:", "ENABLE DPC HELPER")
        r.skip(3)

    elif(TEST_ID_3F == "05"):
        print("  << DPC_HELPER_CMD >>  ")
        print("  * Test ID:", "READ DPC HELPER DATA")
        r.skip(3)

    elif(TEST_ID_3F == "32"):
        print("  << SWITCH_RF_FIELD_CMD >>  ")
        print("  * Test ID:", "Switch RF Field On/Off")
        r.skip(1)

        tbl_field_type = {
            '00': 'Field Off',
            '01': 'Field On AST1',
            '02': 'Field On AST2',
            }
        print("  * Field Type:", tbl_field_type.get(r.hex(), 'RFU'))
        r.skip(1)

# 4F 3F
@handler
def OPTIONAL_RSP(r):
    """""""""""""""
		[AST_UTILITY_RSP]          |        [DPC_HELPER_ACT_RSP]       |        [DPC_HELPER_RSP]               |        [SWITCH_RF_FIELD_RSP]
    Status:             1 Octet    |    Test ID:        1 Octet (0x04) |    Status:             1 Octet        |    Status:        1 Octet
        or                         |    Reserved:       1 Octet (RFU)  |    DPC Info:           x Octet(s)     |
    VDDPA voltage code: 1 Octet    |    Reserved:       1 Octet (RFU)  |                                       |
	"""""""""""""""
    if(TEST_ID_3F == '70'):
        print("  << AST_UTILITY_RSP >>  ")
        if(DPC_TYPE == '02' or DPC_TYPE == '01'):
            print_status(r)
        elif(DPC_TYPE == '00'):
            print("  * VDDPA:", 1.5 + int(r.hex(), 16) * 0.05, "V")
        else:
            r.skip(1)

    elif(TEST_ID_3F == "04"):
        print("  << DPC_HELPER_ACT_RSP >>  ")
        print("  * Test ID:", "ENABLE DPC HELPER")
        r.skip(3)

    elif(TEST_ID_3F == "05"):
        print("  << DPC_HELPER_RSP >>  ")
        # 4F3F 3E 00 0F 36810D000000 37810C000000 37810C000000 37810C000000 36810D000000 36810D000000 36810D000000 37810C000000 36810D000000 37810C000000
        print_status(r)
        r.skip(1) # (0F) 不確定用途

        print("  * DPC Info:", r.rest())
        print("   ~  #  ~  Power  ~  VDDPA  ~  Current  ~  NCI cmd  ~")
        for i in range(r.left() // 6):
            info = r.hex(6)
            vddpa = int(info[4:6], 16) * 0.05 + 1.5
            current = int(info[0:2], 16) + (int(info[2:4], 16) & 0x0F) * 256 # 12-bit current: byte1 high nibble is flags/RFU (NXP UM)
            print("    {0:^5} {1:>6.3f} W  {2:>6.2f} V  {3:>6} mA   {4:>9}".format(i, (vddpa*current)/1000, vddpa, current, info[0:6]))

    elif(TEST_ID_3F == "32"):
        print("  << SWITCH_RF_FIELD_RSP >>  ")
        print_status(r)

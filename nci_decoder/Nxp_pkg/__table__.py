#        Nxp Table         #

import nfc_forum_2_0_pkg.__table__ as forum
from range_lookup import derive

# Only what differs from NCI 2.0 is written here: a table that is the same is taken over by
# name, and derive() adds, replaces or drops entries of the 2.0 table.

############################
#                          #
#       Global Table       #
#                          #
############################

tbl_general_status={
    '00': 'Disabled',
    '01': 'Enabled ',
}

tbl_general_status_n={
    '00': 'Enabled ',
    '01': 'Disabled',
}

# Table 129: Status Codes
tbl_status_codes = derive(forum.tbl_status_codes, {
    # Proprietary Status Codes SN2x0
    'E3':   'STATUS_PMU_TXLDO_OVERCURRENT',
    'E4':   'STATUS_EMVCO_PCD_COLLISION',
    'E5':   'STATUS_MININV_AUTOLOAD_FAIL',
    'E6':   'STATUS_TRIM_AUTOLOAD_FAIL',
    'E7':   'STATUS_GPADC_ERROR',
    'EA':   'STATUS_WDG_PAGE_CORRUPTED',
    'ED':   'STATUS_CORRUPTED_TRIM',
    'EE':   'STATUS_PROTECTED_USER_AREA_CRC_MISMATCH',
    'EF':   'STATUS_PROTECTED_MIR_USER_AREA_CRC_MISMATCH',
    'F0':   'STATUS_CUSTOMER_AREA_CRC_MISMATCH',
    'FA':   'STATUS_HIGH_TEMPERATURE_NFC_ANTENNA',
})

# Table 132: Bit Rates
tbl_bit_rates = derive(forum.tbl_bit_rates, {
    '80':   '212 Kbit/s & 424 Kbit/s', # SN2x0
}, drop=['80-FE'])

# Table 133: RF Protocols
tbl_rf_proto = derive(forum.tbl_rf_proto, {
    '80':   'MIFARE_CLASSIC', # SN2x0
}, drop=['80-FE'])

# Table 136: NFCEE Protocols / Interfaces
tbl_nfcee_proto = forum.tbl_nfcee_proto

# Table 116: NFCEE IDs
tbl_nfcee_id = derive(forum.tbl_nfcee_id, {
    # SN2x0
    '10': 'NFCEE_NDEF',
    '80': 'NFCEE_UICC1',
    '81': 'NFCEE_UICC2',
    'C0': 'NFCEE_eSE',
    'C1': 'NFCEE_eUICC Profile 1 (SEP/MEP Mode)',
    'C2': 'NFCEE_eUICC Profile 2 (MEP Mode)',
})

# Table 134: RF Interfaces
tbl_rf_if = derive(forum.tbl_rf_if, {
    '80':   'TAG-CMD', # SN2x0
    '81':   'WLC_RF', # SN2x0 WireLess Charging
    '83':   'NFCEE_DEP_RF_eSE', # SN2x0
}, drop=['80-FE'])

# Table 135: RF Interface Extensions
tbl_rf_if_exten = forum.tbl_rf_if_exten

############################
#                          #
#      NCI_Core Table      #
#                          #
############################

# Table 4: Conn ID
tbl_conn_id = forum.tbl_conn_id

# Table 5: Control Messages to Reset the NFCC  (same as table 7)
# tbl_rst_msg={
#     'name': 'Table 5: Control Messages to Reset the NFCC:',
#     '00':   'Keep Config', # Reset the NFCC and keep the NCI RF Configuration (if supported).
#     '01':   'Reset Config', # Reset the NFCC including the NCI RF Configuration.
# }
tbl_rst_trig = derive(forum.tbl_rst_trig, {
    # SN2x0
    'A0':   'An assert has triggered SN2x0 NFCC reset/reboot',
    'A1':   'An over temperature has triggered the reset of SN2x0 NFCC',
    'A3':   'The watchdog has triggered SN2x0 NFCC reset/reboot',
    'A4':   'External Clock Input has been lost and triggered a protection',
    'A5':   'RFU',
    'A6':   'Unexpected boot sequence detected (eg RSTN pulse too short)',
    'A7':   'Unexpected boot reason reported by hw',
})

# Table 6: NCI Version
tbl_nci_ver = forum.tbl_nci_ver

# Table 7: Configuration Status
tbl_cfg_status = forum.tbl_cfg_status

# Table 10: NFCC Features (Octet 1)
tbl_nfcc_feat_oct1 = forum.tbl_nfcc_feat_oct1

# Table 10: NFCC Features (Octet 2)
tbl_nfcc_feat_oct2 = forum.tbl_nfcc_feat_oct2

# Table 13: Destination Types
tbl_dest_type = forum.tbl_dest_type

# Table 15: Initial Number of Credits
tbl_init_credits = forum.tbl_init_credits

# Table 16: Destination-specific Parameters
tbl_d_spec_type = forum.tbl_d_spec_type

# Table 138: Configuration Parameter Tags
tbl_cfg_para = derive(forum.tbl_cfg_para, {
    # Ext. Tag SN2x0
    # Table 97. Core configuration parameters
    'A001': 'NFCC_DIE_ID',
    'A015': 'DEFAULT_POWER',
    'A00A': 'WAIT_FOR_STABLE_SYSCLOCK',
    'A010': 'CLKGEN',
    'A011': 'RF_CLOCK_CFG',
    'A00E': 'PMU_CFG',
    'A007': 'RSTN_CFG',
    'A08E': 'PHONE_OFF_ALLOWED',
    'A009': 'TO_BEFORE_STDBY_CFG',
    'A01D': 'Lx_DEBUG_CFG',
    'A00F': 'MW_AREA',
    'A0FB': 'HW_RESET_NTF',
    # Table 98. Poll Mode configuration
    'A064': 'EMVCo_PCD_SETTINGS',
    'A044': 'POLL_PROFILE_SEL_CFG',
    'A04D': 'MFC_KEY-0_CFG',
    'A04E': 'MFC_KEY-1_CFG',
    'A04F': 'MFC_KEY-2_CFG',
    'A050': 'MFC_KEY-3_CFG',
    'A051': 'MFC_KEY-4_CFG',
    'A052': 'MFC_KEY-5_CFG',
    'A053': 'MFC_KEY-6_CFG',
    'A054': 'MFC_KEY-7_CFG',
    'A055': 'MFC_KEY-8_CFG',
    'A056': 'MFC_KEY-9_CFG',
    'A057': 'MFC_KEY-10_CFG',
    'A058': 'MFC_KEY-11_CFG',
    'A059': 'MFC_KEY-12_CFG',
    'A05A': 'MFC_KEY-13_CFG',
    'A05B': 'MFC_KEY-14_CFG',
    'A05C': 'MFC_KEY-15_CFG',
    'A05D': 'FSDI_CFG',
    'A106': 'LPCD_FPC',
    'A148': 'RF_PATTERN_CHK',
    'A14B': 'PLL_FREQ_CHECK',
    # Table 99. Listen Mode Configuration
    'A080': 'TO_RF_OFF_CFG',
    'A062': 'SLOW_HOST_CFG',
    'A085': 'RF_MISC_SETTINGS',
    'A10E': 'GUARD_TIMEOUT_Tx2Rx',
    'A095': 'NDEF_NFCEE',
    'A110': 'NDEF_NFCEE_CFG2',
    'A10B': 'AUTONOMOUS_START_TIMEOUT',
    'A10F': 'ULPDET_CFG',
    'A096': 'NOTIFY_ALL_AID',
    'A111': 'NOTIFY_ALL_FID',
    'A086': 'RF_BITRATE_LIMIT_A_CFG',
    'A087': 'RF_BITRATE_LIMIT_B_CFG',
    'A11B': 'MERGE_SAK',
    'A136': 'AUTOMATIC_CARD_SELECTION',
    'A155': 'RSSI_CONTINUOUS_NTF',
    'A158': 'NFCLD_THRESHOLD_FIELD_DETECT',
    # Table 100. SWP configuration parameters for UICC1 interface
    'A0C0': 'SWP_BITRATE_UICC1',
    'A0CB': 'SWP_TS1_HIGHV_UICC1',
    'A0EC': 'SWP_UICC1_IF_EN_CFG',
    'A0F1': 'SWP_UICC1_SPECIAL_PWR_MODE_CFG',
    'A0D1': 'SWP_BITRATE_UICC2',
    'A0D3': 'SWP_TS1_HIGHV_UICC2',
    'A0D4': 'SWP_UICC2_IF_EN_CFG',
    'A0F8': 'SWP_UICC2_SPECIAL_PWR_MODE_CFG',
    'A0C5': 'SWP_UICC1_ACT_RSET_WAIT',
    'A11C': 'SWP_EXT_RESUME',
    # Table 101. Mailbox configuration parameters
    'A0B8': 'SE_APDU_LOGGING_EN_CFG',
    'A0ED': 'NFCEE_eSE_IF_EN_CFG',
    'A0F9': 'SE_COLD_RESET_NTF',
    'A08A': 'SE_POWER_ON_TO_WAKE_UP_GUARD_TIME',
    'A08C': 'SE_POWER_OFF_TO_SW_RESET_DELAY_TIME',
    'A08D': 'WAKE_UP_SE_TO_ACT_FRAME_DELAY_TIME',
    'A089': 'ACT_RESPONSE_GUARD_TIME',
    'A08B': 'CLT_F_TIMEOUT',
    'A082': 'CLT_A_TIMEOUT',
    'A094': 'SE_TEMP_ERROR_DELAY_TIME',
    'A084': 'VBAT_THRESHOLD_PHONE_OFF',
    # Table 102. HCI configuration parameters
    'A0EA': 'UICC1_SESSIONID',
    'A01E': 'UICC2_SESSIONID',
    'A0EB': 'eSE_SESSIONID',
    'A0EF': 'RF_PARAM_CE_UICC1',
    'A0E8': 'RF_PARAM_CE_UICC2',
    'A0F0': 'RF_PARAM_CE_eSE',
    'A11A': 'PHONEOFF_TECH_CFG',
    'A022': 'HCI pipe status of Connectivity gate for NFCEE_eSE',
    'A023': 'HCI pipe status of APDU gate for NFCEE_eSE',
    'A024': 'HCI pipe status of connectivity gate for NFCEE_UICC1',
    'A025': 'HCI pipe status of APDU gate for NFCEE_UICC1',
    'A0E9': 'HCI pipe status of connectivity gate for NFCEE_UICC2',
    'A012': 'HCI pipe status of APDU gate for NFCEE_eUICC',
    # Table 103. Mechanism to configure the RF transitions
    'A017': 'RF_CUST_PHAS E_COMPENSATI ON',
    'A068': 'RF_LPCD_CFG',
    'A149': 'RF_ADV_LPCD_CFG',
    'A034': 'RF_DLMA_CFG',
    'A10A': 'RF_DLMA_CLOCK_LESS_CEF_CFG',
    'A00B': 'RF_DPC_CFG',
    'A00D': 'RF_TRANSITION_CFG',
    'A09E': 'RX_CTRL_CFG',
    'A17E': 'ADVANCED_HYBRID_LPCD_CFG',
    'A12E': 'FDT_CFG',
    # Table 108. GPIO configuration parameters
    'A196': 'GPIO_SELECTION',
    # in SN220 RF Register Setting Guidelines
    # 2.4.2  2.7.4.2
    'A06A': 'RF_CLK_PLL_DPLL3',
    'A0A4': 'HFatt. Phase Correction',
    'A0A5': 'HF attenuator phase correction',
    # 2.7.2
    'A0AF': 'DLMA_CTRL',
    # 2.8.2.2
    'A0A7': 'RM_GLOBAL_TX_SHAPING',
    # 2.8.2.3
    'A0A8': 'RM_TECHNO_TX_SHAPING',
    # AN13076-SN220DLMA.pdf
    'A098': 'MEASURED_LMA_RSSI',
    'A0AB': 'RSSI_GAIN',
    'A0A9': 'DLMA_TX'
}, drop=[
    # '54':   '???'    SN2x0
    '01', '04-07', '0A-0F', '15-17', '1B-1F', '22-27', '2B-2E', '34-37', '3D', '3F', '51', '54',
    '56-57', '5D-5F', '63-67', '69-7F', '84', '86-9F'
])



############################
#                          #
#    RF_Management Table   #
#                          #
############################

# Table 22: RF Field Status
tbl_rf_field_status = forum.tbl_rf_field_status

#Table 49: Value Field for Mode
tbl_mode = forum.tbl_mode

# Table 51: More field values
tbl_more = forum.tbl_more

# Table 52: Qualifier-Type Field values (直接實作在code中)
"""""""""""""""
0   -   -   -   -   -   -   - : RFU
-   x   -   -   -   -   -   - : Routing is blocked for the power modes where it is not supported.
-   -   x   -   -   -   -   - : Match is allowed when the SELECT AID is shorter than the AID in this routing table entry.
-   -   -   x   -   -   -   - : Match is allowed when the SELECT AID is longer than the AID in this routing table entry.
-   -   -   -   x   x   x   x : Ref to Table 53.
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 53: Listen Mode Routing Entry Types
tbl_L_mode_routing_entry_type = forum.tbl_L_mode_routing_entry_type

# Table 54: Value Field for Technology-based Routing
"""""""""""""""
	[Table 54: Value Field for Technology-based Routing]
Route:			1 Octet
Power State:	1 Octet
Technology:		1 Octet
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 55: Value Field for Protocol-based Routing
"""""""""""""""
	[Table 55: Value Field for Protocol-based Routing]
Route:			1 Octet
Power State:	1 Octet
Protocol:		1 Octet
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 56: Value Field for AID-based Routing
"""""""""""""""
	[Table 56: Value Field for AID-based Routing]
Route:			1 Octet
Power State:	1 Octet
AID:		    1 Octet
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 57: Value Field for System Code-based Routing
"""""""""""""""
	[Table 57: Value Field for System Code-based Routing]
Route:			1 Octet
Power State:	1 Octet
SC Route List:  2n Octets
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 58: Value Field for APDU Pattern-based Routing
"""""""""""""""
	[Table 58: Value Field for APDU Pattern-based Routing]
Route:			1 Octet
Power State:	1 Octet
Reference data:	n Octet(s)
Mask:       	n Octet(s)
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 59: Value Field for Power State
tbl_pwr_state = forum.tbl_pwr_state

# Table 67: RF Discovery ID
tbl_rf_dis_id = forum.tbl_rf_dis_id

# Table 68: Specific Parameters for NFC-A Poll Mode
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
# in # RF_TECH_SPEC_PARA

# Table 69: Specific Parameters for NFC-A Listen Mode
"""""""""""""""
	[Table 69: Specific Parameters for NFC-A Listen Mode]
(Empty)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 70: Specific Parameters for NFC-B Poll Mode
"""""""""""""""
	[Table 70: Specific Parameters for NFC-B Poll Mode]
SENSB_RES Response Length: 			1 Octet
SENSB_RES Response: 				11 or 12 Octets
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 71: Specific Parameters for NFC-B Listen Mode
"""""""""""""""
	[Table 71: Specific Parameters for NFC-B Listen Mode]
SENSB_REQ Command:		1 Octet
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 72: Specific Parameters for NFC-F Poll Mode
"""""""""""""""
	[Table 72: Specific Parameters for NFC-F Poll Mode]
Bit Rate: 					1 Octet
SENSF_RES Response Length: 	1 Octet
SENSF_RES Response:			16 or 18 Octets
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 73: Specific Parameters for NFC-F Listen Mode
"""""""""""""""
	[Table 73: Specific Parameters for NFC-F Listen Mode]
Local NFCID2 Length: 	1 Octet
Local NFCID2:			0 or 8 Octet(s)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 74: Specific Parameters for NFC-V Poll Mode
"""""""""""""""
	[Table 74: Specific Parameters for NFC-V Poll Mode]
RES_FLAG: 	1 Octet
DSFID: 		1 Octet
UID:		8 Octets
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 75: Specific Parameters for NFC-ACM Poll Mode
"""""""""""""""
	[Table 75: Specific Parameters for NFC-ACM Poll Mode]
ATR_RES Response Length: 	1 Octet (n)
ATR_RES Response: 			n Octet(s)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 76: Specific Parameters for NFC-ACM Listen Mode
"""""""""""""""
	[Table 76: Specific Parameters for NFC-ACM Listen Mode]
ATR_REQ Command Length: 	1 Octet (n)
ATR_REQ Command: 			n Octet(s)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 80: Deactivation Types
tbl_deactivate_type = forum.tbl_deactivate_type

#Table 81: Deactivation Reasons
tbl_deactivate_reason = forum.tbl_deactivate_reason

# Table 85: TLV Coding for RF Discovery Request from NFCEE
tbl_nfcee_disc_req_type = forum.tbl_nfcee_disc_req_type

# Table 88: Trigger in NFCEE Action Notification
tbl_nfcee_ntf_trig = forum.tbl_nfcee_ntf_trig

# Table 91: TLV Coding for RF Communication Parameter ID
tbl_rf_commu_para_id = forum.tbl_rf_commu_para_id

# Table 130: RF Technologies
tbl_rf_tech = forum.tbl_rf_tech

# Table 131: RF Technology and Mode
# (written in full: more than half of it differs from 2.0)
tbl_rf_tech_mode={
    'name': 'Table 131: RF Technology and Mode:',
    '00':   'A_PASSIVE_POLL',
    '01':   'B_PASSIVE_POLL',
    '02':   'F_PASSIVE_POLL',
    '03':   'ACTIVE_POLL ( Not supported )',
    '06':   'V_PASSIVE_POLL',
    '71':   'SILENT_PASSIVE_POLL',
    '80':   'A_PASSIVE_LISTEN',
    '81':   'B_PASSIVE_LISTEN',
    '82':   'F_PASSIVE_LISTEN',
    '83':   'ACTIVE_LISTEN ( Not supported )',
}

# Table 137: Length Reduction Values
tbl_len_rdu_val = forum.tbl_len_rdu_val

############################
#                          #
#  NFCEE_Management Table  #
#                          #
############################

# Table 118: TLV Coding for NFCEE Discovery
tbl_tlv_type = forum.tbl_tlv_type

# Table 117: NFCEE_DISCOVER_NTF NFCEE Status (NOT the same field as tbl_nfcee_status / Table 122 below)
tbl_nfcee_disc_status = forum.tbl_nfcee_disc_status

# Table 117: NFCEE_DISCOVER_NTF NFCEE Power Supply
# (SN2x0 wording; NCI 2.0 says '00' = no control, '01' = control - to be checked against the NXP UM)
tbl_nfcee_pwr_supply={
    'name': 'Table 117: NFCEE_DISCOVER_NTF NFCEE Power Supply:',
    '00':   'NFCC control power supply for any NFCEE_UICCx',
    '01':   'NFCC control power supply for NFCEE_eSE and NFCEE_NDEF',
}

# Table 122: NFCEE_STATUS_NTF NFCEE Status (NOT the same field as tbl_nfcee_disc_status / Table 117 above)
tbl_nfcee_status = derive(forum.tbl_nfcee_status, {
    # SN2x0
    '80':   'eSE has detected a temperature error. NFCC has switched off the eSE and notifies DH that it is unresponsive.',
    '81':   'NFCC has detected an unexpected UICC power lost whereas NFC_SIM_SWIOx line was active',
    '91':   'NFCC has detected an internal eSE reboot',
    '92':   'NFCC got a timeout during eSE activation request',
    '93':   'NFCC got a timeout during eSE activation request',
    '94':   'NFCC has received an internal eSE temperature error',
    '95':   'NFCC has detected an internal eSE Mailbox Reset during an unexpected state',
    '96':   'NFCC has received an unknown message from eSE',
    '97':   'NFCC has received an unknown message from eSE',
    '98':   'NFCC has detected an issue during eSE activation',
    '99':   'NFCC has detected an issue during eSE deactivation',
    '9A':   'NFCC has received a valid activation response in an unexpected state',
    '9B':   'NFCC has received a valid deactivation response in an unexpected state',
}, drop=['80-FF'])

############################
#                          #
#    Prop.  SN2x0 Table    #
#                          #
############################
# p.87
tbl_in_clk_freq={
    '01': '19.2 MHz',
    '02': '24 MHz',
    '03': '26 MHz',
    '04': '38.4 MHz',
    '06': '32 MHz',
    '07': 'HFO',
    '08': 'XTAL 27.12 MHz',
    '09': 'Not applicable',
    '0A': '48 MHz',
}

# Table 1
tbl_rf_trans_id={
    # BOOT
    '10': 'RF_CLIF_CFG_BOOT',
    # IDLE_RX
    '11': 'RF_CLIF_CFG_IDLE_RX',
    # IDLE_TX
    '12': 'RF_CLIF_CFG_IDLE_TX',
    # RM_TX
    '20': 'RF_RM_TX',
    '22': 'RF_RM_TX_A106',
    '23': 'RF_RM_TX_A212',
    '24': 'RF_RM_TX_A424',
    '25': 'RF_RM_TX_A848',
    # RM_RX
    '40': 'RF_RM_RX',
    '41': 'RF_RM_RX_TECHNO_A',
    '42': 'RF_RM_RX_A106',
    '43': 'RF_RM_RX_A212',
    '44': 'RF_RM_RX_A424',
    '45': 'RF_RM_RX_A848',
    '46': 'RF_RM_RX_TECHNO_B',
    '47': 'RF_RM_RX_B106',
    '48': 'RF_RM_RX_B212',
    '49': 'RF_RM_RX_B424',
    '4A': 'RF_RM_RX_B848',
    '4B': 'RF_RM_RX_TECHNO_F',
    '4C': 'RF_RM_RX_F424',
    '4D': 'RF_RM_RX_F848',
    '4E': 'RF_RM_RX_TECHNO_V',
    '4F': 'RF_RM_RX_V26',
    '50': 'RF_RM_RX_V53',
    '51': 'RF_RM_RX_A106_MFC',
    # CM_TX
    '60': 'RF_CM_TX',
    '61': 'RF_CM_TX_TECHNO_A',
    '62': 'RF_CM_TX_A106',
    '63': 'RF_CM_TX_A212',
    '64': 'RF_CM_TX_A424',
    '65': 'RF_CM_TX_A848',
    '66': 'RF_CM_TX_TECHNO_B',
    '67': 'RF_CM_TX_B106',
    '68': 'RF_CM_TX_B212',
    '69': 'RF_CM_TX_B424',
    '6A': 'RF_CM_TX_B848',
    '6B': 'RF_CM_TX_TECHNO_F',
    # CM_RX
    '80': 'RF_CM_RX',
    '82': 'RF_CM_RX_A106',
    '83': 'RF_CM_RX_A212',
    '84': 'RF_CM_RX_A424',
    '85': 'RF_CM_RX_A848',
    '87': 'RF_CM_RX_B106',
    '88': 'RF_CM_RX_B212',
    '89': 'RF_CM_RX_B424',
    '8A': 'RF_CM_RX_B848',
    '8C': 'RF_CM_RX_F212',
    '8D': 'RF_CM_RX_F424',
    # CM_TXRX
    '90': 'RF_CM_TXRX',
    '91': 'RF_CM_TXRX_A106',
    '92': 'RF_CM_TXRX_A212',
    '93': 'RF_CM_TXRX_A424',
    '94': 'RF_CM_TXRX_A848',
    '95': 'RF_CM_TXRX_B106',
    '96': 'RF_CM_TXRX_B212',
    '97': 'RF_CM_TXRX_B424',
    '98': 'RF_CM_TXRX_B848',
    '99': 'RF_CM_TXRX_F212',
    '9A': 'RF_CM_TXRX_F424',
    # RF_CM_TXRX_TECHNO_X
    '9B': 'RF_CM_TXRX_TECHNO_A',
    '9C': 'RF_CM_TXRX_TECHNO_B',
    '9D': 'RF_CM_TXRX_TECHNO_F',
}

# Table 3
tbl_register={
    '32': 'CLIF_TX_UNDERSHOOT_CONFIG_REG',
    '3A': 'CLIF_GCM_CONFIG2_REG',
    '40': 'CLIF_DGRM_RSSI_REG',
    '4C': 'CLIF_ANACTRL_TX_CONFIG_REG',
    '4E': 'CLIF_ANACTRL_TX1_GSN_REG',
    '4F': 'CLIF_ANACTRL_TX2_GSN_REG',
    '50': 'CLIF_ANACTRL_TX_GSP_REG',
    '82': 'CLIF_SIGPRO_CM_FILT128A_REG',
    '95': 'CLIF_SS_TX1_CMCFG_REG',
    '97': 'CLIF_SS_TX2_CMCFG_REG',
    'AB': 'CLIF_SS_TX_SCALE_CFG_REG',
}
import nfc_forum_2_0_pkg.__table__ as forum
from range_lookup import derive

# Only what differs from NCI 2.0 is written here, see Nxp_pkg/__table__.py. An entry of 2.0 is
# dropped and written again where a new entry stands before it, to keep the order of the spec.

############################
#                          #
#       Global Table       #
#                          #
############################

# Table 140: Status Codes
tbl_status_codes = derive(forum.tbl_status_codes, {
    'name': 'Table 140: Status Codes:',
})

# Table 143: Bit Rates
tbl_bit_rates = derive(forum.tbl_bit_rates, {
    'name': 'Table 143: Bit Rates:',
})

# Table 144: RF Protocols
tbl_rf_proto = derive(forum.tbl_rf_proto, {
    'name': 'Table 144: RF Protocols:',
    '01':   'T1T (Deprecated)', # new
    '08':   'WLC', # new
    '80-FE':'For proprietary use',
}, drop=['80-FE'])

# Table 147: NFCEE Protocols / Interfaces
tbl_nfcee_proto = derive(forum.tbl_nfcee_proto, {
    'name': 'Table 147: NFCEE Protocols / Interfaces:',
})

# Table 126: NFCEE IDs
tbl_nfcee_id = derive(forum.tbl_nfcee_id, {
    'name': 'Table 126: NFCEE IDs:',
    '02-0F':'Reserved for further static IDs',
    '10-7F':'NFCEE',
    '80-FE':'HCI-NFCEE',
    'FF':   'RFU',
})

# Table 145: RF Interfaces
tbl_rf_if = derive(forum.tbl_rf_if, {
    'name': 'Table 145: RF Interfaces:',
    '07':   'WLC-P Autonomous', # new
    '80-FE':'For proprietary use',
}, drop=['80-FE'])

# Table 146: RF Interface Extensions
tbl_rf_if_exten = derive(forum.tbl_rf_if_exten, {
    'name': 'Table 146: RF Interface Extensions:',
    '02':   'WLC-P Non-Autonomous RF Interface Extension', # new
    '03':   'WLC-P Semi-Autonomous RF Interface Extension', # new
})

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
tbl_rst_trig = forum.tbl_rst_trig

# Table 6: NCI Version
tbl_nci_ver = derive(forum.tbl_nci_ver, {  # 用不太到的 tbl
    '21':   '2.1', # new
    '22':   '2.2', # new
    '23':   '2.3', # new
})

# Table 7: Configuration Status
tbl_cfg_status = forum.tbl_cfg_status

# Table 10: NFCC Features (Octet 1)
tbl_nfcc_feat_oct1 = forum.tbl_nfcc_feat_oct1

# Table 10: NFCC Features (Octet 2)
tbl_nfcc_feat_oct2 = derive(forum.tbl_nfcc_feat_oct2, {
    2:  'Switched On Substates',
})

# Table 13: Destination Types
tbl_dest_type = forum.tbl_dest_type

# Table 15: Initial Number of Credits
tbl_init_credits = forum.tbl_init_credits

# Table 16: Destination-specific Parameters
tbl_d_spec_type = derive(forum.tbl_d_spec_type, {
    '01':   'NFCEE ID + NFCEE Interface / Protocol value',
})

# Table 149: Configuration Parameter Tags
tbl_cfg_para = derive(forum.tbl_cfg_para, {
    'name': 'Table 149: Configuration Parameter Tags:',
    # POLL WLC-P–WLC Parameters (new)
    '69':   'WLC-P_CAP_POWER_CLASS',
    '6A':   'TOT_POWER_STEPS',
    '6B':   'WLC_AUTO_CAPABILITIES',
    '6C-7F':'RFU',
    # Other Parameters
    '80':   'RF_FIELD_INFO',
    '81':   'RF_NFCEE_ACTION',
    '82':   'NFCDEP_OP',
    '83':   'LLCP_VERSION',
    '84':   'RFU',
    '85':   'NFCC_CONFIG_CONTROL',
    '86':   'RF_WLC_STATUS_CONFIG', # new
    '87-9F':'RFU',
    # Reserved for Proprietary Use
    'A0-FE':'Reserved',
    # Reserved for Extension
    'FF':   'RFU',
}, drop=['69-7F', '80', '81', '82', '83', '84', '85', '86-9F', 'A0-FE', 'FF'])



############################
#                          #
#    RF_Management Table   #
#                          #
############################

# Table 22: RF Field Status
tbl_rf_field_status = forum.tbl_rf_field_status

#Table 51: Value Field for Mode
tbl_mode = derive(forum.tbl_mode, {
    'name': 'Table 51: Value Field for Mode:',
})

# Table 53: More field values
tbl_more = derive(forum.tbl_more, {
    'name': 'Table 53: More field values:',
})

# Table 54: Qualifier-Type Field values (直接實作在code中)
"""""""""""""""
0   -   -   -   -   -   -   - : RFU
-   x   -   -   -   -   -   - : Routing is blocked for the power modes where it is not supported.
-   -   x   -   -   -   -   - : Match is allowed when the SELECT AID is shorter than the AID in this routing table entry.
-   -   -   x   -   -   -   - : Match is allowed when the SELECT AID is longer than the AID in this routing table entry.
-   -   -   -   x   x   x   x : Ref to Table 55.
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 55: Listen Mode Routing Entry Types
# (written in full: the table numbers in the comments differ from 2.0)
tbl_L_mode_routing_entry_type={
    'name': 'Table 55: Listen Mode Routing Entry Types:',
    '0':    'Technology-based routing entry', # ref to Table 56
    '1':    'Protocol-based routing entry', # ref to Table 57
    '2':    'AID-based routing entry', # ref to Table 58
    '3':    'System Code-based routing entry', # ref to Table 59
    '4':    'APDU Pattern-based routing entry', # ref to Table 60
}

# Table 56: Technology-based Routing Field Values
"""""""""""""""
	[Table 56: Technology-based Routing Field Values]
Route:			1 Octet
Power State:	1 Octet
Technology:		1 Octet
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 57: Protocol-based Routing Field Values
"""""""""""""""
	[Table 57: Protocol-based Routing Field Values]
Route:			1 Octet
Power State:	1 Octet
Protocol:		1 Octet
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 58: AID-based Routing Field Values
"""""""""""""""
	[# Table 58: AID-based Routing Field Values]
Route:			1 Octet
Power State:	1 Octet
AID:		    1 Octet
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 59: System Code-based Routing Field Values
"""""""""""""""
	[Table 59: System Code-based Routing Field Values]
Route:			1 Octet
Power State:	1 Octet
SC Route List:  2n Octets
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 60: APDU Pattern-based Routing Field Values
"""""""""""""""
	[Table 60: APDU Pattern-based Routing Field Values]
Route:			1 Octet
Power State:	1 Octet
Reference data:	n Octet(s)
Mask:       	n Octet(s)
"""""""""""""""
# in # RF_SET_LISTEN_MODE_ROUTING_CMD

# Table 61: Power State Field Values
tbl_pwr_state = derive(forum.tbl_pwr_state, {
    'name': 'Table 61: Power State Field Values:',
    # 7:  "RFU",
    # 6:  "RFU",
    5:   "Switched On Sub-State 3",   # 1: Apply, 0: Not apply
    4:   "Switched On Sub-State 2",   # 1: Apply, 0: Not apply
    3:   "Switched On Sub-State 1",   # 1: Apply, 0: Not apply
    1:   "Switched Off State",        # 1: Apply, 0: Not apply
    0:   "Switched On State",         # 1: Apply, 0: Not apply
})

# Table 69: RF Discovery ID
tbl_rf_dis_id = derive(forum.tbl_rf_dis_id, {
    'name': 'Table 69: RF Discovery ID: ',
    '01-FE':'Dynamically assigned by the NFCC',
    'FF':   'RFU',
}, drop=['01-FF', 'FF'])

# Table 70: Specific Parameters for NFC-A Poll Mode
"""""""""""""""
	[Table 70: Specific Parameters for NFC-A Poll Mode]
SENS_RES Response: 			2 Octets
NFCID1 Length: 				1 Octet
NFCID1: 					4, 7, or 10 Octets
SEL_RES Response Length:	1 Octet
SEL_RES Response: 			0 or 1 Octet
HRx Length: 				1 Octet
HRx: 						0 or 2 Octet(s)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 71: Specific Parameters for NFC-A Listen Mode
"""""""""""""""
	[Table 71: Specific Parameters for NFC-A Listen Mode]
(Empty)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 72: Specific Parameters for NFC-B Poll Mode
"""""""""""""""
	[Table 72: Specific Parameters for NFC-B Poll Mode]
SENSB_RES Response Length: 			1 Octet
SENSB_RES Response: 				11 or 12 Octets
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 73: Specific Parameters for NFC-B Listen Mode
"""""""""""""""
	[Table 73: Specific Parameters for NFC-B Listen Mode]
SENSB_REQ Command:		1 Octet
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 74: Specific Parameters for NFC-F Poll Mode
"""""""""""""""
	[Table 74: Specific Parameters for NFC-F Poll Mode]
Bit Rate: 					1 Octet
SENSF_RES Response Length: 	1 Octet
SENSF_RES Response:			16 or 18 Octets
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 75: Specific Parameters for NFC-F Listen Mode
"""""""""""""""
	[Table 75: Specific Parameters for NFC-F Listen Mode]
Local NFCID2 Length: 	1 Octet
Local NFCID2:			0 or 8 Octet(s)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 76: Specific Parameters for NFC-V Poll Mode
"""""""""""""""
	[Table 76: Specific Parameters for NFC-V Poll Mode]
RES_FLAG: 	1 Octet
DSFID: 		1 Octet
UID:		8 Octets
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 77: Specific Parameters for NFC-ACM Poll Mode
"""""""""""""""
	[Table 77: Specific Parameters for NFC-ACM Poll Mode]
ATR_RES Response Length: 	1 Octet (n)
ATR_RES Response: 			n Octet(s)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 78: Specific Parameters for NFC-ACM Listen Mode
"""""""""""""""
	[Table 78: Specific Parameters for NFC-ACM Listen Mode]
ATR_REQ Command Length: 	1 Octet (n)
ATR_REQ Command: 			n Octet(s)
"""""""""""""""
# in # RF_TECH_SPEC_PARA

# Table 82: Deactivation Types
tbl_deactivate_type = derive(forum.tbl_deactivate_type, {
    'name': 'Table 82: Deactivation Types:',
})

#Table 83: Deactivation Reasons
tbl_deactivate_reason = derive(forum.tbl_deactivate_reason, {
    'name': 'Table 83: Deactivation Reasons:',
    '05':   'RF_REMOTE_ENDPOINT_REMOVED',
    '06':   'RF_TIMEOUT_EXCEPTION',
    '07':   'RF_PROTOCOL_EXCEPTION',
    '08':   'RF_FO_DETECTED',
    '05-FF':'RFU',
}, drop=['05-FF'])

# Table 85: TLV Coding for RF Discovery Request from NFCEE
tbl_nfcee_disc_req_type = derive(forum.tbl_nfcee_disc_req_type, {
    '00':   'Added',
    '01':   'Removed',
})

# Table 88: Trigger in NFCEE Action Notification
tbl_nfcee_ntf_trig = derive(forum.tbl_nfcee_ntf_trig, {
    '01':   'Protocol-based route selection process (ref to Table 144)',
    '02':   'Technology-based route selection process (ref to Table 141)',
    '03':   'System Code-based route selection process',
    '04':   'TAPDU Pattern-based route selection process (as defined in Table 60)',
    '05':   'Forced NFCEE Routing is used (See Table 141)',
})

# Table 93: TLV Coding for RF Communication Parameter ID
tbl_rf_commu_para_id = derive(forum.tbl_rf_commu_para_id, {
    'name': 'Table 93: TLV Coding for RF Communication Parameter ID:',
    '00':   'RF Technology and Mode (coded as defined in Table 142)',
    '01':   'Transmit Bit Rate (coded as defined in Table 143)',
    '02':   'Receive Bit Rate (coded as defined in Table 143)',
    '03':   'NFC-B Data Exchange Configuration (coded as defined in Table 94)',
})

# Table 121: TLV Coding for WLC Poll Parameter ID
tbl_wlc_poll_tlv={ # new
    'name': 'Table 121: TLV Coding for WLC Poll Parameter ID',
    '00':   'P_TX',
    '01':   'CUR_POWER_STEP',
    '02':   'NEXT_MIN_STEP_INC',
    '03':   'NEXT_MIN_STEP_DEC',
    '04-7F':'RFU',
    '80-FF':'Proprietary',
}

# Table 123: TLV Coding for WPT_START_CMD Parameter ID
tbl_wpt_start_cmd_tlv={ # new
    'name': 'Table 123: TLV Coding for WPT_START_CMD Parameter ID',
    '00':   'POWER_ADJ_REQ',
    '01':   'WPT_TIME_INT',
    '02-7F':'RFU',
    '80-FF':'Proprietary',
}

# Table 141: RF Technologies
tbl_rf_tech = derive(forum.tbl_rf_tech, {
    'name': 'Table 141: RF Technologies:',
})

# Table 142: RF Technology and Mode
tbl_rf_tech_mode = derive(forum.tbl_rf_tech_mode, {
    'name': 'Table 142: RF Technology and Mode:',
})

# Table 148: Length Reduction Values
tbl_len_rdu_val = derive(forum.tbl_len_rdu_val, {
    'name': 'Table 148: Length Reduction Value',
})

############################
#                          #
#  NFCEE_Management Table  #
#                          #
############################

# Table 128: TLV Coding for NFCEE Discovery
tbl_tlv_type = derive(forum.tbl_tlv_type, {
    'name': 'Table 128: TLV Coding for NFCEE Discovery:',
    '00':   'Hardware / Registration Identification (len = n)',
    '01':   'ATR Bytes (len = n)',
    '02':   'T3T Command Set Interface Supplementary Information (len = 9~169)',
    '03':   'Host ID in the HCI Network (len = 1)',
    '04':   'Support NDEF storage (len = 6)',
})

# Table 129: Value Field for T3T Command Set Interface Supplementary Information
"""""""""""""""
	[Table 129: Value Field for T3T Command Set Interface Supplementary Information]
PMm: 	                8 Octets
Number of Entries:      1 Octet
System Code [n]:        2 Octets
Idm [n]: 			    8 Octets
"""""""""""""""

# Table 117: NFCEE_DISCOVER_NTF NFCEE Status (NOT the same field as tbl_nfcee_status / Table 132 below)
tbl_nfcee_disc_status = forum.tbl_nfcee_disc_status

# Table 132: NFCEE_STATUS_NTF NFCEE Status (NOT the same field as tbl_nfcee_disc_status / Table 117 above)
tbl_nfcee_status = derive(forum.tbl_nfcee_status, {
    'name': 'Table 132: NFCEE_STATUS_NTF NFCEE Status:',
})
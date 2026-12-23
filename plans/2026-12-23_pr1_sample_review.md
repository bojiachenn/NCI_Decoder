# PR 1 樣本：新舊寫法對照

- 新引擎：`nci_decoder/fields.py`（55 行程式碼）
- 五個樣本的輸出都和原版逐字相同（約 210 萬個封包）
- 說明註解與 docstring 全部保留

## 1. 簡單指令：`RF_DEACTIVATE_NTF`

**10 → 4 行**。一個欄位一行。讀取、查表、印出和前進都由 `r.enum` 處理。

新：

```python
@handler
def RF_DEACTIVATE_NTF(r):
    """""""""""""""
        [RF_DEACTIVATE_NTF]
    Deactivation Type:        1 Octet
    Deactivation Reason:    1 Octet
    """""""""""""""
    r.enum("  * Deactivation Type", "tbl_deactivate_type")
    r.enum("  * Deactivation Reason", "tbl_deactivate_reason")
```

<details><summary>舊</summary>

```python
def RF_DEACTIVATE_NTF(raw, vendor="None", model="None"):
    """""""""""""""
        [RF_DEACTIVATE_NTF]
    Deactivation Type:        1 Octet
    Deactivation Reason:    1 Octet
    """""""""""""""
    NFC_table = pkg_import.tbl_import(vendor, model)
    p_payload = 0
    
    deactivate_type = raw[p_payload:(p_payload+2*1)]    
    print("  * Deactivation Type: "+lookup(NFC_table.tbl_deactivate_type, deactivate_type), "("+deactivate_type+")")
    p_payload = p_payload + 2*1

    deactivate_reason = raw[p_payload:(p_payload+2*1)]    
    print("  * Deactivation Reason: "+lookup(NFC_table.tbl_deactivate_reason, deactivate_reason), "("+deactivate_reason+")")
    p_payload = p_payload + 2*1
    return p_payload
```

</details>

## 2. 有條件分支：`CORE_CONN_CREATE_CMD`

**42 → 18 行**。`r.items` 印每一組的標題並重複執行；條件分支維持一般 Python。

新：

```python
@handler
def CORE_CONN_CREATE_CMD(r):
    """""""""""""""
        [CORE_CONN_CREATE_CMD]
    Destination Type:                             1 Octet
    Number of Destination-specific Parameters:     1 Octet (n)
    Destination-specific Parameter [0..n]:         m+2 Octets
    ﹂    Type:                                    ﹂    1 Octet
    ﹂    Len:                                     ﹂    1 Octet (m)
    ﹂    Val:                                    ﹂    m Octet(s)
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
```

<details><summary>舊</summary>

```python
def CORE_CONN_CREATE_CMD(raw, vendor="None", model="None"):
    """""""""""""""
        [CORE_CONN_CREATE_CMD]
    Destination Type:                             1 Octet
    Number of Destination-specific Parameters:     1 Octet (n)
    Destination-specific Parameter [0..n]:         m+2 Octets
    ﹂    Type:                                    ﹂    1 Octet
    ﹂    Len:                                     ﹂    1 Octet (m)
    ﹂    Val:                                    ﹂    m Octet(s)
    """""""""""""""
    NFC_table = pkg_import.tbl_import(vendor, model)
    p_payload = 0

    d_type = raw[p_payload:(p_payload+2*1)]    
    print("  * Destination Type: "+lookup(NFC_table.tbl_dest_type, d_type)+" ("+d_type+")")
    p_payload = p_payload + 2*1

    num_of_parameter = raw[p_payload:(p_payload+2*1)]
    n = int(num_of_parameter, 16)
    print("  * Number of Destination-specific Params:", n)
    p_payload = p_payload + 2*1
    
    for i in range(n):
        print()
        print("   ~ [Dest-spec Parameter_"+str(i)+"] ~  ")
        ds_type = raw[p_payload:(p_payload+2*1)]    
        print("    * Type: "+lookup(NFC_table.tbl_d_spec_type, ds_type), "("+ds_type+")")
        p_payload = p_payload + 2*1
        
        ds_len = raw[p_payload:(p_payload+2*1)]
        m = int(ds_len, 16)
        print("    * Len:", m)
        p_payload = p_payload + 2*1
        
        ds_val = raw[p_payload:(p_payload+2*m)]
        print("    * Val: "+ds_val)
        # RF Discovery ID(Table 67) + RF Protocol(Table 133)
        if(ds_type == "00"):
            type_val_octet0 = ds_val[0:2]
            print("      * RF Discovery ID: "+lookup(NFC_table.tbl_rf_dis_id, type_val_octet0), "("+type_val_octet0+")")
            
            type_val_octet1=ds_val[2:4]
            print("      * RF Protocol: "+lookup(NFC_table.tbl_rf_proto, type_val_octet1), "("+type_val_octet1+")")            
        
        # NFCEE ID(Table 116) + NFCEE Interface Protocol(Table 136)
        elif(ds_type == "01"):
            type_val_octet0 = ds_val[0:2]
            nfcee_id_text = lookup(NFC_table.tbl_nfcee_id, type_val_octet0)
            if(nfcee_id_text.startswith("(") and nfcee_id_text.endswith(")")):
                nfcee_id_text = nfcee_id_text[1:-1]
            print("      * NFCEE ID: "+nfcee_id_text, "("+type_val_octet0+")")
            
            type_val_octet1 = ds_val[2:4]
            print("      * NFCEE Interface Protocol: "+lookup(NFC_table.tbl_nfcee_proto, type_val_octet1), "("+type_val_octet1+")")
        
        else:
            if(int(ds_type, 16) >= 0xA0):
                print("      ~ Type "+ds_type+": For proprietary use")
            else:
                print("      ~ Type "+ds_type+": RFU")
        p_payload = p_payload + 2*m
        
    return p_payload
```

</details>

## 3. HDLL：`DL_OK`

**63 → 43 行**。多收 `len` 和 `pre_op` 兩個參數。`r.skip` 只前進、不檢查長度，和原本相同。

新：

```python
@handler
def DL_OK(r, len, pre_op):
    print("  * HDLL RSP: DL_STATUS_OK")
    if(pre_op == 'F1'):
        r.show("  * HW version")
        r.show("  * ROM code")
        r.show("  * Model ID")
        r.show("  * FW version", 2)
        r.show("  * Internal FW build revision", 4)
        r.show("  * Chip version", 2)
        r.show("  * Chip Life Cycle", 2)
        r.show("  * Certificate version", 2)

    elif(pre_op == 'F2'):
        tbl_ssta = {'00': 'closed', '01': 'open', '02': 'locked'}
        ssta = r.peek()   # Session State is not bounds-checked (JS: peekHex)
        print("  * Session State:", tbl_ssta.get(ssta, "RFU ("+ssta+")"))
        r.skip(3)

    elif(pre_op == 'F4'):
        r.skip(3)
        r.show("  * DIEID", 16)

    elif(pre_op == 'E0'):
        data_num = int(r.hex(), 16)
        code_num = int(r.hex(), 16)
        r.skip(1)
        crc_status = r.hex(4)   # 4 octets, little-endian: octet 3 = sections 1..8
        crc_status = [crc_status[i:i+2] for i in (6, 4, 2, 0)]
        print("  * CRC check for sections  1 to  8:", crc_status[0])
        print("  *                         9 to 16:", crc_status[1])
        print("  *                        17 to 24:", crc_status[2])
        print("  *                        25 to 32:", crc_status[3])
        crc_ok = "".join(bits(octet) for octet in crc_status)
        data = r.hex(4*28) # up to 28 Data sections
        code = r.hex(4*4)

        def section(crcs, i, bit):
            status = {'1': 'OK', '0': 'KO'}.get(crc_ok[bit:bit+1], "")
            return "{0:>2} ({1})".format(status, "".join(crcs[8*i+k:8*i+k+2] for k in (6, 4, 2, 0)))

        print("  * Flash integrity:")
        print("         Data: {0:>2}               Code: {1:>2}".format(data_num, code_num))
        for i in range(min(max(data_num, code_num), 28)):
            line = "    {0:>2}   {1:13}".format(i+1, section(data, i, i) if i < data_num else "") # code section only
            print(line + ("          "+section(code, i, i+28) if i < code_num else ""))
    else:
        r.skip(3)
```

<details><summary>舊</summary>

```python
def DL_OK(len, raw, pre_op):
    p_payload = 0
    print("  * HDLL RSP: DL_STATUS_OK")
    if(pre_op == 'F1'):
        print("  * HW version:", raw[p_payload:(p_payload+2*1)])
        p_payload = p_payload + 2*1
        print("  * ROM code:", raw[p_payload:(p_payload+2*1)])
        p_payload = p_payload + 2*1
        print("  * Model ID:", raw[p_payload:(p_payload+2*1)])
        p_payload = p_payload + 2*1
        print("  * FW version:", raw[p_payload:(p_payload+2*2)])
        p_payload = p_payload + 2*2
        print("  * Internal FW build revision:", raw[p_payload:(p_payload+2*4)])
        p_payload = p_payload + 2*4
        print("  * Chip version:", raw[p_payload:(p_payload+2*2)])
        p_payload = p_payload + 2*2
        print("  * Chip Life Cycle:", raw[p_payload:(p_payload+2*2)])
        p_payload = p_payload + 2*2
        print("  * Certificate version:", raw[p_payload:(p_payload+2*2)])
        p_payload = p_payload + 2*2

    elif(pre_op == 'F2'):
        tbl_ssta = {'00': 'closed', '01': 'open', '02': 'locked'}
        ssta = peek(raw, p_payload)   # Session State is not bounds-checked (JS: peekHex)
        print("  * Session State:", tbl_ssta.get(ssta, "RFU ("+ssta+")"))
        p_payload = p_payload + 2*3

    elif(pre_op == 'F4'):
        p_payload = p_payload + 2*3
        print("  * DIEID:", raw[p_payload:(p_payload+2*16)])
        p_payload = p_payload + 2*16
        
    elif(pre_op == 'E0'):
        data_num = int(raw[p_payload:(p_payload+2*1)], 16)
        p_payload = p_payload + 2*1
        code_num = int(raw[p_payload:(p_payload+2*1)], 16)
        p_payload = p_payload + 2*2
        crc_status = raw[p_payload:(p_payload+2*4)]   # 4 octets, little-endian: octet 3 = sections 1..8
        check_1to8 = crc_status[6:8]
        print("  * CRC check for sections  1 to  8:", check_1to8)
        check_9to16 = crc_status[4:6]
        print("  *                         9 to 16:", check_9to16)
        check_17to24 = crc_status[2:4]
        print("  *                        17 to 24:", check_17to24)
        check_25to32 = crc_status[0:2]
        print("  *                        25 to 32:", check_25to32)
        crc_check_status = bin(int(check_1to8, 16))[2::].zfill(8) + bin(int(check_9to16, 16))[2::].zfill(8) + bin(int(check_17to24, 16))[2::].zfill(8) + bin(int(check_25to32, 16))[2::].zfill(8)
        p_payload = p_payload + 2*4
        data = raw[p_payload:(p_payload+2*4*28)] # up to 28 Data sections
        p_payload = p_payload + 2*4*28
        code = raw[p_payload:(p_payload+2*4*4)]
        p_payload = p_payload + 2*4*4
        tbl_status = {'1': 'OK', '0': 'KO'}
        print("  * Flash integrity:")
        print("         Data: {0:>2}               Code: {1:>2}".format(data_num, code_num))
        for i in range(min(max(data_num, code_num), 28)):
            if(i < data_num and i < code_num):
                print("    {0:>2}   {1:>2} {2}          {3:>2} {4}".format(i+1, tbl_status.get(crc_check_status[i:i+1], ""), "(" + data[8*i+6:8*i+8] + data[8*i+4:8*i+6] + data[8*i+2:8*i+4] + data[8*i+0:8*i+2] + ")", 
                                                                     tbl_status.get(crc_check_status[i+28:i+29], ""), "(" + code[8*i+6:8*i+8] + code[8*i+4:8*i+6] + code[8*i+2:8*i+4] + code[8*i+0:8*i+2] + ")"))
            elif(i < data_num):
                print("    {0:>2}   {1:>2} {2}".format(i+1, tbl_status.get(crc_check_status[i:i+1], ""), "(" + data[8*i+6:8*i+8] + data[8*i+4:8*i+6] + data[8*i+2:8*i+4] + data[8*i+0:8*i+2] + ")"))
            else: # code section only
                print("    {0:>2}   {1:13}          {2:>2} {3}".format(i+1, "", tbl_status.get(crc_check_status[i+28:i+29], ""), "(" + code[8*i+6:8*i+8] + code[8*i+4:8*i+6] + code[8*i+2:8*i+4] + code[8*i+0:8*i+2] + ")"))
    else:
        p_payload = p_payload + 2*3
        # empty
    return p_payload
```

</details>

## 4. 大函式：`L2_DEBUG_NTF`

**186 → 125 行（其中 56 行是查表資料，沒有變）**。依觸發類型解析的部分拆成 `CMA_EXTRA_DATA`。查表資料下面省略。

新：

```python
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
    # ……六張查表，內容不變……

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
```

<details><summary>舊</summary>

```python
def L2_DEBUG_NTF(raw):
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
    # ……六張查表，內容不變……

    p_payload = 0

    tag_len = raw[p_payload:(p_payload+2*1)]   # one octet: high nibble = Tag, low nibble = Length (JS reads it as one byte)
    tag = tag_len[0:1]
    print("  * Tag:", tbl_tag.get(tag, 'RFU'))
    length = int(tag_len[1:2], 16)
    p_payload = p_payload + 2*1
    
    major_time = read_le(raw, p_payload, 2)
    p_payload = p_payload + 2*2
    minor_time = read_le(raw, p_payload, 2)
    p_payload = p_payload + 2*2
    print("  * Time:", major_time, "ms", minor_time, "µs")

    if(tag == '1'): # L2 event
        if(length == 7 or length == 8): # non-TX event
            rssi = raw[p_payload:(p_payload+2*2)]
            p_payload = p_payload + 2*2
            print("  * RSSI:", rssi, "(MSB)")

        elif(length == 9 or length == 10): # TX event
            dlma = raw[p_payload:(p_payload+2*4)]
            p_payload = p_payload + 2*4
            print("  * DLMA:", dlma, "(LSB)")

        clif_state = raw[p_payload:(p_payload+2*1)]
        print("  * CLIF State:", clif_state)
        print("    * Tech & Mode:", tbl_tech_mode.get(clif_state[0:1], 'RFU'))
        p_payload = p_payload + 2*1

        if(clif_state[0:1] != '0' and clif_state[0:1] != '3'):
            if(clif_state[0:1] == '1' or clif_state[0:1] == '2' or clif_state[0:1] == '8' or clif_state[0:1] == '9' or clif_state[0:1] == 'A'):
                print("    * Trigger Type:", tbl_TTC_1.get(clif_state[1:2], 'RFU'))
            elif(clif_state[0:1] == 'F'):
                print("    * Trigger Type:", tbl_TTC_2.get(clif_state[1:2], 'RFU'))

        if(length == 8 or length == 10):
            print("  * Extra data info:", raw[p_payload:(p_payload+2*1)])
            p_payload = p_payload + 2*1

    elif(tag == '2'): # FELICA CMD
        rssi = raw[p_payload:(p_payload+2*2)]
        p_payload = p_payload + 2*2
        print("  * RSSI:", rssi, "(MSB)")

        f_cmd = raw[p_payload:(p_payload+2*1)]
        p_payload = p_payload + 2*1
        print("  * FeliCa CMD:", f_cmd)
        
        if(length == 8):
            print("  * Extra data info:", raw[p_payload:(p_payload+2*1)])
            p_payload = p_payload + 2*1

    elif(tag == '3'): # FELICA SYSTEM CODE
        f_cmd = raw[p_payload:(p_payload+2*2)]
        p_payload = p_payload + 2*2
        print("  * FeliCa CMD:", f_cmd)

    elif(tag == '4'): # FELICA RSP
        dlma = raw[p_payload:(p_payload+2*4)]
        p_payload = p_payload + 2*4
        print("  * DLMA:", dlma, "(LSB)")

        f_rsp = raw[p_payload:(p_payload+2*1)]
        p_payload = p_payload + 2*1
        print("  * FeliCa RSP:", f_rsp)

        rsp_flag = raw[p_payload:(p_payload+2*2)]
        p_payload = p_payload + 2*2
        print("  * RSP status flag:", rsp_flag)

        if(length == 12):
            print("  * Extra data info:", raw[p_payload:(p_payload+2*1)])
            p_payload = p_payload + 2*1

    elif(tag == '5'): # MISC
        misc_event = raw[p_payload:(p_payload+2*1)]
        p_payload = p_payload + 2*1
        print("  * Misc Event trig:", tbl_misc_event.get(misc_event, 'RFU'))

        if(length == 6):
            print("  * Extra data info:", raw[p_payload:(p_payload+2*1)])
            p_payload = p_payload + 2*1
            
    elif(tag == 'A'): # CMA
        trig_type = raw[p_payload:(p_payload+2*1)]
        p_payload = p_payload + 2*1
        print("  * Trig type:", tbl_TT_cma.get(trig_type, 'RFU'))

        if(length > 5):
            print("  * Extra data info:", raw[p_payload:])
            if(trig_type == '03'):
                if(raw[p_payload:(p_payload+2*1)] == '08'):
                    print("    * Type: CLT_IDLE (08)")
                elif(raw[p_payload:(p_payload+2*1)] == '09'):
                    print("    * Type: CLT_HALT (09)")
                p_payload = p_payload + 2*1

            elif(trig_type == '04'):
                rx_len = int(raw[p_payload:(p_payload+2*1)], 16)
                p_payload = p_payload + 2*1
                rx_len = min(rx_len, len(raw[p_payload:]) // 2) # up to the end of the Tag's data
                clt_rx = raw[p_payload:(p_payload+2*rx_len)]
                p_payload = p_payload + 2*rx_len
                print("    * CLT RX Data:", clt_rx)

            elif(trig_type == '05'):
                tx_len = int(raw[p_payload:(p_payload+2*1)], 16)
                p_payload = p_payload + 2*1
                tx_len = min(tx_len, len(raw[p_payload:]) // 2) # up to the end of the Tag's data
                clt_tx = raw[p_payload:(p_payload+2*tx_len)]
                p_payload = p_payload + 2*tx_len
                print("    * CLT TX Data:", clt_tx)

            elif(trig_type == '06'):
                rats = raw[p_payload:(p_payload+2*2)]
                p_payload = p_payload + 2*2
                print("    * RATS received:", rats)

            elif(trig_type == '07'):
                t = raw[p_payload:(p_payload+2*1)]
                p_payload = p_payload + 2*1
                if(t == '26'):
                    print("    * Type: REQA (26)")
                elif(t == '52'):
                    print("    * Type: WUPA (52)")
                print("    * ATQA sent:", raw[p_payload:(p_payload+2*2)])
                p_payload = p_payload + 2*2

            elif(trig_type == '08'):
                anticollision_lv = raw[p_payload:(p_payload+2*1)]
                p_payload = p_payload + 2*1
                print("    * Anti-Collision Lv:", anticollision_lv)

            elif(trig_type == '0A'):
                apc = raw[p_payload:(p_payload+2*4)]
                p_payload = p_payload + 2*4
                print("    * APC:", apc)
                ats = raw[p_payload:(p_payload+2*5)]
                p_payload = p_payload + 2*5
                print("    * ATS sent:", ats)

            elif(trig_type == '0B'):
                hlta = raw[p_payload:(p_payload+2*2)]
                p_payload = p_payload + 2*2
                print("    * HLTA received:", hlta)
                
            elif(trig_type == '0C'):
                data_len = read_le(raw, p_payload, 2)
                p_payload = p_payload + 2*2
                data_len = min(data_len, len(raw[p_payload:]) // 2) # up to the end of the Tag's data
                data = raw[p_payload:(p_payload+2*data_len)]
                p_payload = p_payload + 2*data_len
                print("    * Data received:", data)
            else: # 0D EMD_DETECTED / RFU: no sub-fields, the extra data (already printed above) is consumed
                p_payload = p_payload + 2*min(length - 5, len(raw[p_payload:]) // 2)

    return p_payload
```

</details>

## 5. NXP 暫存器：連續 20 個分支（`A01D` 到 `A155`）

**138 → 92 行**。取連續的一段，規則與不規則的都有，沒有挑選。`print("    * Val:", val)` 原本在 57 個分支各寫一次，改成只寫一次。

新：

```python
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
```

<details><summary>舊</summary>

```python
    elif(tag == 'A01D'): # Lx_DEBUG_CFG
        print("    * Val:", val)
        val_b_oct0 = bin(int(val[0:2], 16))[2::].zfill(8)
        val_b_oct1 = bin(int(val[2:4], 16))[2::].zfill(8)
        print("      "+"{0:<45}".format("* Modulation Detected Notification:"),             NFC_table.tbl_general_status.get('0'+val_b_oct0[2:3]))
        print("      "+"{0:<45}".format("* L1 Events:"),                                     NFC_table.tbl_general_status.get('0'+val_b_oct0[3:4]))
        print("      "+"{0:<45}".format("* L2 Reader Events:"),                             NFC_table.tbl_general_status.get('0'+val_b_oct0[4:5]))
        print("      "+"{0:<45}".format("* Felica SystemCode:"),                             NFC_table.tbl_general_status.get('0'+val_b_oct0[5:6]))
        print("      "+"{0:<45}".format("* Felica RF (all Felica CM events):"),             NFC_table.tbl_general_status.get('0'+val_b_oct0[6:7]))
        print("      "+"{0:<45}".format("* L2 Events CE:"),                                 NFC_table.tbl_general_status.get('0'+val_b_oct0[7:8]))
        print("      "+"{0:<45}".format("* L2 Events during RF activation ISO14443-3:"),     NFC_table.tbl_general_status.get('0'+val_b_oct1[2:3]))
        print("       ~ [L1 Events]: {ISO14443-4, ISO18092}")
        print("       ~ [L2 Events]: Reader {ROW specific}, CE {ISO14443-3, RF Field ON/OFF}")

    elif(tag == 'A0FB'): # HW_RESET_NTF
        print("    * Val:", val)
        print("     ~ If set to 0x04 (and DH did not send SET_NFC_SERVICE_STATUS with 0x00),")
        print("     ~ It enables the sent of CORE_RESET_NTF on each HW reset (Power On Reset) received.")
    
    # Table 98. Poll Mode configuration
    elif(tag == 'A064'): # EMVCo_PCD_SETTINGS Val 顛倒 (little endian)
        print("    * Val:", val)
        print("      * Polling delay between 2 phases:", (int(val[0:2], 16) + int(val[2:4], 16) * 256) / 1000, "ms")
        print("      * Max nb of WupA/WupB when LPCD is triggered:", int(val[4:6], 16))

    elif(tag == 'A044'): # POLL_PROFILE_SEL_CFG
        val_b = bin(int(val, 16))[2::].zfill(8)
        print("    * Val:", val_b, "("+val+")")
        tbl_bit_0 = {'0': 'NFC FORUM profile', '1': 'EMVCo PCD profile'}
        print("      * Bit 0:", tbl_bit_0.get(val_b[7:8]))
        tbl_bit_1 = {'0': 'Removal on Idle deactivation', '1': 'Power OFF on Idle deactivation'}
        print("      * Bit 1:", tbl_bit_1.get(val_b[6:7]))
        tbl_bit_2 = {'0': 'Removal on discover deactivation', '1': ' Power OFF on discover deactivation'}
        print("      * Bit 2:", tbl_bit_2.get(val_b[5:6]))
        print("      * Bit 3:", "RFU")
        tbl_bit_4 = {'0': 'Polling Type B first', '1': 'Polling Type A first'}
        print("      * Bit 4:", tbl_bit_4.get(val_b[3:4]))
        tbl_bit_5 = {'0': 'EMVCo PCD polling (digital)', '1': 'EMVCo PCD polling (analog)'}
        print("      * Bit 5:", tbl_bit_5.get(val_b[2:3]))

    elif(tag == 'A05D'): # FSDI_CFG
        print("    * Val:", val)
        print("      * Frame Size display in RATS / ATTRIB:", int(val, 16))

    elif(tag == 'A106'): # LPCD_FPC Val 顛倒 (little endian)
        print("    * Val:", val)
        print("      * Threshold val:", int(val[0:2], 16) + int(val[2:4], 16) * 256)

    elif(tag == 'A148'): # RF_PATTERN_CHK
        print("    * Val:", val)
        val_b = bin(int(val[0:2], 16))[2::].zfill(8)
        print("      * Short RF guard time check feature:", NFC_table.tbl_general_status.get('0'+val_b[7:8]))
        
    elif(tag == 'A14B'): # PLL_FREQ_CHECK
        print("    * Val:", val)
        print("      * RF output freq check:", NFC_table.tbl_general_status.get(val, 'RFU'))

    # Table 99. Listen Mode Configuration
    elif(tag == 'A080'): # TO_RF_OFF_CFG Val 顛倒 (little endian)
        print("    * Val:", val)
        print("      * Time:", int(val[0:2], 16) + int(val[2:4], 16) * 256, "ms")
        print("       ~ Time-out before restarts a Polling sequence, after it has detected a Field-OFF in Listen Mode.")

    elif(tag == 'A062'): # SLOW_HOST_CFG
        print("    * Val:", val)
        if(val == '00'):
            print("     ~ SN2x0 keeps sending the RF_FIELD_INFO_NTFs in screen Off power mode.")
        elif(val == '01'):
            print("     ~ SN2x0 stops sending the RF_FIELD_INFO_NTFs in screen Off power mode.")
            print("     ~ Unless there is a successful activation by an external reader.")
        else:
            print("     ~ RFU")

    elif(tag == 'A085'): # RF_MISC_SETTINGS Val 顛倒 4003 09 00 01 A085 04 7888AA2C -> 2CAA8878 (little endian) lsb ---> msb
        print("    * Val:", val)
        b_val = bin(int(val[6:8], 16))[2::].zfill(8) + bin(int(val[4:6], 16))[2::].zfill(8) + bin(int(val[2:4], 16))[2::].zfill(8) + bin(int(val[0:2], 16))[2::].zfill(8)
        print("      * b_val:", b_val)
        print("      "+"{0:<42}".format("* Uncomplia nt 13.5MHz readers:"),             NFC_table.tbl_general_status.get('0'+b_val[28:29]))
        print("      "+"{0:<42}".format("* SFGT Early Exchange:"),                         NFC_table.tbl_general_status.get('0'+b_val[27:28]))
        print("      "+"{0:<42}".format("* PCD Block nb Check:"),                         NFC_table.tbl_general_status.get('0'+b_val[25:26]))
        print("      "+"{0:<42}".format("* Mute To RATS with non ISO-DEP SAK:"),         NFC_table.tbl_general_status.get('0'+b_val[22:23]))
        print("      "+"{0:<42}".format("* Multiple Tag during collision:"),             NFC_table.tbl_general_status.get('0'+b_val[19:20]))
        print("      "+"{0:<42}".format("* NAK To RATS:"),                                 NFC_table.tbl_general_status.get('0'+b_val[18:19]))
        tbl_A085 = {'0': 'Not support', '1': 'Support'}
        print("      "+"{0:<42}".format("* Illegal Uid 0 (Yangchengtong):"),             tbl_A085.get(b_val[14:15]))
        print("      "+"{0:<42}".format("* Non Compliant Mifare Reader:"),                 tbl_A085.get(b_val[13:14]))
        print("      "+"{0:<42}".format("* Non Compliant Mifare Reader (Changchun):"),    tbl_A085.get(b_val[1:2]))

    elif(tag == 'A10E'): # GUARD_TIMEOUT_Tx2Rx
        print("    * Val:", val)
        print("      * FDT 14443-A activ (Tx to Rx):",     "{0:.2f}".format((int(val[0:2], 16) + int(val[2:4], 16) * 256) * (8/13.56)),     "µs")
        print("      * FDT Mifare trans (Rx to Tx):",     "{0:.2f}".format((int(val[4:6], 16) + int(val[6:8], 16) * 256) * (8/13.56)),     "µs")
        print("      * FDT Mifare trans (Tx to Rx):",     "{0:.2f}".format((int(val[8:10], 16) + int(val[10:12], 16) * 256) * (8/13.56)), "µs")

    elif(tag == 'A095'): # NDEF_NFCEE
        print("    * Val:", val)
        val_b = bin(int(val[0:2], 16))[2::].zfill(8)
        print("      "+"{0:<30}".format("* NDEF NFCEE:"),                             NFC_table.tbl_general_status.get('0'+val_b[7:8]))
        print("      "+"{0:<30}".format("* FID E108 write from RF IF:"),             NFC_table.tbl_general_status.get('0'+val_b[5:6]))
        print("      "+"{0:<30}".format("* FID E107 write from RF IF:"),             NFC_table.tbl_general_status.get('0'+val_b[4:5]))
        print("      "+"{0:<30}".format("* FID E106 write from RF IF:"),             NFC_table.tbl_general_status.get('0'+val_b[3:4]))
        print("      "+"{0:<30}".format("* FID E105 write from RF IF:"),             NFC_table.tbl_general_status.get('0'+val_b[2:3]))
        print("      "+"{0:<30}".format("* FID E104 write from RF IF:"),             NFC_table.tbl_general_status.get('0'+val_b[1:2]))
        print("      "+"{0:<30}".format("* Additional proprietary TLV:"),             NFC_table.tbl_general_status.get('0'+val_b[0:1]))

    elif(tag == 'A110'): # NDEF_NFCEE_CFG2
        print("    * Val:", val)
        val_b = bin(int(val[0:2], 16))[2::].zfill(8)
        print("      "+"{0:<31}".format("* FID E108 write from Host IF:"),             NFC_table.tbl_general_status.get('0'+val_b[5:6]))
        print("      "+"{0:<31}".format("* FID E107 write from Host IF:"),             NFC_table.tbl_general_status.get('0'+val_b[4:5]))
        print("      "+"{0:<31}".format("* FID E106 write from Host IF:"),             NFC_table.tbl_general_status.get('0'+val_b[3:4]))
        print("      "+"{0:<31}".format("* FID E105 write from Host IF:"),             NFC_table.tbl_general_status.get('0'+val_b[2:3]))
        print("      "+"{0:<31}".format("* FID E104 write from Host IF:"),             NFC_table.tbl_general_status.get('0'+val_b[1:2]))

    elif(tag == 'A10B'): # AUTONOMOUS_START_TIMEOUT
        print("    * Val:", val)
        if(val == '00' and Proprietary.PWR_MODE_00 != '02' and Proprietary.PWR_MODE_00 != '04'):
            print("      * Autonomous Mode: Disabled")
        else:
            print("      * Autonomous Mode:", "starts afetr guard time", int(val, 16), "seconds.")

    elif(tag == 'A10F'): # ULPDET_CFG
        ULPDET_CFG = val[0:2]
        print("    * Val:", val)
        print("      * ULPDET mode:", NFC_table.tbl_general_status.get(val[0:2]))
        if(val[0:2] == '01'):
            val_b_oct1 = bin(int(val[2:4], 16))[2::].zfill(8)
            gpio2_ao_status1 = {'0': 'is not used during ULPDET mode', '1': 'is high when wake up from ULPDET mode, Low when enter in Standby mode.'}
            print("       ~ NFC_GPIO2_AO", gpio2_ao_status1.get(val_b_oct1[7:8]))
            if(val_b_oct1[6:7] == '1'):
                print("       ~ NFC_GPIO2_AO is high when external RF field is ON and low when OFF, in all modes (ULPDET,LPDET).")
            if(val_b_oct1[5:6] == '1'):
                print("       ~ NFC_GPIO3_AO is high when card is activated in any RF technology. Set low when NFCC enters standby.")

    elif(tag == 'A096' or tag == 'A111'): # NOTIFY_ALL_AID NOTIFY_ALL_FID
        print("    * Val:", val)
        val_b = bin(int(val, 16))[2::].zfill(8)
        print("      "+"{0:<30}".format("* Action Notification:"),             NFC_table.tbl_general_status.get('0'+val_b[3:4]))
        print("      "+"{0:<30}".format("* Notification in Screen OFF:"),     NFC_table.tbl_general_status.get('0'+val_b[4:5]))
        
    elif(tag == 'A086' or tag == 'A087'): # RF_BITRATE_LIMIT_A_CFG RF_BITRATE_LIMIT_B_CFG
        print("    * Val:", val)
        val_b = bin(int(val, 16))[2::].zfill(8)
        print("      * Bit Rate Cfg1:", NFC_table.tbl_general_status.get('0'+val_b[5:6]), NFC_table.tbl_general_status.get('0'+val_b[6:7]), NFC_table.tbl_general_status.get('0'+val_b[7:8]))
        print("      * Bit Rate Cfg2:", NFC_table.tbl_general_status.get('0'+val_b[1:2]), NFC_table.tbl_general_status.get('0'+val_b[2:3]), NFC_table.tbl_general_status.get('0'+val_b[3:4]))
        print("      * UICC usage:", NFC_table.tbl_general_status.get('0'+val_b[0:1]))

    elif(tag == 'A11B'): # MERGE_SAK
        print("    * Val:", val)
        tbl_merge_sak = {'01': 'Merge between different NFCEE requests.',
                            '02': 'Force clear',
                            '03': 'Force merge',
                        }
        print("      * Handle SAK merge:", tbl_merge_sak.get(val, 'RFU'))

    elif(tag == 'A155'): # RSSI_CONTINUOUS_NTF
        print("    * Val:", val)
        print("      * Byte:", NFC_table.tbl_general_status.get(val[0:2], 'RFU'))
        print("      * Interval between NTFs:", int(val[2:4], 16) * 10, "ms")

    # Table 100. SWP configuration parameters for UICC1 interface
```

</details>

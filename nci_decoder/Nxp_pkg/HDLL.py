import functools

from fields import Reader, bits

def handler(fn):
    """HDLL handlers also get the frame length and the previous op code."""
    @functools.wraps(fn)
    def run(len, raw, pre_op):
        r = Reader(raw)
        fn(r, len, pre_op)
        return r.p
    return run

def crc16_ccitt_false(hex_str):
    """CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, no reflection, xorout 0)
    over a hex string; returns 4 uppercase hex chars."""
    crc = 0xFFFF
    for i in range(0, len(hex_str) - 1, 2):
        crc ^= int(hex_str[i:i+2], 16) << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return "{:04X}".format(crc)

# CMD

# F0
def DL_RESET(len, raw, pre_op):
    p_payload = 0
    print("  * HDLL CMD: DL_RESET")
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# F1
def DL_GET_VERSION(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    print("  * HDLL CMD: DL_GET_VERSION")
    return p_payload

# F2
def DL_GET_SESSION_STATE(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    print("  * HDLL CMD: DL_GET_SESSION_STATE")
    return p_payload

# F4
def DL_GET_DIE_ID(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    print("  * HDLL CMD: DL_GET_DIE_ID")
    return p_payload

# E0
def DL_CHECK_INTEGRITY(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    print("  * HDLL CMD: DL_CHECK_INTEGRITY")
    return p_payload

# C0
def DL_SEC_WRITE(len, raw, pre_op):
    p_payload = 0
    print("  * HDLL CMD: DL_SEC_WRITE")

    if(len == 502): # first
        p_payload = p_payload + 2*1

        print("  * FW version:", raw[p_payload:(p_payload+2*2)])
        p_payload = p_payload + 2*2

        print("  * NONCE:", raw[p_payload:(p_payload+2*16)])
        p_payload = p_payload + 2*16

        print("  * DIEID:", raw[p_payload:(p_payload+2*16)])
        p_payload = p_payload + 2*16

        print("  * CHIPMASK:", raw[p_payload:(p_payload+2*2)])
        p_payload = p_payload + 2*2

        print("  * MASKEDKEY:", raw[p_payload:(p_payload+2*16)])
        p_payload = p_payload + 2*16

        print("  * UDFSEED:", raw[p_payload:(p_payload+2*32)])
        p_payload = p_payload + 2*32

        print("  * HASH:", raw[p_payload:(p_payload+2*32)])
        p_payload = p_payload + 2*32

        print("  * SIGN:", raw[p_payload:(p_payload+2*384)])
        p_payload = p_payload + 2*384

    else: # Middle & Last
        data_size = int(raw[p_payload:(p_payload+2*2)], 16)
        p_payload = p_payload + 2*2
        
        print("  * ADDR:", raw[p_payload:(p_payload+2*3)])
        p_payload = p_payload + 2*3
        
        print("  * DATA:", raw[p_payload:(p_payload+2*data_size)])
        p_payload = p_payload + 2*data_size

        if((len-1) * 2 > p_payload): # Middle
            print("  * HASH:", raw[p_payload:(p_payload+2*32)])
            p_payload = p_payload + 2*32

    return p_payload

# C1
def DL_CERT_FRAME(len, raw, pre_op):
    p_payload = 0
    print("  * HDLL CMD: DL_CERT_FRAME")
    
    p_payload = p_payload + 2*1
    
    print("  * Chip version:", raw[p_payload:(p_payload+2*2)])
    p_payload = p_payload + 2*2
    print("  * Chip Life Cycle:", raw[p_payload:(p_payload+2*2)])
    p_payload = p_payload + 2*2
    print("  * Certificate version:", raw[p_payload:(p_payload+2*2)])
    p_payload = p_payload + 2*2
    
    print("  * PK_MOD:", raw[p_payload:(p_payload+2*384)])
    p_payload = p_payload + 2*384
    print("  * PK_EXP:", raw[p_payload:(p_payload+2*8)])
    p_payload = p_payload + 2*8
    print("  * PK_CRC:", raw[p_payload:(p_payload+2*4)])
    p_payload = p_payload + 2*4
    
    print("  * SIGN:", raw[p_payload:(p_payload+2*384)])    
    p_payload = p_payload + 2*384

    return p_payload

# RSP

# 00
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
        # empty

# 01
def EDL_INVALID_ADDR(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 02
def EDL_GENERIC_ERROR(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 0B
def EDL_UNKNOW_CMD(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 0C
def EDL_ABORTED_CMD(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 1E
def EDL_ADDR_RANGE_OFL_ERROR(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 1F
def EDL_BUFFER_OFL_ERROR(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 20
def EDL_MEM_BSY(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 21
def EDL_SIGNATURE_ERROR(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 24
def EDL_FIRMWARE_VERSION_ERROR(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 28
def EDL_PROTOCOL_ERROR(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 2D
def PH_STATUS_DL_FIRST_CHUNK(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 2E
def PH_STATUS_DL_NEXT_CHUNK(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload

# 31
def PH_STATUS_EDL_CERT_ERROR(len, raw, pre_op):
    p_payload = 0
    p_payload = p_payload + 2*3
    # empty
    return p_payload


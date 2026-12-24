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
@handler
def DL_RESET(r, len, pre_op):
    print("  * HDLL CMD: DL_RESET")
    r.skip(3) # empty

# F1
@handler
def DL_GET_VERSION(r, len, pre_op):
    print("  * HDLL CMD: DL_GET_VERSION")
    r.skip(3) # empty

# F2
@handler
def DL_GET_SESSION_STATE(r, len, pre_op):
    print("  * HDLL CMD: DL_GET_SESSION_STATE")
    r.skip(3) # empty

# F4
@handler
def DL_GET_DIE_ID(r, len, pre_op):
    print("  * HDLL CMD: DL_GET_DIE_ID")
    r.skip(3) # empty

# E0
@handler
def DL_CHECK_INTEGRITY(r, len, pre_op):
    print("  * HDLL CMD: DL_CHECK_INTEGRITY")
    r.skip(3) # empty

# C0
@handler
def DL_SEC_WRITE(r, len, pre_op):
    print("  * HDLL CMD: DL_SEC_WRITE")

    if(len == 502): # first
        r.skip(1)
        r.show("  * FW version", 2)
        r.show("  * NONCE", 16)
        r.show("  * DIEID", 16)
        r.show("  * CHIPMASK", 2)
        r.show("  * MASKEDKEY", 16)
        r.show("  * UDFSEED", 32)
        r.show("  * HASH", 32)
        r.show("  * SIGN", 384)

    else: # Middle & Last
        data_size = int(r.hex(2), 16)
        r.show("  * ADDR", 3)
        r.show("  * DATA", data_size)
        if((len-1) * 2 > r.p): # Middle
            r.show("  * HASH", 32)

# C1
@handler
def DL_CERT_FRAME(r, len, pre_op):
    print("  * HDLL CMD: DL_CERT_FRAME")
    r.skip(1)
    r.show("  * Chip version", 2)
    r.show("  * Chip Life Cycle", 2)
    r.show("  * Certificate version", 2)
    r.show("  * PK_MOD", 384)
    r.show("  * PK_EXP", 8)
    r.show("  * PK_CRC", 4)
    r.show("  * SIGN", 384)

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
@handler
def EDL_INVALID_ADDR(r, len, pre_op):
    r.skip(3) # empty

# 02
@handler
def EDL_GENERIC_ERROR(r, len, pre_op):
    r.skip(3) # empty

# 0B
@handler
def EDL_UNKNOW_CMD(r, len, pre_op):
    r.skip(3) # empty

# 0C
@handler
def EDL_ABORTED_CMD(r, len, pre_op):
    r.skip(3) # empty

# 1E
@handler
def EDL_ADDR_RANGE_OFL_ERROR(r, len, pre_op):
    r.skip(3) # empty

# 1F
@handler
def EDL_BUFFER_OFL_ERROR(r, len, pre_op):
    r.skip(3) # empty

# 20
@handler
def EDL_MEM_BSY(r, len, pre_op):
    r.skip(3) # empty

# 21
@handler
def EDL_SIGNATURE_ERROR(r, len, pre_op):
    r.skip(3) # empty

# 24
@handler
def EDL_FIRMWARE_VERSION_ERROR(r, len, pre_op):
    r.skip(3) # empty

# 28
@handler
def EDL_PROTOCOL_ERROR(r, len, pre_op):
    r.skip(3) # empty

# 2D
@handler
def PH_STATUS_DL_FIRST_CHUNK(r, len, pre_op):
    r.skip(3) # empty

# 2E
@handler
def PH_STATUS_DL_NEXT_CHUNK(r, len, pre_op):
    r.skip(3) # empty

# 31
@handler
def PH_STATUS_EDL_CERT_ERROR(r, len, pre_op):
    r.skip(3) # empty


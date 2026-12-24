import re

import vendor_registry
from strict_hex import StrictHex, PayloadTooShort


# Message Type (octet 0, bits 7-5)
TBL_MT_VAL = {
	"000":	"DATA",
	"001":	"CMD",
	"010":	"RSP",
	"011":	"NTF",
}

# Table 139 - Group ID (octet 0, bits 3-0)
TBL_GID_VAL = {
	"0000":	"NCI Core",
	"0001":	"RF Management",
	"0010":	"NFCEE Management",
	"0011":	"NFCC Management",
	"0100":	"Test Management",
	"1111":	"Proprietary",
}

_HEX_RE = re.compile(r"[0-9A-F]*")


def reset_state(vendor):
	# Restore the vendor package's cross-packet state (if it keeps any) so that
	# decoding one log file doesn't affect the next one.
	pkg = vendor_registry.load(vendor_registry.resolve(vendor).ctrl_module)
	reset = getattr(pkg, "reset_state", None)
	if callable(reset):
		reset()


def _undecodable(raw, mode, message):
	# Mode 1 (log file): the caller prints only the timestamp/direction prefix, so put the
	# raw hex in a title line like every other packet and close the block with #end.
	# Mode 2 already echoed the input ("decoding... <hex>"), so it prints only the error.
	if mode == 1:
		print("  << ERROR_UNKNOWN_DATA >>  " + raw)
	print(message)
	if mode == 1:
		print("#end")


def _not_found(pkg, gid, gid_val, oid, mt_val, label):
	# Same text as the web decoder (Web_ver/src/core/decoder.js decodePacket)
	print(f"Error: control code not found (GID {gid_val or format(gid, 'X')} / OID {oid} / {mt_val}) for {label}, please check the documentation.")
	if gid_val == "Proprietary" and not pkg.tbl_nci_ctrl.get("Proprietary"):
		print("  (Proprietary 指令是廠商自訂格式，目前只支援 NXP；其他廠商（例如 ST）的專屬指令尚未實作)")


def NFC_NCI_DECODER(length, string, vendor, model, mode):
	vendor_pkg = vendor_registry.resolve(vendor)
	pkg = vendor_registry.load(vendor_pkg.ctrl_module)

	raw = string.replace(" ", "").upper()

	# Same input checks as the web decoder (Web_ver/src/core/decoder.js decodePacket);
	# _undecodable keeps the raw hex next to the error in both modes.
	if not _HEX_RE.fullmatch(raw) or len(raw) % 2 != 0:
		_undecodable(raw, mode, "Error: NCI raw data invalid (not an even-length hex string)")
		return
	if len(raw) < 6:
		_undecodable(raw, mode, "Error: Unknown raw data!")
		return

	first_oct_b = bin(int(raw[0:2], 16))[2::].zfill(8)
	second_oct_b = bin(int(raw[2:4], 16))[2::].zfill(8)
	mt_val = TBL_MT_VAL.get(first_oct_b[0:3], "RFU")
	pbf = first_oct_b[3:4]
	payload_len = int(raw[4:6], 16)

	if(payload_len == int(length)-3): # 3 Bytes header
		if(mt_val == "DATA" and second_oct_b[:6] == "000000"):
			print("  << NCI: DATA Packet >>  ", end="")
			if(mode == 1):
				print(raw)
			else:
				print("")
			conn_id = first_oct_b[4::]
			cr = second_oct_b[6::]
			print("  * Conn ID:", int(conn_id, 2), end=' ')
			if(conn_id == "0000"):
				print("(Static: DH -- Remote NFC Endpoint)")
			elif(conn_id == "0001"):
				print("(Static: DH -- HCI Network)")
			else:
				print("(Dynamically assigned)")
			print("  * Credits:", int(cr, 2))
			print("  * Payload Length:", payload_len)
			print("  * data:", raw[6::])
			# Data 封包也有格式需要解析 之後做~~

		else:   # Control Packet
			gid_val = TBL_GID_VAL.get(first_oct_b[4::]) # GID
			oid = raw[2:4] # OID
			try:
				handler = pkg.tbl_nci_ctrl[gid_val][oid][mt_val]
			except KeyError:
				print("  << ERROR_NOT_FOUND >>  " + (raw if mode == 1 else ""))
				_not_found(pkg, int(first_oct_b[4::], 2), gid_val, oid, mt_val, vendor_pkg.label)
			else:
				print("  << "+handler.__name__+" >>  ", end="")
				if(mode == 1):
					print(raw)
				else:
					print("")
				try:
					check = handler(StrictHex(raw[6::])) # 呼叫對應func，輸入rawdata
				except PayloadTooShort as e:
					print(f"Error: {e}")
				else:
					if(check != 2*(int(length)-3)):
						print("Error: Payload error!!")
						print("  Packet Len:", length, "Octet(s)")
						print("  Payload Len:", payload_len, "Octet(s)")
						print("  Check Len:", check/2, "Octet(s)")
		if(pbf == "1"):
			print("PBF: "+pbf)
		print("#end")

	elif(int(first_oct_b[3:] + second_oct_b, 2) == int(length)-4): # 2 Bytes header (HDLL) + CRC16 (2 Bytes)
		# Nxp: Host Data Link Layer (HDLL)
		if not hasattr(pkg, "HDLL"):
			# same output as the web decoder (decoder.js) for a vendor without HDLL support
			print("  << HDLL >>  ", end="")
			print(raw if mode == 1 else "")
			print("Error: HDLL frames are only decoded with the NXP vendor (current: " + vendor_pkg.label + ").")
			print("#end")
			return
		pkg.HDLL(raw, mode)

	else:
		_undecodable(raw, mode, "Error: Unknown raw data!")

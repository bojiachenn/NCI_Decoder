"""Record everything observable about one source tree, for tools/compare_trees.py.

Usage: probe.py <tree root> <out.pickle> <shard> <shards> <corpus.json>
       probe.py <tree root> --show <kind> <vendor> <hex> [prev hex ...]

Output: {case key: value}. For a sweep the value is one CRC per tried byte value.
"""
import contextlib
import importlib
import io
import json
import os
import pickle
import random
import sys
import zlib

sys.dont_write_bytecode = True

# 2.3-only messages, which no golden packet reaches (header stripped at run time)
NCI_2_3_EXTRA = [
    "21 12 01 01", "41 12 01 00", "61 12 01 00", "61 12 01 01",
    "61 13 08 00 01 02 03 04 05 06 07", "61 13 10 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10",
    "21 14 04 02 01 02 03", "41 14 08 00 02 01 01 AA 02 01 BB",
    "21 15 06 01 02 03 04 05 06", "41 15 01 00", "61 15 04 00 01 02 03",
]
REAL_LOGS = [  # path, vendor, packets it must contain
    ("E:/platform-tools/sx5w_open.txt", "Nxp", 180),
    ("E:/platform-tools/sx6_000F_Lv3.log", "St", 1325),
    ("E:/Project/NCI_Decoder/NCI_ref/raw_log.txt", "Nxp", 5),
]
MAX_SWEPT_BYTES = 24


def capture(fn, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            print("->", fn(*args))
        except Exception as e:
            print(type(e).__name__, e)
    return buf.getvalue()


class Tree:
    def __init__(self, root):
        sys.path.insert(0, os.path.join(root, "Web_ver", "scripts"))
        import gen_golden
        self.gg = gen_golden
        self.main = gen_golden.Decoder_Main
        self.strict_hex = importlib.import_module("strict_hex")
        self.ctrl_2_3 = importlib.import_module("nfc_forum_2_3_pkg.__ctrl__")
        importlib.import_module("template_pkg.__ctrl__")
        self.snap = gen_golden._snapshot()

    def decode(self, raw, vendor, prev=(), mode=1):
        self.gg._restore(self.snap)
        for p in prev:
            capture(self.main.NFC_NCI_DECODER, len(p) // 2, p, vendor, "None", mode)
        return capture(self.main.NFC_NCI_DECODER, len(raw) // 2, raw, vendor, "None", mode)

    def decode_2_3(self, raw):
        """2.3 has no dispatcher: call the handler its __ctrl__ table names. A plain str is
        only compared when the payload is long enough (a short one was never supported)."""
        gid = {"0": "NCI Core", "1": "RF Management", "2": "NFCEE Management"}.get(raw[1])
        mt = {"2": "CMD", "4": "RSP", "6": "NTF"}.get(raw[0])
        fn = self.ctrl_2_3.tbl_nci_ctrl.get(gid, {}).get(raw[2:4], {}).get(mt)
        if fn is None:
            return None
        self.gg._restore(self.snap)
        out = capture(fn, self.strict_hex.StrictHex(raw[6:]))
        if "PayloadTooShort" not in out:
            self.gg._restore(self.snap)
            out += capture(fn, raw[6:])
        return out

    def run(self, kind, vendor, raw, prev=()):
        return self.decode_2_3(raw) if kind == "2.3" else self.decode(raw, vendor, prev)


def static_facts(root):
    facts = {}
    for pkg in ("nfc_forum_2_0_pkg", "Nxp_pkg", "nfc_forum_2_3_pkg", "template_pkg"):
        ctrl = importlib.import_module(pkg + ".__ctrl__")
        for gid, oids in ctrl.tbl_nci_ctrl.items():
            facts["dispatch", pkg, gid] = repr([
                (oid, v.__name__ if callable(v) else [(mt, f.__name__) for mt, f in v.items()])
                for oid, v in oids.items()])
        table = importlib.import_module(pkg + ".__table__")
        for name, value in vars(table).items():
            if name.startswith("tbl_"):
                facts["table", pkg, name] = repr(list(value.items()) if isinstance(value, dict) else value)
    return facts


def real_logs(root):
    import gen_log_golden
    facts = {}
    for path, vendor, packets in REAL_LOGS:
        out = gen_log_golden.run_mode_1(path, vendor, "remain_all")
        if f"Total {packets} matche(s)" not in out:
            raise SystemExit(f"{path}: expected {packets} packets, got: {out[-60:]!r}")
        facts["real log", path] = out
    return facts


def representatives(corpus):
    """One packet per (vendor, state, header + first 2 payload bytes, length)."""
    seen = {}
    for c in corpus:
        raw = c["hex"].replace(" ", "").upper()
        prev = tuple(p.replace(" ", "").upper() for p in c.get("prev") or [])
        if len(raw) >= 8 and len(raw) % 2 == 0:
            seen.setdefault((c["vendor"], prev, raw[:10], len(raw)), raw)
    return [(vendor, prev, raw) for (vendor, prev, _, _), raw in seen.items()]


def packet_cases(tree, corpus):
    """(kind, vendor, prev, raw, swept position or None)"""
    for vendor, prev, raw in representatives(corpus):
        for pos in range(6, min(len(raw), 6 + 2 * MAX_SWEPT_BYTES), 2):
            yield "decode", vendor, prev, raw, pos
        for cut in range(6, len(raw), 2):      # truncated, Len byte corrected
            short = raw[:cut]
            yield "decode", vendor, prev, f"{short[:4]}{cut // 2 - 3:02X}{short[6:]}", None
    for mt_gid in ("20", "40", "60", "21", "41", "61", "22", "42", "62", "2F", "4F", "6F"):
        for oid in range(0x40):                # header only: every command that has no payload
            for vendor in ("Nxp", "None"):
                yield "decode", vendor, (), f"{mt_gid}{oid:02X}00", None
            yield "2.3", "", (), f"{mt_gid}{oid:02X}00", None
    # configuration parameters whose value is shorter or longer than the standard length
    rnd = random.Random(20261223)
    for vendor, pkg in (("Nxp", "Nxp_pkg"), ("None", "nfc_forum_2_0_pkg"), (None, "nfc_forum_2_3_pkg")):
        ids = importlib.import_module(pkg + ".__table__").tbl_cfg_para
        for tag in ids:
            if len(tag) not in (2, 4) or not set(tag) <= set("0123456789ABCDEF"):
                continue
            for size in range(0, 9):
                for trial in range(6):
                    val = "".join(rnd.choice(("00", "01", "02", "FF", f"{rnd.randrange(256):02X}"))
                                  for _ in range(size))
                    body = f"01{tag}{size:02X}{val}"
                    raw = f"2002{len(body) // 2:02X}{body}"
                    if vendor is None:
                        yield "2.3", "", (), raw, None
                    else:
                        yield "decode", vendor, (), raw, None
    extra = [p.replace(" ", "") for p in NCI_2_3_EXTRA]
    for raw in dict.fromkeys([r for _, _, r in representatives(corpus)] + extra):
        if raw[0] in "246" and raw[1] in "012":
            for pos in range(6, min(len(raw), 6 + 2 * MAX_SWEPT_BYTES), 2):
                yield "2.3", "", (), raw, pos
            for cut in range(6, len(raw) + 2, 2):
                yield "2.3", "", (), raw[:cut], None


def main():
    root = os.path.abspath(sys.argv[1])
    tree = Tree(root)
    if sys.argv[2] == "--show":
        kind, vendor, raw, *prev = sys.argv[3:]
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        print(tree.run(kind, vendor, raw, prev))
        return
    out, shard, shards = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    with open(sys.argv[5], encoding="utf-8") as f:
        corpus = json.load(f)
    facts = {}
    if shard == 0:
        facts.update(static_facts(root))
        facts.update(real_logs(root))
    count = 0
    for i, case in enumerate(packet_cases(tree, corpus)):
        if i % shards != shard:
            continue
        kind, vendor, prev, raw, pos = case
        packets = [raw] if pos is None else [f"{raw[:pos]}{v:02X}{raw[pos + 2:]}" for v in range(256)]
        count += len(packets)
        facts[case] = [zlib.crc32((tree.run(kind, vendor, p, prev) or "").encode()) for p in packets]
    facts["count", shard] = count
    with open(out, "wb") as f:
        pickle.dump(facts, f)


if __name__ == "__main__":
    main()

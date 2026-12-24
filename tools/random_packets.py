"""Old versus new Python on random packets, where several fields change at once.

compare_trees.py changes one byte of a known packet at a time; this varies all of them, with
values that select branches more often than chance would, for every command of a vendor.
Nested lengths rarely fit by chance, so routing entries and the two notifications that carry
RF technology specific and activation parameters are also built field by field, for every combination of
RF Interface and RF Technology and Mode. For NXP there are also register values of every
length, HDLL frames, and packets whose meaning depends on the packet before them.

Usage: python tools/random_packets.py [base commit, default 7543a51] [--rounds 400] [--seed 1]
"""
import argparse
import concurrent.futures
import importlib
import os
import random
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
VENDORS = ("Nxp", "None", "St", "2.3")      # "2.3" has no dispatcher: its handlers are called directly
MT = {"CMD": "2", "RSP": "4", "NTF": "6"}
MODES = ("00", "01", "02", "03", "06", "70", "80", "81", "82", "83", "90")
LIKELY = ("00", "01", "02", "03", "04", "05", "06", "08", "10", "11", "20", "21", "22", "23", "24", "80", "81", "82", "83", "A0", "FF")


def sized(rnd, longest):
    """Length octet + that many octets; often a structure that starts with a fitting length itself."""
    n = rnd.randrange(longest + 1)
    body = [rnd.choice(LIKELY) for _ in range(n)]
    if n and rnd.random() < 0.7:
        body[0] = f"{rnd.choice((n - 1, max(n - 2, 0), n)):02X}"
    return f"{n:02X}" + "".join(body)


def nested(rnd, rounds):
    for header in ("2101", "6102"):         # listen mode routing entries
        for _ in range(rounds * 8):
            entries = [f"{rnd.randrange(8):X}{rnd.randrange(6):X}{n:02X}{octets(rnd, n)}"
                       for n in (rnd.choice((0, 1, 2, 3, 4, 5, 6, 8, 18)) for _ in range(rnd.randrange(1, 4)))]
            yield header, f"{rnd.choice(('00', '01'))}{len(entries):02X}{''.join(entries)}"
    for mode in MODES:
        for _ in range(rounds):
            yield "6103", f"01{rnd.choice(LIKELY)}{mode}{sized(rnd, 12)}{rnd.choice(LIKELY)}"
        for rf_if in ("00", "01", "02", "03", "06", "80", "90"):
            for _ in range(rounds // 2):
                yield "6105", (f"01{rf_if}{rnd.choice(LIKELY)}{mode}FF{rnd.choice(LIKELY)}{sized(rnd, 12)}"
                               f"{rnd.choice(LIKELY)}{rnd.choice(LIKELY)}{rnd.choice(LIKELY)}{sized(rnd, 6)}")


def octets(rnd, n):
    return "".join(rnd.choice(LIKELY) if rnd.random() < 0.7 else f"{rnd.randrange(256):02X}" for _ in range(n))


def config(tag, value):
    body = f"01{tag}{len(value) // 2:02X}{value}"
    return f"2002{len(body) // 2:02X}{body}"


def hdll(rnd, op, n):
    return f"{(n + 1) >> 8 | rnd.choice((0, 0x20)):02X}{(n + 1) & 0xFF:02X}{op}{octets(rnd, n)}{octets(rnd, 2)}"


def sec_write(rnd):
    """DL_SEC_WRITE after the first chunk: size, address, data and, except in the last chunk, a hash."""
    size = rnd.randrange(20)
    body = f"{size:04X}{octets(rnd, 3 + size + rnd.choice((0, 32)))}"
    return f"{0:02X}{len(body) // 2 + 1:02X}C0{body}{octets(rnd, 2)}"


def nxp(rnd, rounds, ctrl):
    """(earlier packets, packet)"""
    tags = [t for t in importlib.import_module("Nxp_pkg.__table__").tbl_cfg_para if len(t) == 4]
    for tag in tags:
        for _ in range(rounds // 4):
            n = rnd.choice((rnd.randrange(12), rnd.randrange(12), rnd.randrange(12, 60), rnd.randrange(60, 252)))
            yield (), config(tag, octets(rnd, n))
    for op in ctrl["HDLL"]:
        for _ in range(rounds // 8):
            before = (hdll(rnd, rnd.choice(("F1", "F2", "F4", "E0", "C0")), 3),) if rnd.random() < 0.8 else ()
            yield before, hdll(rnd, op, rnd.choice((3, 3, 8, 19, 25, 31, 135, 501)))
    for _ in range(rounds // 4):
        yield (), sec_write(rnd)
    for _ in range(rounds * 4):
        before = tuple(rnd.choice((
            f"2F3F03{rnd.choice(('70', '04', '05', '32'))}{rnd.choice(('00', '01', '02', '03'))}00",
            f"2F0001{rnd.choice(LIKELY[:7])}",
            config("A007", rnd.choice(("00", "01"))),
            config("A10F", rnd.choice(("0000", "0101", "0107"))),
        )) for _ in range(rnd.randrange(1, 4)))
        n = rnd.choice((1, 2, 3, 8, 14, 20, 62))
        yield before, rnd.choice((f"4F3F{n:02X}{octets(rnd, n)}", config("A10B", rnd.choice(("00", "05"))),
                                  config("A08E", rnd.choice(("00", "01"))),
                                  config("A015", rnd.choice(("01", "02", "03", "05", "07")))))


def cases(tree, rounds, seed):
    """(vendor, earlier packets, packet) for every command registered in the base tree; both runs see the same list."""
    rnd = random.Random(seed)
    for vendor in VENDORS:
        for header, body in nested(rnd, rounds // 8):
            yield vendor, (), f"{header}{len(body) // 2:02X}{body}"
        package = "nfc_forum_2_3_pkg" if vendor == "2.3" else tree.main.vendor_registry.resolve(vendor).pkg_dir
        ctrl = importlib.import_module(package + ".__ctrl__").tbl_nci_ctrl
        for tag in importlib.import_module(package + ".__table__").tbl_cfg_para:
            for _ in range(rounds // 8 if len(tag) == 2 else 0):
                yield vendor, (), config(tag, octets(rnd, rnd.choice((1, 1, 2, 3, 10, 18))))
        if vendor == "Nxp":
            for before, raw in nxp(rnd, rounds, ctrl):
                yield vendor, before, raw
        for gid, g in (("NCI Core", "0"), ("RF Management", "1"), ("NFCEE Management", "2"), ("Proprietary", "F")):
            for oid, handlers in ctrl.get(gid, {}).items():
                for mt in handlers:
                    for _ in range(rounds):
                        n = rnd.choice((rnd.randrange(8), rnd.randrange(8, 40)))
                        body = "".join(rnd.choice(LIKELY) if rnd.random() < 0.85 else f"{rnd.randrange(256):02X}"
                                       for _ in range(n))
                        raw = f"{MT[mt]}{g}{oid}{n:02X}{body}"
                        yield vendor, (), raw.lower() if rnd.random() < 0.1 else raw


def worker(root, rounds, seed):
    from probe import Tree, capture
    tree = Tree(root)
    sys.stdout.reconfigure(newline="\n")
    for vendor, before, raw in cases(tree, rounds, seed):
        out = tree.run("2.3" if vendor == "2.3" else "decode", vendor, raw, before) or ""
        print(vendor, raw, ",".join(before) or "-", zlib.crc32(out.encode()), int("too short" in out or "TooShort" in out))
    # Nothing in the decoder sets AST_LOOP, so no packet reaches these branches: set it by hand.
    proprietary, rnd = importlib.import_module("Nxp_pkg.Proprietary"), random.Random(seed)
    for loop in ("01", "02"):
        proprietary.AST_LOOP = loop
        for fn in (proprietary.READ_OPTION_CMD, proprietary.READ_OPTION_RSP):
            for n in range(13):
                out = capture(fn, tree.strict_hex.StrictHex(octets(rnd, n)))
                print("AST_LOOP", loop, f"{fn.__name__}/{n}", zlib.crc32(out.encode()), int("TooShort" in out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", nargs="?", default="7543a51")
    ap.add_argument("--rounds", type=int, default=400)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--worker")
    args = ap.parse_args()
    if args.worker:
        return worker(args.worker, args.rounds, args.seed)
    from compare_trees import REPO, extract, show
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        extract(args.base, tmp)
        jobs = [subprocess.Popen([sys.executable, "-B", __file__, "--worker", root, "--rounds", str(args.rounds),
                                  "--seed", str(args.seed)], stdout=subprocess.PIPE, encoding="utf-8")
                for root in (tmp, REPO)]
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            old, new = pool.map(lambda j: j.communicate()[0].splitlines(), jobs)
        if any(j.returncode for j in jobs) or not old or len(old) != len(new):
            raise SystemExit("a worker failed")
        bad = [(a, b) for a, b in zip(old, new) if a != b]
        for a, _ in bad[:5]:
            vendor, raw, before = a.split()[:3]
            print("DIFF", vendor, raw, "after", before)
            if vendor != "AST_LOOP":
                prev = [] if before == "-" else before.split(",")
                kind = "2.3" if vendor == "2.3" else "decode"
                print("--- old\n" + show(tmp, kind, vendor, raw, prev) + "--- new\n" + show(REPO, kind, vendor, raw, prev))
    whole = sum(line.endswith(" 0") for line in old)
    print(f"{len(old)} random packets ({whole} decoded without running out of bytes), {len(bad)} different")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

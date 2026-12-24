"""Old versus new Python on random packets, where several fields change at once.

compare_trees.py changes one byte of a known packet at a time; this varies all of them, with
values that select branches more often than chance would, for every command of a vendor.
Nested lengths rarely fit by chance, so the two notifications that carry RF technology
specific and activation parameters are also built field by field, for every combination of
RF Interface and RF Technology and Mode.

Usage: python tools/random_packets.py [base commit, default 4fd0fb8] [--rounds 400] [--seed 1]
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
VENDORS = ("Nxp", "None", "St")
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
    for mode in MODES:
        for _ in range(rounds):
            yield "6103", f"01{rnd.choice(LIKELY)}{mode}{sized(rnd, 12)}{rnd.choice(LIKELY)}"
        for rf_if in ("00", "01", "02", "03", "06", "80", "90"):
            for _ in range(rounds // 2):
                yield "6105", (f"01{rf_if}{rnd.choice(LIKELY)}{mode}FF{rnd.choice(LIKELY)}{sized(rnd, 12)}"
                               f"{rnd.choice(LIKELY)}{rnd.choice(LIKELY)}{rnd.choice(LIKELY)}{sized(rnd, 6)}")


def cases(tree, rounds, seed):
    """Every command registered in the base tree; both runs see the same list."""
    rnd = random.Random(seed)
    for vendor in VENDORS:
        for header, body in nested(rnd, rounds // 8):
            yield vendor, f"{header}{len(body) // 2:02X}{body}"
        ctrl = importlib.import_module(tree.main.vendor_registry.resolve(vendor).ctrl_module).tbl_nci_ctrl
        for gid, g in (("NCI Core", "0"), ("RF Management", "1"), ("NFCEE Management", "2"), ("Proprietary", "F")):
            for oid, handlers in ctrl.get(gid, {}).items():
                for mt in handlers:
                    for _ in range(rounds):
                        n = rnd.choice((rnd.randrange(8), rnd.randrange(8, 40)))
                        body = "".join(rnd.choice(LIKELY) if rnd.random() < 0.85 else f"{rnd.randrange(256):02X}"
                                       for _ in range(n))
                        raw = f"{MT[mt]}{g}{oid}{n:02X}{body}"
                        yield vendor, raw.lower() if rnd.random() < 0.1 else raw


def worker(root, rounds, seed):
    from probe import Tree
    tree = Tree(root)
    sys.stdout.reconfigure(newline="\n")
    for vendor, raw in cases(tree, rounds, seed):
        out = tree.decode(raw, vendor)
        print(vendor, raw, zlib.crc32(out.encode()), int("too short" in out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", nargs="?", default="4fd0fb8")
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
            vendor, raw = a.split()[:2]
            print("DIFF", vendor, raw)
            print("--- old\n" + show(tmp, "decode", vendor, raw, []) + "--- new\n" + show(REPO, "decode", vendor, raw, []))
    whole = sum(line.endswith(" 0") for line in old)
    print(f"{len(old)} random packets ({whole} decoded without running out of bytes), {len(bad)} different")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

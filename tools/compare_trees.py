"""Prove that the working tree still prints exactly what a base commit prints.

Extracts the base commit into a temporary directory, runs tools/probe.py on both trees
with the same inputs and compares: dispatch tables, every tbl_* (values, order, types),
log-file mode on the real logs, and about 1.5 million packets (every payload byte of
every golden packet replaced by all 256 values, truncated packets, configuration
parameters of every length, and the NCI 2.3 handlers, which are not dispatchable).

golden and fuzz_parity.py compare Python with JS; this compares old Python with new.

Usage: python tools/compare_trees.py [base commit, default 7167c1b] [--tree DIR]
"""
import argparse
import glob
import hashlib
import io
import json
import os
import pickle
import subprocess
import sys
import tarfile
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PROBE = os.path.join(HERE, "probe.py")
SHARDS = max(1, min(8, (os.cpu_count() or 2) - 1))
MAX_SHOWN = 5


def extract(commit, folder):
    data = subprocess.run(["git", "archive", commit], cwd=REPO, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(folder, filter="data")


def golden_corpus(root):
    cases = []
    for path in sorted(glob.glob(os.path.join(root, "Web_ver", "tests", "golden", "*.json"))):
        with open(path, encoding="utf-8") as f:
            cases += [{k: c.get(k) for k in ("vendor", "hex", "prev")} for c in json.load(f)]
    return cases


def probe(root, tmp, name, corpus):
    """Run all shards of one tree in parallel and merge their facts."""
    outs = [os.path.join(tmp, f"{name}{i}.pickle") for i in range(SHARDS)]
    procs = [subprocess.Popen([sys.executable, "-B", PROBE, root, out, str(i), str(SHARDS), corpus])
             for i, out in enumerate(outs)]
    if any([p.wait() for p in procs]):
        raise SystemExit(f"probe failed on {root}")
    facts = {}
    for out in outs:
        with open(out, "rb") as f:
            facts.update(pickle.load(f))
    return facts


def base_facts(commit, base, tmp, corpus):
    """The base commit never changes, so its facts are cached (keyed by commit + probe + corpus)."""
    digest = hashlib.sha256(commit.encode())
    for path in (PROBE, corpus):
        with open(path, "rb") as f:
            digest.update(f.read())
    cache = os.path.join(tempfile.gettempdir(), f"nci_base_facts_{digest.hexdigest()[:16]}.pickle")
    if os.path.exists(cache):
        with open(cache, "rb") as f:
            return pickle.load(f)
    facts = probe(base, tmp, "old", corpus)
    with open(cache + ".tmp", "wb") as f:
        pickle.dump(facts, f)
    os.replace(cache + ".tmp", cache)
    return facts


def show(root, kind, vendor, raw, prev):
    return subprocess.run([sys.executable, "-B", PROBE, root, "--show", kind, vendor, raw, *prev],
                          capture_output=True, encoding="utf-8").stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", nargs="?", default="7167c1b")
    ap.add_argument("--tree", default=REPO)
    args = ap.parse_args()
    started = time.time()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        base = os.path.join(tmp, "base")
        extract(args.base, base)
        corpus = os.path.join(tmp, "corpus.json")
        with open(corpus, "w", encoding="utf-8") as f:
            json.dump(golden_corpus(base), f)
        commit = subprocess.run(["git", "rev-parse", args.base], cwd=REPO, check=True,
                                capture_output=True, text=True).stdout.strip()
        old = base_facts(commit, base, tmp, corpus)
        new = probe(os.path.abspath(args.tree), tmp, "new", corpus)
        count = sum(v for k, v in old.items() if k[0] == "count")
        bad = [k for k in {**old, **new} if old.get(k) != new.get(k)]
        for key in bad[:MAX_SHOWN]:
            if key[0] not in ("decode", "2.3"):
                print("DIFF", key)
                continue
            kind, vendor, prev, raw, pos = key
            if key not in old or key not in new:
                print("DIFF case exists in one tree only:", key)
                continue
            i = next(i for i, (a, b) in enumerate(zip(old[key], new[key])) if a != b)
            if pos is not None:
                raw = f"{raw[:pos]}{i:02X}{raw[pos + 2:]}"
            print(f"DIFF {kind} vendor={vendor} {raw} prev={list(prev)}")
            print("--- old\n" + show(base, kind, vendor, raw, prev) + "--- new\n" + show(args.tree, kind, vendor, raw, prev))
    print(f"{count} packets, {len(old)} facts, {len(bad)} different, {time.time() - started:.0f} s")
    return 1 if bad or count == 0 else 0


if __name__ == "__main__":
    sys.exit(main())

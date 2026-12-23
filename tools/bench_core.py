"""Decoding time per packet, base commit against the working tree.

Times only NFC_NCI_DECODER on the golden packets: in log-file mode decoding is 12-14 % of
the loop, so timing whole files would hide a slower engine. The two trees alternate, each
round in a fresh process.

Usage: python tools/bench_core.py [base commit, default 4fd0fb8]
"""
import json
import os
import statistics
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare_trees import REPO, extract, golden_corpus

ROUNDS = 9
CHILD = """
import sys, os, io, json, time, contextlib
sys.path.insert(0, sys.argv[1])
from nci_decoder import Decoder_Main as D
cases = [(c["vendor"], c["hex"].replace(" ", "").upper()) for c in json.load(open(sys.argv[2]))]
def once():
    with contextlib.redirect_stdout(io.StringIO()):
        for vendor, raw in cases:
            try: D.NFC_NCI_DECODER(len(raw) // 2, raw, vendor, "None", 1)
            except KeyError: pass
once()
t = time.perf_counter()
for _ in range(10): once()
print((time.perf_counter() - t) / 10 / len(cases) * 1e6)
"""


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "4fd0fb8"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        extract(base, os.path.join(tmp, "base"))
        corpus = os.path.join(tmp, "corpus.json")
        with open(corpus, "w") as f:
            json.dump(golden_corpus(REPO), f)
        times = {"old": [], "new": []}
        for _ in range(ROUNDS):
            for name, root in (("old", os.path.join(tmp, "base")), ("new", REPO)):
                out = subprocess.run([sys.executable, "-B", "-c", CHILD, root, corpus],
                                     check=True, capture_output=True, text=True).stdout
                times[name].append(float(out))
    for name, t in times.items():
        print(f"{name}: median {statistics.median(t):.1f} us/packet (min {min(t):.1f}, max {max(t):.1f})")
    print(f"new/old {statistics.median(times['new']) / statistics.median(times['old']):.2f}")


if __name__ == "__main__":
    main()

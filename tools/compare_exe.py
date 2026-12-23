"""Compare a new exe with an old one: same screens, same _d.txt files, and start-up speed.

Usage: python tools/compare_exe.py OLD.exe NEW.exe [--rounds 9]

Both get the same typed input in separate temporary folders. Ignored: the menu's random
kaomoji, and process IDs and source line numbers in a traceback. The speed test decodes the real ST log, alternating the two.
"""
import argparse
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe import REAL_LOGS

SAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "Web_ver", "tests", "log_golden").replace("\\", "/")
PACKETS = ["20 00 01 01", "0x40,0x00,0x01,0x00", "2002050102020101", "20020401000101", "6105050102", "600",
           "zz12", "", "2F020101", "20FF00", "000C010203", "0004F0000000185B", "0004F000000018FF", "6F1C00"]


def config(vendor, filt="remain_all"):
    return json.dumps({"vendor": vendor, "chip_model": "None", "filter": filt})


def logs(*names):
    return [n for n in names] + ["-1"]


SCENARIOS = {   # name: (config.json content or None, typed lines)
    "Nxp logs": (config("Nxp"), ["1"] + logs(*[p for p, v, _ in REAL_LOGS if v == "Nxp"],
                                             SAMPLES + "/nxp_sample.log") + ["3"]),
    "ST logs": (config("St"), ["1"] + logs(*[p for p, v, _ in REAL_LOGS if v == "St"],
                                           SAMPLES + "/st_sample.log") + ["3"]),
    "folder, filter": (config("Nxp", "NFC enabling"), ["1", SAMPLES, "-1", "3"]),
    "typed keyword": (config("None", "None"), ["1", SAMPLES + "/st_sample.log", "St", "", "-1", "3"]),
    "packets Nxp": (config("Nxp"), ["2"] + PACKETS + ["-1", "3"]),
    "packets forum": (config("None"), ["2"] + PACKETS + ["-1", "3"]),
    "wrong input": (config("Nxp"), ["x", "", "r", "1", "no/such/file.log", "-1", "3"]),
    "no config": (None, ["2", "20000101", "-1", "3"]),
    "broken config": ("{", ["2", "20000101", "-1", "3"]),
    "input ends early": (config("Nxp"), ["2", "20000101"]),
}


def run(exe, folder, typed):
    r = subprocess.run([exe], input="".join(t + "\n" for t in typed).encode(), cwd=folder, capture_output=True)
    files = {}
    for root, _, names in os.walk(folder):
        for n in names:
            with open(os.path.join(root, n), "rb") as f:
                files[os.path.relpath(os.path.join(root, n), folder)] = f.read()
    screen = re.sub(rb"3: Exit[^\n]*?Support NCI", b"3: Exit Support NCI", r.stdout)
    errors = re.sub(rb"PYI-\d+|line \d+", b"N", r.stderr)    # process ID, source line in a traceback
    return {"exit code": r.returncode, "screen": screen, "errors": errors, "files": files}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--rounds", type=int, default=9)
    args = ap.parse_args()
    exes = {"old": os.path.abspath(args.old), "new": os.path.abspath(args.new)}
    for name, path in exes.items():
        with open(path, "rb") as f:
            data = f.read()
        print(f"{name}: {path}\n     {len(data)} bytes, SHA-256 {hashlib.sha256(data).hexdigest()}")
    failed = 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        def folder(label, content):
            path = os.path.join(tmp, label)
            os.makedirs(path, exist_ok=True)
            if content is not None:
                with open(os.path.join(path, "config.json"), "w") as f:
                    f.write(content)
            return path

        for i, (title, (content, typed)) in enumerate(SCENARIOS.items()):
            got = {n: run(exe, folder(f"{n}{i}", content), typed) for n, exe in exes.items()}
            different = [k for k in got["old"] if got["old"][k] != got["new"][k]]
            failed += bool(different)
            outputs = sum(n.endswith("_d.txt") for n in got["new"]["files"])
            print(f"{'FAIL ' + str(different) if different else 'same'}  {title}: "
                  f"{outputs} output file(s), {len(got['new']['screen'])} screen bytes, exit {got['new']['exit code']}")
        st = next(p for p, v, _ in REAL_LOGS if v == "St")
        times = {"old": [], "new": []}
        for r in range(args.rounds):
            for name in ("old", "new") if r % 2 else ("new", "old"):
                where = folder("speed_" + name, config("St"))
                started = time.perf_counter()
                run(exes[name], where, ["1", st, "-1", "3"])
                times[name].append(time.perf_counter() - started)
    for name, t in times.items():
        print(f"{name}: median {statistics.median(t):.2f} s (min {min(t):.2f}, max {max(t):.2f}, {len(t)} runs)")
    print(f"time {statistics.median(times['new']) / statistics.median(times['old']) - 1:+.1%}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

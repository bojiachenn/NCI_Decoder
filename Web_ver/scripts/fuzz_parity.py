"""Python / web parity fuzz for truncated and boundary packets.

The golden tests only compare the packets listed in Docs/ and tests/golden_inputs/.
This tool derives many more inputs from that corpus and checks that the Python
decoder and the JS port print the same text for all of them:

  * every golden NCI packet truncated to each shorter payload length (length byte
    fixed up), plus one with an extra trailing 00 byte;
  * every golden HDLL frame truncated to each shorter body (13-bit length fixed up);
  * every parameter of each golden CORE_SET_CONFIG_CMD / CORE_GET_CONFIG_RSP with its
    Len shortened to 1..Len-1 and lengthened to Len+1 (value bytes dropped / 00
    appended, packet length fixed up), so each value parser sees too-short and
    too-long values inside an otherwise well-formed packet;
  * a few hand-made boundary inputs (empty, odd length, non-hex, header only, ...).

Each case is decoded with the cross-packet state of its golden "prev" packets, both
in Python (same helpers as gen_golden.py) and in JS (via vitest, see RUNNER below).

Usage (from the repo root or Web_ver/; needs Node.js + `npm install` in Web_ver/):
    python Web_ver/scripts/fuzz_parity.py            # exit 1 if anything differs
    python Web_ver/scripts/fuzz_parity.py --show 5   # also print the first 5 diffs

Artefacts go to Web_ver/fuzz_out/ (git-ignored): cases.json, py_out.json,
js_out.json, mismatches.json.

Limits: inputs only come from the golden corpus, so branches without a golden
example are not exercised; mode 1 (file mode: raw echoed in the title line) is not
compared. "Python raises KeyError" for an unknown command is expected (the CLI
reports it) and counted separately, but only when the web decoder reports the same
command as not found; any other Python exception is a failure.
"""
import argparse
import difflib
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(WEB, "fuzz_out")
sys.path.insert(0, HERE)
import gen_golden as gg  # noqa: E402  (sets up sys.path and imports the decoder)

HAND = ["", "2", "20", "2000", "200", "ZZ0000", "000000", "000001AA", "010002AABB",
        "6F3600", "6F3500", "6F360115", "2F3F00", "2F0000", "20020201A0", "200301A0",
        "20030201A0", "4F0000", "6100", "00", "200000", "000000AA"]

RUNNER = r"""
import fs from 'node:fs';
import { createContext } from '../src/core/context.js';
import { decodePacket } from '../src/core/decoder.js';
import { resolveVendor } from '../src/core/registry.js';
import { renderText } from '../src/render/text.js';
const D = new URL('./', import.meta.url);
test('fuzz parity: JS side', () => {
  const cases = JSON.parse(fs.readFileSync(new URL('cases.json', D), 'utf8'));
  const res = cases.map((c) => {
    try {
      const ctx = createContext(resolveVendor(c.vendor));
      for (const p of c.prev) decodePacket(p, ctx, 2);
      return { hex: c.hex, output: renderText(decodePacket(c.hex, ctx, 2)), error: null };
    } catch (e) { return { hex: c.hex, output: '', error: String(e) }; }
  });
  fs.writeFileSync(new URL('js_out.json', D), JSON.stringify(res));
});
"""

JS_NOT_FOUND = "Error: control code not found"  # decoder.js, unknown GID/OID/MT
PY_NOT_FOUND = "<< ERROR_NOT_FOUND >>"           # Decoder_Main.py, printed only when the dispatch lookup fails

CONFIG = """export default { test: { include: ['fuzz_out/*.vt.js'], globals: true } };
"""


def config_params(raw, vendor):
    """Split a CORE_SET_CONFIG_CMD (20 02) / CORE_GET_CONFIG_RSP (40 03) payload into
    (offset of the Len octet, Len) pairs, the way the handlers walk it: the NXP package
    reads A0xx / A1xx as 2-octet IDs, the forum package always reads 1 octet. None if
    the packet is not one of these or the walk does not end exactly at the payload end."""
    if raw[0:4] == "2002":
        p = 6
    elif raw[0:4] == "4003":
        p = 8                                   # Status octet first
    else:
        return None
    if len(raw) < p + 2:
        return None
    nxp = vendor.lower() == "nxp"
    params = []
    n, p = int(raw[p:p + 2], 16), p + 2       # p: first parameter ID
    for _ in range(n):
        p += 4 if nxp and raw[p:p + 2] in ("A0", "A1") else 2
        if p + 2 > len(raw):
            return None
        m = int(raw[p:p + 2], 16)
        params.append((p, m))
        p += 2 + 2 * m
    return params if p == len(raw) and params else None


def gen_cases():
    cases, seen = [], set()

    def add(vendor, hx, prev=(), tag=""):
        key = (vendor, tuple(prev), hx)
        if key not in seen:
            seen.add(key)
            cases.append({"vendor": vendor, "hex": hx, "prev": list(prev), "tag": tag})

    for f in sorted(glob.glob(os.path.join(WEB, "tests", "golden", "*.json"))):
        for c in json.load(open(f, encoding="utf-8")):
            raw = c["hex"].replace(" ", "").upper()
            vendor, prev = c["vendor"], c.get("prev") or []
            if len(raw) < 6 or not re.fullmatch(r"[0-9A-F]*", raw) or len(raw) % 2:
                continue
            n = len(raw) // 2
            pl = int(raw[4:6], 16)
            if pl == n - 3:
                for length in range(pl):
                    add(vendor, raw[0:4] + "%02X" % length + raw[6:6 + 2 * length], prev, "trunc")
                if pl < 255:
                    add(vendor, raw[0:4] + "%02X" % (pl + 1) + raw[6:] + "00", prev, "extra")
                for p, m in config_params(raw, vendor) or []:
                    head, tail = raw[6:p], raw[p + 2 + 2 * m:]
                    val = raw[p + 2:p + 2 + 2 * m]
                    for k in list(range(1, m)) + [m + 1]:
                        body = head + "%02X" % k + (val + "00")[:2 * k] + tail
                        if len(body) // 2 <= 255:
                            add(vendor, raw[0:4] + "%02X" % (len(body) // 2) + body, prev, "param_len")
            elif (((int(raw[0:2], 16) & 0x1F) << 8) | int(raw[2:4], 16)) == n - 4:
                hi = int(raw[0:2], 16) & 0xE0
                body, crc = raw[4:-4], raw[-4:]
                for length in range(len(body) // 2):
                    head = "%02X%02X" % (hi | ((length >> 8) & 0x1F), length & 0xFF)
                    add(vendor, head + body[:2 * length] + crc, prev, "hdll_trunc")
    for vendor in ("Nxp", "None"):
        for hx in HAND:
            add(vendor, hx, (), "hand")
    return cases


def run_python(cases):
    snap = gg._snapshot()
    res = []
    for c in cases:
        gg._restore(snap)
        for p in c["prev"]:
            gg._run(p, c["vendor"])
        out, err = gg._run(c["hex"], c["vendor"])
        res.append({"output": out, "error": err})
    gg._restore(snap)
    return res


def run_js(cases):
    out_path = os.path.join(OUT, "js_out.json")
    if os.path.exists(out_path):
        os.remove(out_path)  # never compare against a previous run's results
    with open(os.path.join(OUT, "fuzz.vt.js"), "w", encoding="utf-8") as f:
        f.write(RUNNER)
    with open(os.path.join(OUT, "vitest.config.mjs"), "w", encoding="utf-8") as f:
        f.write(CONFIG)
    npx = "npx.cmd" if os.name == "nt" else "npx"
    r = subprocess.run([npx, "vitest", "run", "--config", "fuzz_out/vitest.config.mjs"],
                       cwd=WEB, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.exit("vitest failed:\n" + r.stdout[-3000:] + r.stderr[-3000:])
    if not os.path.exists(out_path):
        sys.exit("vitest passed but wrote no js_out.json (runner not executed?):\n" + r.stdout[-3000:])
    js = json.load(open(out_path, encoding="utf-8"))
    # every case must come back, in order: a short or shifted list would make zip() skip cases
    if len(js) != len(cases) or any(j.get("hex") != c["hex"] for j, c in zip(js, cases)):
        sys.exit(f"js_out.json does not match cases.json ({len(js)} results for {len(cases)} cases)")
    return js


def normalize(text):
    """Same cosmetic normalisation as tests/golden.test.js normalizeOutput()."""
    lines = [re.sub(r" {2,}", " ", re.sub(r"[()]", "", l)).rstrip() for l in text.split("\n")]
    return re.sub(r"\n+$", "", "\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--show", type=int, default=0, help="print the first N mismatches as diffs")
    args = ap.parse_args()
    # decoder output contains non-cp950 characters (e.g. "µ"); don't crash --show when piped on Windows
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    os.makedirs(OUT, exist_ok=True)
    cases = gen_cases()
    json.dump(cases, open(os.path.join(OUT, "cases.json"), "w", encoding="utf-8"))
    py = run_python(cases)
    json.dump(py, open(os.path.join(OUT, "py_out.json"), "w", encoding="utf-8"), ensure_ascii=False)
    js = run_js(cases)

    stats = {"cases": len(cases), "exact": 0, "normalized": 0, "mismatch": 0,
             "py_keyerror": 0, "py_raises_other": 0, "js_throws": 0}
    bad = []
    for c, p, j in zip(cases, py, js):
        if j["error"]:
            stats["js_throws"] += 1
            bad.append({"case": c, "py": p, "js": j, "kind": "js_throws"})
        elif p["error"]:
            # expected only for a dispatch miss in both decoders (not a KeyError inside a handler)
            not_found = (p["error"].startswith("KeyError") and PY_NOT_FOUND in p["output"]
                         and JS_NOT_FOUND in j["output"])
            kind = "py_keyerror" if not_found else "py_raises_other"
            stats[kind] += 1
            if kind != "py_keyerror":
                bad.append({"case": c, "py": p, "js": j, "kind": kind})
        elif p["output"] == j["output"]:
            stats["exact"] += 1
        elif normalize(p["output"]) == normalize(j["output"]):
            stats["normalized"] += 1
        else:
            stats["mismatch"] += 1
            bad.append({"case": c, "py": p, "js": j, "kind": "mismatch"})
    json.dump(bad, open(os.path.join(OUT, "mismatches.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(json.dumps(stats, indent=1))
    print("(py_keyerror = unknown command in both decoders, expected; normalized = differs only in spacing/parens)")
    for b in bad[:args.show]:
        c = b["case"]
        print(f"\n== {b['kind']}: [{c['vendor']}] {c['hex']}" + (f" after {c['prev']}" if c["prev"] else ""))
        if b["py"]["error"]:
            print("   python raised:", b["py"]["error"])
        for line in difflib.unified_diff(b["py"]["output"].splitlines(), b["js"]["output"].splitlines(),
                                         "python", "js", lineterm="", n=1):
            print("  ", line)
    if bad:
        print(f"\n{len(bad)} problem case(s), see {os.path.relpath(os.path.join(OUT, 'mismatches.json'))}")
        sys.exit(1)


if __name__ == "__main__":
    main()

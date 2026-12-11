"""Which Python decoder code does the golden corpus never execute?

The golden tests and fuzz_parity.py only compare packets derived from the golden
corpus, so a branch no golden case reaches is not checked against the web decoder
at all. This report lists those lines and one-sided branches, so new golden cases
(tests/golden_inputs/*.json) can be added for them.

Measured with sys.monitoring (Python >= 3.12): LINE events for line coverage and
BRANCH events for every conditional jump, including `and`/`or` short-circuits,
ternaries and loops that never run / always run. `global` statements and
docstrings are not executable code, so they are never reported.

Scope: Decoder_Main.py, strict_hex.py, nfc_forum_2_0_pkg/ and Nxp_pkg/ (lookup
tables in __table__.py excluded). Each golden case runs with its "prev" packets,
exactly like gen_golden.py, in mode 2.

Usage (from the repo root or Web_ver/):
    python Web_ver/scripts/golden_coverage.py              # summary + every gap
    python Web_ver/scripts/golden_coverage.py --summary    # per-file numbers only
    python Web_ver/scripts/golden_coverage.py extra.json   # also run candidate cases
                                                            # ([{"vendor","hex","prev"}])
Report only; always exits 0. Some gaps are dead code by design (see the latest
test_reports/*golden_coverage* report), e.g. READ_OPTION_* AST_LOOP branches.
"""
import argparse
import collections
import dis
import glob
import inspect
import json
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_golden as gg  # noqa: E402  (sets up sys.path and imports the decoder)

SRC = os.path.join(gg.REPO, "nci_decoder")
FILES = ["Decoder_Main.py", "strict_hex.py"] + [
    os.path.relpath(p, SRC) for pkg in ("nfc_forum_2_0_pkg", "Nxp_pkg")
    for p in sorted(glob.glob(os.path.join(SRC, pkg, "*.py")))
    if os.path.basename(p) != "__table__.py"]
BRANCH_OPS = ("POP_JUMP_IF_", "FOR_ITER", "JUMP_IF_")

M = sys.monitoring
TOOL = M.COVERAGE_ID
lines_hit = collections.defaultdict(set)     # filename -> {line}
dests = collections.defaultdict(set)         # (filename, qualname, firstlineno, offset) -> {dest offset}


def _key(code, offset):
    return (os.path.normcase(code.co_filename), code.co_qualname, code.co_firstlineno, offset)


def _on_line(code, line):
    lines_hit[os.path.normcase(code.co_filename)].add(line)


def _on_branch(code, offset, dest):
    dests[_key(code, offset)].add(dest)


def run(cases):
    M.use_tool_id(TOOL, "golden_coverage")
    try:
        M.register_callback(TOOL, M.events.LINE, _on_line)
        if hasattr(M.events, "BRANCH_LEFT"):      # Python >= 3.14 splits BRANCH
            ev = M.events.BRANCH_LEFT | M.events.BRANCH_RIGHT
            M.register_callback(TOOL, M.events.BRANCH_LEFT, _on_branch)
            M.register_callback(TOOL, M.events.BRANCH_RIGHT, _on_branch)
        else:
            ev = M.events.BRANCH
            M.register_callback(TOOL, M.events.BRANCH, _on_branch)
        snap = gg._snapshot()
        M.set_events(TOOL, M.events.LINE | ev)
        for c in cases:
            gg._restore(snap)
            for p in c.get("prev") or []:
                gg._run(p, c["vendor"])
            gg._run(c["hex"], c["vendor"])
        M.set_events(TOOL, 0)
        gg._restore(snap)
    finally:
        M.free_tool_id(TOOL)


def _codes(co):
    for k in co.co_consts:
        if isinstance(k, types.CodeType):
            yield k
            yield from _codes(k)


def analyse(rel):
    path = os.path.join(SRC, rel)
    src = open(path, encoding="utf-8").read()
    text = src.splitlines()
    top = compile(src, path, "exec")    # same file name/line numbers as the imported module
    fname = os.path.normcase(path)
    hit = lines_hit.get(fname, set())
    n_lines = n_br = 0
    gaps = []                             # (line, qualname, description)
    for co in _codes(top):
        if not co.co_flags & inspect.CO_OPTIMIZED:
            continue                      # class body: runs at import time, before measuring
        exe = {ln for _, _, ln in co.co_lines() if ln and ln != co.co_firstlineno}
        if not exe:
            continue                      # genexpr / lambda on its parent's line: counted there
        n_lines += len(exe)
        ran = bool(exe & hit)
        if not ran:
            gaps.append((co.co_firstlineno, co.co_qualname, f"never executed ({len(exe)} lines)"))
        else:
            missed = sorted(exe - hit)
            for ln in missed:
                gaps.append((ln, co.co_qualname, "line not run | " + text[ln - 1].strip()[:80]))
        for ins in dis.get_instructions(co):
            if not ins.opname.startswith(BRANCH_OPS):
                continue
            n_br += 1
            d = dests.get((fname, co.co_qualname, co.co_firstlineno, ins.offset), set())
            if not ran or len(d) >= 2:
                continue
            pos = ins.positions
            if pos.lineno and pos.lineno in hit and pos.lineno == pos.end_lineno:
                seg = text[pos.lineno - 1][pos.col_offset:pos.end_col_offset]
            else:
                seg = text[(pos.lineno or 1) - 1].strip()
            if not d:
                what = "branch never reached"
                if pos.lineno not in hit:
                    continue              # its line is already reported as not run
            else:
                what = "only " + ("jumped" if ins.jump_target in d else "fell through")
            gaps.append((pos.lineno or 0, co.co_qualname, f"{ins.opname} {what} | {seg.strip()[:80]}"))
    n_gap_lines = sum(1 for g in gaps if g[2].startswith("line"))
    n_gap_lines += sum(int(g[2].split("(")[1].split()[0]) for g in gaps if g[2].startswith("never"))
    n_gap_br = sum(1 for g in gaps if "branch" in g[2] or "only " in g[2])
    return n_lines, n_gap_lines, n_br, n_gap_br, sorted(set(gaps))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("extra", nargs="*", help="extra input files to run as well ([{vendor, hex, prev}])")
    ap.add_argument("--summary", action="store_true", help="per-file numbers only")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    cases = []
    for f in sorted(glob.glob(os.path.join(HERE, "..", "tests", "golden", "*.json"))) + args.extra:
        cases += json.load(open(f, encoding="utf-8"))
    run(cases)

    total = [0, 0, 0, 0]
    details = []
    print(f"{len(cases)} cases\n{'file':<40}{'lines':>7}{'missed':>8}{'branches':>10}{'one-sided':>11}")
    for rel in FILES:
        nl, ml, nb, mb, gaps = analyse(rel)
        total = [a + b for a, b in zip(total, (nl, ml, nb, mb))]
        print(f"{rel.replace(os.sep, '/'):<40}{nl:>7}{ml:>8}{nb:>10}{mb:>11}")
        details += [(rel, g) for g in gaps]
    nl, ml, nb, mb = total
    print(f"{'TOTAL':<40}{nl:>7}{ml:>8}{nb:>10}{mb:>11}   "
          f"(lines {100 * (nl - ml) / nl:.1f}%, branches both ways {100 * (nb - mb) / nb:.1f}%)")
    if not args.summary and details:
        print("\nGaps (file:line function - what):")
        for rel, (ln, qn, what) in details:
            print(f"  {rel.replace(os.sep, '/')}:{ln} {qn} - {what}")


if __name__ == "__main__":
    main()

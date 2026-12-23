"""Which Python decoder code does the golden corpus never execute?

The golden tests and fuzz_parity.py only compare packets derived from the golden
corpus, so a branch no golden case reaches is not checked against the web decoder
at all. This report lists those lines and branches, so new golden cases
(tests/golden_inputs/*.json) can be added for them.

Measured with sys.monitoring: LINE events for line coverage and BRANCH events
(BRANCH_LEFT/BRANCH_RIGHT on Python >= 3.14) for every conditional jump,
including `and`/`or` short-circuits, ternaries, conditions inside generator
expressions and loops that never run / always run. Each branch is "both" (both
directions taken), "one side" or "unreached" (never evaluated); the branch
percentage is both / all. `global` statements and docstrings are not executable
code, so they are never reported. Verified on Python 3.13; 3.12 and 3.14 use the
same code path (no version-specific dis attributes).

Scope: the shared modules in nci_decoder/, nfc_forum_2_0_pkg/ and Nxp_pkg/ (lookup
tables in __table__.py excluded). Rows of a declarative field table are data, so a row
no golden case reaches is NOT reported here; tools/compare_trees.py covers those. Each golden case runs with its "prev" packets,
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
SHARED = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SRC, "*.py"))
                if not os.path.basename(p).startswith("__"))    # includes any new shared engine module
FILES = SHARED + [
    os.path.relpath(p, SRC) for pkg in ("nfc_forum_2_0_pkg", "Nxp_pkg")
    for p in sorted(glob.glob(os.path.join(SRC, pkg, "*.py")))
    if os.path.basename(p) != "__table__.py"]
BRANCH_OPS = ("POP_JUMP_IF_", "FOR_ITER", "JUMP_IF_")

M = sys.monitoring
TOOL = M.COVERAGE_ID
lines_hit = collections.defaultdict(set)     # filename -> {line}
dests = collections.defaultdict(set)         # (filename, qualname, firstlineno, offset) -> {dest offset}
ran_codes = set()                            # (filename, qualname, firstlineno) with a recorded branch


def _key(code, offset):
    return (os.path.normcase(code.co_filename), code.co_qualname, code.co_firstlineno, offset)


def _on_line(code, line):
    lines_hit[os.path.normcase(code.co_filename)].add(line)


def _on_branch(code, offset, dest):
    k = _key(code, offset)
    dests[k].add(dest)
    ran_codes.add(k[:3])


def run(cases):
    if hasattr(M.events, "BRANCH_LEFT"):          # Python >= 3.14 splits BRANCH
        branch_events = [M.events.BRANCH_LEFT, M.events.BRANCH_RIGHT]
    else:
        branch_events = [M.events.BRANCH]
    registered = [M.events.LINE] + branch_events
    snap = gg._snapshot()
    M.use_tool_id(TOOL, "golden_coverage")
    try:
        M.register_callback(TOOL, M.events.LINE, _on_line)
        for ev in branch_events:
            M.register_callback(TOOL, ev, _on_branch)
        mask = 0
        for ev in registered:
            mask |= ev
        M.set_events(TOOL, mask)
        for c in cases:
            gg._restore(snap)
            for p in c.get("prev") or []:
                gg._run(p, c["vendor"])
            gg._run(c["hex"], c["vendor"])
    finally:
        # free_tool_id alone leaves events and callbacks active
        M.set_events(TOOL, 0)
        for ev in registered:
            M.register_callback(TOOL, ev, None)
        M.free_tool_id(TOOL)
        gg._restore(snap)


def _codes(co):
    for k in co.co_consts:
        if isinstance(k, types.CodeType):
            yield k
            yield from _codes(k)


Gap = collections.namedtuple("Gap", "line qualname kind text")
# kind: "func" (never executed), "line" (line not run), "one_side", "unreached"


def analyse(rel):
    path = os.path.join(SRC, rel)
    src = open(path, encoding="utf-8").read()
    text = src.splitlines()
    top = compile(src, path, "exec")    # same file name/line numbers as the imported module
    fname = os.path.normcase(path)
    hit = lines_hit.get(fname, set())
    st = collections.Counter()
    gaps = []
    for co in _codes(top):
        if not co.co_flags & inspect.CO_OPTIMIZED:
            continue                      # class body: runs at import time, before measuring
        exe = {ln for _, _, ln in co.co_lines() if ln and ln != co.co_firstlineno}
        if exe:
            ran = bool(exe & hit)
            st["lines"] += len(exe)
            if not ran:
                st["missed"] += len(exe)
                gaps.append(Gap(co.co_firstlineno, co.co_qualname, "func", f"never executed ({len(exe)} lines)"))
            else:
                for ln in sorted(exe - hit):
                    st["missed"] += 1
                    gaps.append(Gap(ln, co.co_qualname, "line", "line not run | " + text[ln - 1].strip()[:80]))
        else:                             # genexpr / lambda on its parent's line
            ran = co.co_firstlineno in hit or (fname, co.co_qualname, co.co_firstlineno) in ran_codes
        ins_list = list(dis.get_instructions(co))
        for i, ins in enumerate(ins_list):
            if not ins.opname.startswith(BRANCH_OPS):
                continue
            st["branches"] += 1
            fall = ins_list[i + 1].offset if i + 1 < len(ins_list) else None   # fall-through target
            d = dests.get((fname, co.co_qualname, co.co_firstlineno, ins.offset), set())
            pos = ins.positions
            ln = pos.lineno or 0
            if len(d) >= 2:
                st["both"] += 1
                continue
            if not d:
                st["unreached"] += 1
                if ran and ln in hit:     # otherwise its line / function is already listed
                    gaps.append(Gap(ln, co.co_qualname, "unreached",
                                    f"{ins.opname} never evaluated | {_segment(text, pos)}"))
                continue
            st["one_side"] += 1
            side = "fell through" if fall in d else "jumped"
            gaps.append(Gap(ln, co.co_qualname, "one_side", f"{ins.opname} only {side} | {_segment(text, pos)}"))
    return st, sorted(set(gaps))


def _segment(text, pos):
    if pos.lineno and pos.lineno == pos.end_lineno and pos.col_offset is not None:
        seg = text[pos.lineno - 1][pos.col_offset:pos.end_col_offset]
    else:
        seg = text[(pos.lineno or 1) - 1]
    return seg.strip()[:80]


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

    cols = ("lines", "missed", "branches", "both", "one_side", "unreached")
    total = collections.Counter()
    details = []
    print(f"{len(cases)} cases\n{'file':<40}" + "".join(f"{c:>10}" for c in cols))
    for rel in FILES:
        st, gaps = analyse(rel)
        total.update(st)
        print(f"{rel.replace(os.sep, '/'):<40}" + "".join(f"{st[c]:>10}" for c in cols))
        details += [(rel, g) for g in gaps]
    print(f"{'TOTAL':<40}" + "".join(f"{total[c]:>10}" for c in cols))
    print(f"lines {100 * (total['lines'] - total['missed']) / total['lines']:.1f}%, "
          f"branches with both directions {100 * total['both'] / total['branches']:.1f}%")
    if not args.summary and details:
        print("\nGaps (file:line function - what):")
        for rel, g in details:
            print(f"  {rel.replace(os.sep, '/')}:{g.line} {g.qualname} - {g.text}")


if __name__ == "__main__":
    main()

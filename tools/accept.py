"""Acceptance check for every refactoring step. Fails if any check fails.

    python tools/accept.py [--kept REF] [--quick]

--quick skips the comparisons of old and new Python and fuzz_parity (use it between commits).
vitest reads stored JSON and never runs Python: what protects the Python code is that the
four generators, rerun here, reproduce the committed files exactly.
Independent checks run at the same time; compare_trees runs alone, it uses every core.
"""
import argparse
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(REPO, "Web_ver")
GENERATORS = ["export_tables", "gen_ctrl_spec", "gen_golden", "gen_log_golden"]
FUZZ_CASES = 15344      # at 4fd0fb8; fewer means cases were lost
NPX = shutil.which("npx")


def run(title, cmd, cwd=REPO, env=None, check=None):
    started = time.time()
    r = subprocess.run(cmd, cwd=cwd, env={**os.environ, "PYTHONIOENCODING": "utf-8", **(env or {})},
                       capture_output=True, encoding="utf-8", errors="replace")
    problem = f"exit code {r.returncode}" if r.returncode else check(r.stdout) if check else None
    print(f"{'FAIL' if problem else 'ok  '} {title} ({time.time() - started:.0f} s)", flush=True)
    if problem:
        print(problem, (r.stdout + r.stderr)[-6000:], sep="\n", flush=True)
        raise SystemExit(1)
    return r.stdout


def together(*checks):
    """Run independent checks (argument tuples of run) at the same time; let all of them finish."""
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(run, *args, **kwargs) for args, kwargs in checks]
    if any(job.exception() for job in jobs):
        sys.exit(1)


def check(*args, **kwargs):
    return args, kwargs


def fuzz_problem(out):
    counts = {k: int(v) for k, v in re.findall(r'"(\w+)": (\d+)', out)}
    total = sum(counts.get(k, 0) for k in ("exact", "normalized", "mismatch", "py_keyerror", "py_raises_other"))
    if counts.get("mismatch") != 0 or counts.get("py_raises_other") != 0 or counts.get("js_throws") != 0:
        return f"parity broken: {counts}"
    if total < FUZZ_CASES:
        return f"only {total} fuzz cases, expected at least {FUZZ_CASES}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kept", metavar="REF")
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    py = [sys.executable, "-B"]
    together(*[check(name, py + [f"Web_ver/scripts/{name}.py"]) for name in GENERATORS])
    # git diff, not git status: rewritten files may differ in line endings only
    run("generated files unchanged", ["git", "diff", "--exit-code", "--", "Web_ver/src", "Web_ver/tests"])
    checks = [check("pytest", py + ["-m", "pytest", "-q", "-p", "no:cacheprovider"]),
              check("vitest", [NPX, "vitest", "run"], cwd=WEB),
              check("vitest with log packets", [NPX, "vitest", "run", "tests/decodeLog.test.js"], cwd=WEB,
                    env={"LOG_GOLDEN_PACKETS": "1"})]
    if args.kept:
        checks.append(check("functions, docstrings, comments kept", py + ["tools/code_stats.py", "--kept", args.kept]))
    if not args.quick:
        checks.append(check("old vs new Python, random packets", py + ["tools/random_packets.py"]))
        checks.append(check("fuzz_parity", py + ["Web_ver/scripts/fuzz_parity.py"], check=fuzz_problem))
    together(*checks)
    if not args.quick:
        print(run("old vs new Python", py + ["tools/compare_trees.py"]).strip())
    print(run("code lines", py + ["tools/code_stats.py"]).rstrip())


if __name__ == "__main__":
    main()

"""Measure and guard the refactoring.

    python tools/code_stats.py                 lines of Python code per package
    python tools/code_stats.py --kept REF      every function, docstring and comment of REF
                                               must still exist (same package, any place;
                                               a table comment may live on in the 2.0 table
                                               the package derives from)
Code lines exclude comments, docstrings and blank lines.
"""
import argparse
import ast
import collections
import glob
import io
import os
import re
import subprocess
import sys
import tokenize

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Private helpers (not commands) that the shared engine fields.py replaced.
REPLACED = {("nfc_forum_2_0_pkg", name) for name in (
    "_ShortField", "_SubRaw", "_with_sub",                             # ShortField, SubReader, Reader.sub
    "__init__", "remaining", "read",                                   # methods of _SubRaw
    "len_field", "hex_field", "raw_params", "routing_value", "info_value")}     # nested functions
# Comments that were no longer true after the refactoring and have been rewritten.
OUTDATED = {("template_pkg", "comment", text) for text in (
    "# vendor packages need zero overrides to start; see Nxp_pkg/__table__.py for",
    "# an example of a heavily-overridden table (kept as-is, not a pattern to copy",
    "# by default - it predates this template and duplicates far more than it", "# needs to).")}
RENAMED = {"_SubRaw": "SubReader"}      # inside docstrings
NOT_CODE = (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER)


def group(path):
    parts = path.split("/")
    return parts[1] if len(parts) == 3 else "core"


def sources(ref=None):
    """{path: source} of the decoder at a git ref, or of the working tree."""
    if ref is None:
        paths = ["Decoder.py", "log_profiles.py"] + glob.glob("nci_decoder/**/*.py", root_dir=REPO, recursive=True)
        out = {}
        for p in paths:
            with open(os.path.join(REPO, p), encoding="utf-8") as f:
                out[p.replace(os.sep, "/")] = f.read()
        return out
    git = ["git", "-C", REPO]
    names = subprocess.run(git + ["ls-tree", "-r", "--name-only", ref, "Decoder.py", "log_profiles.py", "nci_decoder"],
                           check=True, capture_output=True, encoding="utf-8").stdout.split()
    return {p: subprocess.run(git + ["show", f"{ref}:{p}"], check=True, capture_output=True, encoding="utf-8").stdout
            for p in names if p.endswith(".py")}


def tokens(src):
    return tokenize.generate_tokens(io.StringIO(src).readline)


def code_lines(src):
    lines = set()
    for t in tokens(src):
        if t.type not in NOT_CODE:
            lines.update(range(t.start[0], t.end[0] + 1))
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            lines.difference_update(range(node.lineno, node.end_lineno + 1))
    return len(lines)


def squeeze(text):
    for old, new in RENAMED.items():
        text = re.sub(rf"\b{old}\b", new, text)
    return re.sub(r"\s+", " ", text).strip()


def kept_items(srcs):
    items = collections.Counter()
    for path, src in srcs.items():
        pkg = group(path)
        tree = ast.parse(src)
        replaced_docs = {id(node.body[0]) for node in ast.walk(tree)
                         if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and (pkg, node.name) in REPLACED}
        for node in ast.walk(tree):
            if id(node) in replaced_docs:
                continue
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                items[pkg, "text", squeeze(node.value.value)] += 1
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                if (pkg, node.name) in REPLACED:
                    continue
                items[pkg, "function", node.name] += 1
                if ast.get_docstring(node):
                    items[pkg, "docstring", node.name + ": " + squeeze(ast.get_docstring(node))] += 1
        for t in tokens(src):
            if t.type == tokenize.COMMENT and squeeze(t.string.lstrip("#")):
                items[pkg, "comment", squeeze(t.string)] += 1
    return items


def comments_inside_tables(src):
    """Comments between the braces of a table; the heading above a table is not one."""
    found, depth = collections.Counter(), 0
    for t in tokens(src):
        if t.type == tokenize.OP:
            depth += (t.string == "{") - (t.string == "}")
        elif t.type == tokenize.COMMENT and depth:
            found[squeeze(t.string)] += 1
    return found


def delegated_comments(before, now):
    """Comments of the NXP copy of the standard configuration parameters, which now calls the
    2.0 function: they may live on there."""
    old = before["nci_decoder/Nxp_pkg/NCI_Core.py"]
    copy = old[old.index("# 1-octet bit-field parameters"):old.index("def _le_int")]
    base = {squeeze(t.string) for t in tokens(now["nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py"])
            if t.type == tokenize.COMMENT}
    found = collections.Counter(squeeze(t.string) for t in tokens(copy) if t.type == tokenize.COMMENT)
    return {("Nxp_pkg", "comment", text): n for text, n in found.items() if text in base}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kept", metavar="REF")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    now = sources()
    if args.kept:
        before = sources(args.kept)
        missing = kept_items(before) - kept_items(now)
        # A derived table no longer repeats the comments inside the 2.0 table.
        inherited = comments_inside_tables(now["nci_decoder/nfc_forum_2_0_pkg/__table__.py"])
        moved = collections.Counter(delegated_comments(before, now))
        for path, src in before.items():
            if path.endswith("/__table__.py"):
                for text, n in comments_inside_tables(src).items():
                    if text in inherited:
                        moved[group(path), "comment", text] += n
        total = sum(missing.values())
        missing -= moved + collections.Counter(OUTDATED)
        print(f"{total - sum(missing.values())} comments now only in the 2.0 table or function that NXP uses")
        for (pkg, kind, text), n in sorted(missing.items()):
            print(f"MISSING {pkg} {kind} x{n}: {text[:160]}")
        print(f"{sum(missing.values())} missing since {args.kept}")
        return 1 if missing else 0
    totals = collections.Counter()
    for path, src in now.items():
        totals[group(path)] += code_lines(src)
    for name, n in sorted(totals.items()):
        print(f"{n:6} {name}")
    print(f"{sum(totals.values()):6} TOTAL")
    return 0


if __name__ == "__main__":
    sys.exit(main())

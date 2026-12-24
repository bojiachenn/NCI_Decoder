"""Keep the source line links in Docs/ (file.py#L123) pointing at the right line.

    python tools/doc_links.py               check: every link must be right for the working tree
    python tools/doc_links.py --fix REF     links were right at git REF: move them to today's lines

A link means the thing that starts on its line: a function, a tbl_* table, the branch of a
register or parameter ID, the use of a table inside a function (the function itself if the
table is now used by a helper), or else a line with the same text in the same function.
"""
import argparse
import ast
import glob
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r"\[(?P<text>[^\]]*)\]\((?P<path>[^)#]*?(?P<src>(?:nci_decoder/|Decoder\.py|log_profiles\.py)[^)#]*))#L(?P<line>\d+)\)")
BRANCH = re.compile(r"\b(?:id|tag|regi_addr) == '([0-9A-F]+)'")


def landmarks(src):
    """{line: name} of functions, tables and value branches; {line: enclosing function}"""
    tree, lines, names, inside = ast.parse(src), src.split("\n"), {}, {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names[node.lineno] = node.name
            for i in range(node.lineno, node.end_lineno + 1):
                inside[i] = node.name
                if i > node.lineno and re.match(r"\s*(el)?if\b", lines[i - 1]) and BRANCH.search(lines[i - 1]):
                    names[i] = f"{node.name}:{' '.join(BRANCH.findall(lines[i - 1]))}"
        elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            names[node.lineno] = node.targets[0].id
    return names, inside, lines


def source(path, ref=None):
    if ref is None:
        with open(os.path.join(REPO, path), encoding="utf-8") as f:
            return f.read()
    return subprocess.run(["git", "-C", REPO, "show", f"{ref}:{path}"], check=True, capture_output=True,
                          encoding="utf-8").stdout.replace("\r\n", "\n")


def new_line(path, line, ref, cache):
    """(line today, what it is) or (None, why not)"""
    for key in ((path, ref), (path, None)):
        if key not in cache:
            cache[key] = landmarks(source(*key))
    (names, inside, lines), (new_names, new_inside, new_lines) = cache[path, ref], cache[path, None]
    name = names.get(line)
    if name:
        found = [i for i, n in new_names.items() if n == name]
        if not found and ":" in name:       # a branch that was merged with others
            ids = set(name.split(":")[1].split())
            found = [i for i, n in new_names.items() if ":" in n and ids <= set(n.split(":")[1].split())]
        return (min(found), name) if found else (None, name)
    text, fn = lines[line - 1].strip(), inside.get(line)
    use = re.search(r"\btbl_\w+", text)
    if use and fn and not text.startswith("#"):
        def uses(inside, lines):
            return [i for i, f in inside.items() if f == fn and re.search(rf"\b{use[0]}\b", lines[i - 1])]
        now, nth = uses(new_inside, new_lines), uses(inside, lines).index(line)
        if now:
            return now[min(nth, len(now) - 1)], f"{fn} uses {use[0]}"
        starts = [i for i, n in new_names.items() if n == fn]
        return (starts[0], fn) if starts else (None, f"{fn}: {text}")
    same = [i for i, t in enumerate(new_lines, 1) if text and t.strip() == text and new_inside.get(i) == inside.get(line)]
    return (same[0], text) if len(same) == 1 else (None, f"{inside.get(line)}: {text}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", metavar="REF")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    cache, problems, total = {}, 0, 0
    for doc in sorted(glob.glob(os.path.join(REPO, "Docs", "**", "*.md"), recursive=True)):
        with open(doc, encoding="utf-8", newline="") as f:
            text = f.read()

        def visit(m):
            nonlocal problems, total
            total += 1
            path, line = m["src"], int(m["line"])
            where = f"{os.path.relpath(doc, REPO)}:{text.count(chr(10), 0, m.start()) + 1}"
            if args.fix:
                to, what = new_line(path, line, args.fix, cache)
                if to is None:
                    problems += 1
                    print(f"{where}: no counterpart of {path}#L{line} ({what[:110]})")
                    return m[0]
                label = re.sub(rf"(?<!\d){line}(?!\d)", str(to), m["text"])
                return f"[{label}]({m['path']}#L{to})"
            if (path, None) not in cache:
                cache[path, None] = landmarks(source(path))
            names, _, lines = cache[path, None]
            after = re.match(r"\s*(?:\|\s*)?`(\w+)", text[m.end():m.end() + 80])     # [file.py:12](..) `NAME`
            before = re.search(r"`(\w+)`\s*\|\s*$", text[max(0, m.start() - 80):m.start()])     # | `NAME` | [L12](..)
            table = re.search(r"\[`(tbl_\w+)`\]\([^)]*\)[^\n]*$", text[:m.start()][-200:])
            named = {x[1] for x in (after, before, table) if x} | set(re.findall(r"\w+", m["text"]))
            known = named & {n for n in names.values() if ":" not in n}
            shown = re.search(r"(?:\.py:|^`?L?)(\d+)`?$", m["text"])
            if line > len(lines) or shown and int(shown[1]) != line or known and names.get(line) not in known and line in names:
                problems += 1
                print(f"{where}: {path}#L{line} is {names.get(line)}, the text says {sorted(known) or m['text']}")
            return m[0]

        changed = LINK.sub(visit, text)
        if args.fix and changed != text:
            with open(doc, "w", encoding="utf-8", newline="") as f:
                f.write(changed)
    print(f"{total} links, {problems} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

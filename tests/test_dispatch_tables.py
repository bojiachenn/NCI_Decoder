"""The hand-written tbl_nci_ctrl tables must agree with the handler functions.

__ctrl__.py stays hand-written so that one page lists every command. These checks cover
what a hand-written table can get wrong: a handler nobody registered, a CMD wired as RSP,
a repeated key (Python silently keeps the last one), or a stale "# GID OID" comment.
"""
import ast
import importlib
import inspect
import re
import types

import pytest

import nci_decoder  # noqa: F401  (puts the packages on sys.path)

PACKAGES = ["nfc_forum_2_0_pkg", "Nxp_pkg", "nfc_forum_2_3_pkg", "template_pkg"]
MODULES = ["NCI_Core", "RF_Management", "NFCEE_Management", "Proprietary"]
GID = {"NCI Core": 0x0, "RF Management": 0x1, "NFCEE Management": 0x2, "Proprietary": 0xF}
MT = {"CMD": 0x20, "RSP": 0x40, "NTF": 0x60}
# examples a new vendor is meant to register (see template_pkg/README.md)
UNREGISTERED = {"template_pkg": {"NCI_PROPRIETARY_ACT_CMD", "NCI_PROPRIETARY_ACT_RSP"}}


def entries(pkg):
    table = importlib.import_module(pkg + ".__ctrl__").tbl_nci_ctrl
    return [(gid, oid, mt, fn) for gid, oids in table.items() if gid != "HDLL"
            for oid, handlers in oids.items() for mt, fn in handlers.items()]


def handlers_defined_in(pkg):
    names = set()
    for name in MODULES:
        try:
            module = importlib.import_module(f"{pkg}.{name}")
        except ModuleNotFoundError:
            continue
        names |= {n for n, f in vars(module).items() if isinstance(f, types.FunctionType)
                  and f.__module__ == module.__name__ and re.search(r"_(CMD|RSP|NTF)$", n)}
    return names


@pytest.mark.parametrize("pkg", PACKAGES)
def test_every_command_function_is_registered(pkg):
    registered = {fn.__name__ for _, _, _, fn in entries(pkg)}
    assert handlers_defined_in(pkg) - registered == UNREGISTERED.get(pkg, set())


@pytest.mark.parametrize("pkg", PACKAGES)
def test_message_type_matches_function_name(pkg):
    assert [(oid, mt, fn.__name__) for _, oid, mt, fn in entries(pkg) if not fn.__name__.endswith("_" + mt)] == []


@pytest.mark.parametrize("pkg", PACKAGES)
def test_id_comment_above_function_matches_table(pkg):
    wrong = []
    for gid, oid, mt, fn in entries(pkg):
        lines, first = inspect.findsource(inspect.unwrap(fn))
        above = next(l.strip() for l in reversed(lines[:first]) if l.strip())
        expected = f"# {MT[mt] | GID[gid]:02X} {oid}"
        if not above.upper().startswith(expected):
            wrong.append((fn.__name__, above, expected))
    assert wrong == []


@pytest.mark.parametrize("pkg", PACKAGES)
def test_no_repeated_key(pkg):
    with open(importlib.import_module(pkg + ".__ctrl__").__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    repeated = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys = [ast.unparse(k) for k in node.keys]
            repeated += [(node.lineno, k) for k in set(keys) if keys.count(k) > 1]
    assert repeated == []

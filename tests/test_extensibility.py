"""CLAUDE.md promises: a new vendor is one package plus one vendor_registry entry, and a new
command is one function plus one __ctrl__ entry. Build both for real and decode with them."""
import importlib
import json
import os
import shutil
import sys

import pytest

import nci_decoder
import vendor_registry
from tests.helpers import decode

PKG_ROOT = os.path.dirname(nci_decoder.__file__)
GOLDEN = os.path.join(os.path.dirname(PKG_ROOT), "Web_ver", "tests", "golden")


def forum_packets():
    seen = {}
    for name in sorted(os.listdir(GOLDEN)):
        with open(os.path.join(GOLDEN, name), encoding="utf-8") as f:
            for case in json.load(f):
                if case["vendor"] == "None" and not case["prev"]:
                    seen.setdefault(case["hex"].replace(" ", "").upper())
    return list(seen)


def outcome(raw, vendor):
    try:
        return decode(raw, vendor=vendor, mode=1)
    except KeyError as e:
        return e.captured_output + repr(e)


def test_template_package_prints_what_the_forum_package_prints(monkeypatch):
    monkeypatch.setitem(vendor_registry.VENDOR_PACKAGES, "tmpl",
                        vendor_registry._package("template_pkg", vendor_registry.DEFAULT_VENDOR_PACKAGE.label))
    packets = forum_packets()
    reached = set()
    for raw in packets:
        out = outcome(raw, "None")
        assert outcome(raw, "tmpl") == out, raw
        if "<< " in out:
            reached.add(out.split("<< ")[1].split(" >>")[0])
    ctrl = importlib.import_module("template_pkg.__ctrl__").tbl_nci_ctrl
    names = {fn.__name__ for oids in ctrl.values() for handlers in oids.values() for fn in handlers.values()}
    assert names - reached == set()    # every delegating function was really compared


@pytest.fixture
def acme(tmp_path, monkeypatch):
    """A vendor package made the way template_pkg/README.md says, with one added command."""
    pkg = tmp_path / "acme_pkg"
    shutil.copytree(os.path.join(PKG_ROOT, "template_pkg"), pkg, ignore=shutil.ignore_patterns("__pycache__"))
    for path in pkg.glob("*.py"):
        path.write_text(path.read_text(encoding="utf-8").replace("template_pkg", "acme_pkg"), encoding="utf-8")
    with open(pkg / "NCI_Core.py", "a", encoding="utf-8") as f:
        f.write('\n# 20 3F\ndef ACME_PING_CMD(raw, vendor="None", model="None"):\n'
                '\tprint("  * Ping:", raw[0:2])\n\treturn 2\n')
    ctrl = (pkg / "__ctrl__.py").read_text(encoding="utf-8")
    head = '"NCI Core": {'
    assert ctrl.count(head) == 1
    (pkg / "__ctrl__.py").write_text(
        ctrl.replace(head, head + "\n\t\t'3F': {\"CMD\": NCI_Core.ACME_PING_CMD},"), encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setitem(vendor_registry.VENDOR_PACKAGES, "acme", vendor_registry._package("acme_pkg"))
    yield "Acme"
    for name in [n for n in sys.modules if n.split(".")[0] == "acme_pkg"]:
        del sys.modules[name]


def test_new_vendor_needs_only_a_package_and_a_registry_entry(acme):
    assert decode("20000101", vendor=acme) == decode("20000101")


def test_new_command_needs_only_a_function_and_a_table_entry(acme):
    out = decode("203F0142", vendor=acme)
    assert "<< ACME_PING_CMD >>" in out and "* Ping: 42" in out and "Error" not in out
    with pytest.raises(KeyError):
        decode("203F0142")

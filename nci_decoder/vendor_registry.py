from typing import NamedTuple


class VendorPackage(NamedTuple):
    pkg_dir: str
    ctrl_module: str
    table_module: str
    label: str   # shown in messages, e.g. "HDLL frames are only decoded with the NXP vendor (current: <label>)"


def _package(pkg_dir, label=None):
    # label defaults to the package dir so a newly registered vendor never shows another vendor's name;
    # keep labels identical to Web_ver/src/core/registry.js
    return VendorPackage(pkg_dir, f"{pkg_dir}.__ctrl__", f"{pkg_dir}.__table__", label or pkg_dir)


DEFAULT_VENDOR_PACKAGE = _package("nfc_forum_2_0_pkg", "NFC Forum NCI 2.0")

VENDOR_PACKAGES = {
    "nxp": _package("Nxp_pkg", "NXP (SN2x0)"),
}


def resolve(vendor):
    return VENDOR_PACKAGES.get((vendor or "").lower(), DEFAULT_VENDOR_PACKAGE)


def all_pkg_dirs():
    dirs = [pkg.pkg_dir for pkg in VENDOR_PACKAGES.values()]
    dirs.append(DEFAULT_VENDOR_PACKAGE.pkg_dir)
    return list(dict.fromkeys(dirs))

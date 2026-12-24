# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Language

請一律使用繁體中文與使用者對話（程式碼、identifier、commit message 等仍維持原文）。

## What this is

A terminal tool that decodes NFC Controller Interface (NCI) protocol packets — either a single raw hex string or full log files captured from an NFC device — into a human-readable breakdown of each field, per the NFC Forum NCI spec plus NXP vendor-proprietary extensions.

## Commands

Run from this directory (`Decoder.py`'s relative imports depend on the CWD):

```
python Decoder.py
```

Interactive menu: `1` decode a log file or directory of files, `2` decode a single raw hex string, `3` exit, `r` reload `config.json`.

Build the standalone Windows executable:

```
pyinstaller NCI_Decoder.spec
```

Output goes to `./dist`. There are no linters in this repo; run the pytest suite with:

```
pytest
```

## Configuration

`config.json` (next to `Decoder.py`) pre-fills the interactive prompts:
- `vendor` — drives two independent things off the same value: `"Nxp"` selects the NXP proprietary decode package (anything else falls back to the plain NFC Forum 2.0 decoder), and it also selects the mode-1 log-line profile from `log_profiles.py` (`"St"` gets the ST HAL profile, anything else gets the generic NXP-shaped `"<value>NciX"/"<value>NciR"` profile — so a custom keyword still works for any log that follows that same tag+length shape). When set to `"None"`, the tool prompts interactively instead.
- `chip_model` — passed through to handlers but not currently used to branch behavior.
- `filter` — space-separated keywords; in file mode, non-NCI log lines containing any keyword are passed through to the output unmodified (default `remain_all` keeps everything).

The file is read as UTF-8, or UTF-16 with a byte order mark, else in the system's ANSI code page. Values that are not strings are ignored.

## Architecture

**Entry point (`Decoder.py`)** — the CLI menu. Mode 1 (file mode) scans each line of the input file(s) using a `log_profiles` profile (chosen by `config.json`'s `vendor`/typed keyword, see below), extracts the hex payload, and writes a decoded transcript to `NCI_output/<filename>_d.txt` (UTF-8; `result_path()` overwrites the result of the same log, recognized by its first line, and numbers the result of another log with the same name `_d_2.txt`; non-NCI lines are passed through unchanged). Decoder state that spans packets (e.g. NXP `HDLL_CMD`) is reset per file via `Decoder_Main.reset_state(vendor)`, which calls the vendor ctrl module's optional `reset_state()`. Mode 2 decodes one hex string typed at the prompt (`0x` in any case, commas and whitespace are dropped); it resets the state once when the menu item is entered, so packets typed one after another still affect each other.

**`log_profiles.py`** (repo root) — recognizes NCI packets embedded in arbitrary log line formats, decoupled from `Decoder_Main.py`'s decode logic. `get_profile(decode_key)` returns a profile dict; `extract_candidate(line, profile)` tries to pull a packet (or fragment) out of one line. Two shapes exist:
- **Single-line profiles** (`sequence: None`, e.g. the default NXP-shaped `"<decode_key>NciX"`/`"<decode_key>NciR"` profile built by `build_default_profile`) — each matching line is a complete packet; length is self-computed as `len(hex)//2` (mirroring mode 2) rather than parsed from any vendor-printed length field. The `len = N` field is only used to notice missing octets.
- **Sequence-based profiles** (e.g. `PROFILES["st"]`, for ST HAL logs) — a packet too long for one line gets split across multiple lines sharing a `(#0000N)` sequence number, with an uppercase `Tx`/`Rx` marking the first segment and lowercase `tx`/`rx` marking continuations. `Decoder.py`'s `mode_1()` accumulates hex per sequence number in a `pending` dict until the running byte count satisfies the packet's own declared payload length, then decodes it; anything still incomplete (or explicitly redacted, e.g. ST's `(hidden)` placeholder) when the file ends is reported rather than silently dropped — an `[INCOMPLETE: ...]` line carries the bytes received and their raw hex (just the byte count and hex while the 3-byte header is still incomplete), and a `[REDACTED: ...]` line ends with `, visible segment(s) (n byte(s), raw ...)` when the hidden packet also had visible segments — and so is a pending fragment replaced by a new start segment with the same sequence number. A hidden segment never splits one packet into two reports: the whole packet becomes one REDACTED line. In mode 1, a packet the dispatcher can't decode (length mismatch, invalid hex) still gets a `<< ERROR_UNKNOWN_DATA >>  <raw>` title line and `#end`, so its hex is never lost.

A log line that logcat cut or overwrote is never decoded from the hex that is left: `_damage()` makes it kind `"damaged"` (other text glued to the hex, half an octet, no hex at all, fewer octets than `len = N`). NXP lines then print `<< ERROR_UNKNOWN_DATA >>  <original text>`; one damaged ST segment turns the whole packet into one `[DAMAGED: ...]` line. `Web_ver/src/log/` mirrors this; `Web_ver/tests/log_golden/damaged_*.log` pins the full text of both.

**Dispatch (`nci_decoder/Decoder_Main.py`, function `NFC_NCI_DECODER`)** — the only place that understands the NCI packet header. It parses octet 0 into Message Type (DATA/CMD/RSP/NTF) and Group ID (NCI Core / RF Management / NFCEE Management / Proprietary), validates the declared payload length, and either:
- prints DATA packets directly, or
- looks up `pkg.tbl_nci_ctrl[gid][oid][mt]` in the selected vendor package and calls that handler, or
- for NXP's 2-byte-header + CRC16 framing (used by the bootloader/download protocol), delegates to `pkg.HDLL(...)`.

Each handler's return value (hex chars consumed) is compared against the declared length to flag `Payload error!!`.

**Vendor selection (`nci_decoder/vendor_registry.py`)** — single source of truth for "which vendor string maps to which package". `resolve(vendor)` returns a `VendorPackage(pkg_dir, ctrl_module, table_module, label)` (label = display name, same as `Web_ver/src/core/registry.js`), falling back to the `nfc_forum_2_0_pkg` default for anything not explicitly registered (case-insensitive, mirrors `log_profiles.get_profile`'s explicit-override-else-default shape). `Decoder_Main.py` and `nci_decoder/__pkg_import__.py`'s `tbl_import(vendor, model)` both resolve through this registry (`vendor_registry.load(module)`, an import that is skipped once the module is loaded) instead of a hardcoded if/else — **adding a vendor never requires editing either of those two files**, only registering an entry here (see "Adding a new vendor package" below).

**Vendor/spec packages (`nci_decoder/*_pkg/`)** — each package is a self-contained decoder for one spec/vendor and follows the same shape:
- `__ctrl__.py` — the `tbl_nci_ctrl` dispatch table: `{GID name: {OID hex: {"CMD"/"RSP"/"NTF": handler_fn}}}`.
- `__table__.py` — lookup tables (named `tbl_*`, referencing NFC Forum spec table numbers in comments) mapping raw hex values to human-readable enum names. `Nxp_pkg` and `nfc_forum_2_3_pkg` write only what differs from 2.0: a table that is the same is `tbl_x = forum.tbl_x`, otherwise `range_lookup.derive(forum.tbl_x, {changes}, drop=[keys])`. Drop a 2.0 range key such as `'80-FE'` when the vendor should show `RFU` for the values it does not define. A changed 2.0 entry therefore reaches the packages that derive from it; `tools/compare_trees.py` shows where.
- `NCI_Core.py`, `RF_Management.py`, `NFCEE_Management.py` — one function per NCI message, written with the field reader of `nci_decoder/fields.py`:

  ```python
  # 61 06
  @handler
  def RF_DEACTIVATE_NTF(r):
  	"""..."""
  	r.enum("  * Deactivation Type", "tbl_deactivate_type")
  	r.enum("  * Deactivation Reason", "tbl_deactivate_reason")
  ```

  Each `r` method reads a field, prints it and moves on: `enum` (table lookup: exact key, then the covering `"XX-YY"` range key such as `'80-FE'`, else `RFU`), `choice` (exact keys only, hex shown only for `RFU`), `show` (hex), `count` (number), `nfcee_id`, `power_state`, `items` (title lines of repeated structures); `hex`/`le` read without printing, `peek` looks ahead and `skip` moves on, both without a bounds check. `with r.sub(n, name) as s:` reads a structure bounded by its declared length: a field that does not fit prints an error naming that field and decoding goes on after the structure. `@handler` keeps the calling convention `fn(raw, vendor, model) -> hex chars consumed`. Every module makes its own with `fields.handler(find_tables)`: the 2.0 package finds its tables by vendor, because NXP and the template delegate to it (`return Origin.XXX(raw, "nxp")`, no decorator), all other packages use their own `__table__`. `Nxp_pkg/HDLL.py` has a variant that also passes the frame length and the previous op code.

  The payload is a `strict_hex.StrictHex` (`nci_decoder/strict_hex.py`): a read past its end raises `PayloadTooShort`, which `Decoder_Main` (and `Nxp_pkg/__ctrl__.HDLL`) print as `Error: Payload too short: need N byte(s), M left` — the same text as the web decoder's `Reader`. Read with the same granularity as the JS handler, or the "need N" numbers differ. Treat a trailing field as optional (`if r.left()`) only where the JS handler uses `r.done` (e.g. NXP CORE_RESET_NTF).

  Configuration parameter values are a separate plain string, so `VALUE_OF_CFG_PARA` / NXP `VALUE_OF_REGISTER` wrap them with `strict_hex.strict_val` (JS: `valSlice` in `Web_ver/src/core/valSlice.js`): a too-short value prints `* Error: Val too short: Len m, need at least n byte(s) (raw ...)` and decoding goes on with the next parameter. Read them with `fields.ValueReader`, which reads numbers octet by octet; use `peek` for value fields that are legitimately optional. NXP handles only the standard parameters it prints differently and hands the others to the 2.0 function.

  `python Web_ver/scripts/fuzz_parity.py` checks Python/JS parity on ~15000 packets derived from the golden corpus (truncated/boundary packets, plus every CORE_SET_CONFIG_CMD / CORE_GET_CONFIG_RSP parameter with its Len shortened or lengthened); run it after changing a handler. Both it and the golden tests only see code that some golden case reaches: when adding a handler branch, check with `python Web_ver/scripts/golden_coverage.py` (Python) and `npm run coverage` in `Web_ver/` (JS) that the golden corpus covers it, and add a case to `Web_ver/tests/golden_inputs/` if not. For a raw ID byte that has to be mapped to its range key use `range_lookup.lookup` or `find_range_key(table, value)`, never another if/elif chain (that copy-pasted pattern caused 8 real bugs, fixed in commit `5f5cb72`).

**Web port (`Web_ver/`)** — a JavaScript re-implementation of these decoders (single-file build: `Web_ver/dist/index.html`, committed so it can be opened without Node.js; rebuild with `npm run build` in `Web_ver/` and commit it whenever handlers or `Docs/` change). Its golden tests (`Web_ver/tests/golden/*.json`, regenerated from this Python code by `python Web_ver/scripts/gen_golden.py`) require JS and Python to print identical text; `Web_ver/tests/known_diffs/*.json` lists intended differences (currently none - keep it that way by fixing Python too). When changing a handler here, make the same change in `Web_ver/src/handlers/**` and regenerate the golden data.

**Field docs (`Docs/`)** — per-message payload layouts, `tbl_*` tables and known-issue notes (Traditional Chinese) for `nfc_forum_2_0_pkg`, `Nxp_pkg` and the 2.3 delta. Every `Raw：` example in them is part of the golden corpus, and their ```text example blocks are the decoder's actual output — update the relevant section (and re-run the examples) when a handler's output changes. The source line links in them (`file.py#L123`) are checked by `python tools/doc_links.py`; after moving code, `python tools/doc_links.py --fix REF` moves them, REF being the commit where they were right.

**Refactoring checks (`tools/`)** — `python tools/accept.py` runs everything that must hold when the output should not change: the four generators reproduce the committed files, pytest, vitest, `fuzz_parity.py`, and old against new Python (`compare_trees.py`: every byte of every golden packet, all tables, real logs; `random_packets.py`: several fields at once, nested lengths, packet sequences, NCI 2.3). The two scripts compare with their default base commit; after an intended output change, first check that only the intended lines differ, then move that default to the new commit. `bench_core.py` times decoding, `compare_exe.py OLD NEW` compares two exes, `code_stats.py` counts lines.

Packages present:
- `nfc_forum_2_0_pkg` — baseline NFC Forum NCI 2.0 decoder; the registry's default.
- `nfc_forum_2_3_pkg` — NCI 2.3 additions. **Deliberately not wired up.** This is a spec-*version* delta of the default forum package, not a new *vendor* — orthogonal to what `vendor_registry.py` models, and folding it in would force a premature design decision (a `mode`/version axis vs. overloading the vendor key). Needs its own follow-up design before it's dispatchable.
- `Nxp_pkg` — NXP's proprietary superset: re-exports/extends the forum handlers, adds the `Proprietary` GID table, and adds `HDLL.py` (the NXP secure-download/bootloader frame protocol, separate framing from normal NCI control packets). Handlers that print the same as 2.0 delegate to it; the others are written out.
- `template_pkg` — working scaffold for adding a new vendor package (see `template_pkg/README.md` and "Adding a new vendor package" below).

**Import path setup** — `nci_decoder/__init__.py` appends `nci_decoder/vendor_registry.py`'s `all_pkg_dirs()` (plus `nfc_forum_2_3_pkg`, kept importable but not dispatchable) to `sys.path` at import time, `__file__`-relative — which is why submodules use flat imports like `from Nxp_pkg import NCI_Core` instead of `nci_decoder.Nxp_pkg...`.

**`notepad++_form/NCI_Log.xml`** — a Notepad++ User Defined Language definition for syntax-highlighting raw/decoded NCI logs. Its keyword lists are a manually maintained mirror of the handler function names in `__ctrl__.py`/`Proprietary.py` — update it when adding new commands if log highlighting should stay in sync.

## Adding a new decodable message

1. Add the function (`@handler`, `r.enum`/`r.show`/..., with the `# <octet 0> <OID>` comment above it) to the appropriate `*_Management.py`/`NCI_Core.py`/`Proprietary.py` file (or create a vendor package from `template_pkg` if it's vendor-specific).
2. Register it under the correct GID/OID/message-type in that package's `__ctrl__.py`. `tests/test_dispatch_tables.py` fails if a command is not registered, is registered under the wrong message type, or its ID comment does not match.
3. Add any new enum values to `__table__.py`.

## Adding a new vendor package

Full steps are in `nci_decoder/template_pkg/README.md` — summary: copy `template_pkg/` to a new name, change the default `vendor="None"` of its functions to the new vendor key (the dispatcher passes no vendor, so delegated handlers would otherwise use the 2.0 tables), override only the handlers that genuinely differ (every function already forwards `vendor`/`model` to its forum delegate), then register it in `nci_decoder/vendor_registry.py`. That registry entry is the **only** file outside the new package's own directory that needs a change to make it dispatchable — `Decoder_Main.py`, `__pkg_import__.py`, and `__init__.py`'s `sys.path` all resolve through it automatically.

One manual step still survives the registry, though: **`NCI_Decoder.spec`'s `pathex`/`hiddenimports`** must list the new package's modules explicitly for the packaged `.exe` to include them — PyInstaller's static analysis can't see the dynamic `importlib.import_module()` calls the registry uses. This is an accepted, documented limitation, not automated.

## Adding a new mode-1 log format

Add an entry to `log_profiles.PROFILES` (or a new `get_profile` branch) describing: a `trigger` substring to cheaply skip irrelevant lines, how to tell direction apart (a single `directions` list, or `start_directions`/`continue_directions` if the format can split one packet across multiple lines), and a `region` locator (`after_last_literal` or `after_regex_end`) telling the shared `HEX_RUN_RE` where to look for the hex bytes on that line — this is usually 10-15 lines of data, no changes needed to `Decoder.py`'s loop or `Decoder_Main.py`.

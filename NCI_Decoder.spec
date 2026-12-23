# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['Decoder.py'],
    pathex=['nci_decoder',
			'nci_decoder.nfc_forum_2_0_pkg',
			'nci_decoder.Nxp_pkg'],
    binaries=[],
    datas=[],
    hiddenimports=[
		'nci_decoder.__init__',
		'nci_decoder.__pkg_import__',
		'nci_decoder.Decoder_Main',
		'nci_decoder.vendor_registry',
		'nci_decoder.fields',
		'nci_decoder.range_lookup',
		'nci_decoder.strict_hex',
		'nci_decoder.nfc_forum_2_0_pkg.__ctrl__',
		'nci_decoder.nfc_forum_2_0_pkg.__table__',
		'nci_decoder.nfc_forum_2_0_pkg.NCI_Core',
		'nci_decoder.nfc_forum_2_0_pkg.NFCEE_Management',
		'nci_decoder.nfc_forum_2_0_pkg.RF_Management',
		'nci_decoder.Nxp_pkg.__ctrl__',
		'nci_decoder.Nxp_pkg.__table__',
		'nci_decoder.Nxp_pkg.NCI_Core',
		'nci_decoder.Nxp_pkg.NFCEE_Management',
		'nci_decoder.Nxp_pkg.RF_Management',
		'nci_decoder.Nxp_pkg.Proprietary',
		'nci_decoder.Nxp_pkg.HDLL',
	],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # A onefile exe unpacks everything at every start. The decoder uses none of these (they
    # come in through optional imports of the standard library); leaving them out makes the
    # exe start about 0.3 s sooner. Remove an entry if new code needs that module.
    excludes=[
		'_bz2', 'bz2',
		'_decimal', 'decimal',
		'_hashlib', 'hashlib', '_ssl', 'ssl',      # libcrypto
		'_lzma', 'lzma',
		'_socket', 'socket', 'select', 'selectors',
		'unicodedata',
	],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='NCI_Decoder_v2.0_1211.exe',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['decode.ico'],
)

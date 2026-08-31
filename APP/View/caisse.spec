# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['caisse.py'],
    pathex=[],
    binaries=[],
    datas=[('account', 'account'), ('auth', 'auth'), ('exploration', 'exploration'), ('gestion_stock', 'gestion_stock'), ('res', 'res'), ('settings', 'settings'), ('categories_summary.json', '.'), ('current_user.json', '.'), ('facture_id.json', '.')],
    hiddenimports=['test_graphique', 'test_logique', 'test_magazin', 'test_path'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='caisse',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='caisse',
)

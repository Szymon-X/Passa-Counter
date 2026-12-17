# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['Passa_Counter_main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('fire.ico', '.'),
        ('fire_gif.gif', '.'),
        ('Gada1.png', '.'),
        ('Gada2.png', '.'),
        ('Motywator.png', '.'),
        ('dialog.png', '.'),
        ('passas.json', '.'),
        ('settings.json', '.'),
    ],
    hiddenimports=[],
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
    a.binaries,
    a.datas,
    [],
    name='Passa_Counter_main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='fire.ico',
)

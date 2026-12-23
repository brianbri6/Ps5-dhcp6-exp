# PyInstaller spec — single Linux binary for blu-point-11.00.
block_cipher = None

a = Analysis(
    ['auto_jailbreak.py'],
    pathex=[],
    binaries=[],
    datas=[('src', 'src')],
    hiddenimports=[
        'scapy.all',
        'scapy.layers.inet6',
        'scapy.layers.dhcp6',
        'scapy.layers.l2',
        'platformdirs',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib', 'numpy', 'scipy', 'pandas', 'IPython',
        'tkinter', 'PyQt5', 'PyQt6', 'PySide2', 'PySide6',
        'cryptography', 'pytest', 'notebook', 'jupyter',
    ],
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='blu-point-11.00',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

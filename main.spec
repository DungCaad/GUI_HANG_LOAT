# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

project_path = os.path.abspath(".")

# ===============================
# CHECK PATH EXIST
# ===============================
def safe_data(path, dest):
    if os.path.exists(path):
        return (path, dest)
    return None

datas = []

for item in [
    safe_data('config', 'config'),
    safe_data('core', 'core'),
    safe_data('customer', 'customer'),
    safe_data('data', 'data'),
    safe_data('profile', 'profile'),
    safe_data('ui', 'ui'),
    safe_data('main.ico', '.')
]:
    if item:
        datas.append(item)

# ===============================
# HIDDEN IMPORTS
# ===============================
hidden_imports = []
hidden_imports += collect_submodules("core")
hidden_imports += collect_submodules("ui")

# ===============================
# ANALYSIS
# ===============================
a = Analysis(
    ['main.py'],
    pathex=[project_path],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
)

# ===============================
# PYZ
# ===============================
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# ===============================
# EXE
# ===============================
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='GUI_HANG_LOAT',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon='main.ico'
)

# ===============================
# COLLECT
# ===============================
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='GUI_HANG_LOAT'
)
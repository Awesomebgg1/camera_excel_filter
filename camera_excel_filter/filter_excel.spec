# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

a = Analysis(
    ['filter_excel.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('data.xlsx', '.'),
        ('config.json', '.'),
    ],
    hiddenimports=collect_submodules('xlwings'),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=True  # ✅ 更适合调试
)

pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher,
)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='filter_excel',
    debug=True,     # ✅ 启用调试符号
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,      # ✅ 禁用 UPX，防止压缩影响调试
    console=True
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,      # ✅ 同上，确保打包文件未压缩
    name='filter_excel'
)

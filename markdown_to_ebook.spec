# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec file for Markdown to eBook."""

import os
import sys
from pathlib import Path

block_cipher = None

# Get project root
project_root = Path(SPECPATH)

# Playwright browser location
playwright_browsers = Path(os.environ.get('LOCALAPPDATA', '')) / 'ms-playwright'

# Collect data files
datas = [
    # Include CSS styles
    (str(project_root / 'src' / 'renderer' / 'styles'), 'src/renderer/styles'),
    # Include Playwright browsers
    (str(playwright_browsers / 'chromium_headless_shell-1200'), 'ms-playwright/chromium_headless_shell-1200'),
]

a = Analysis(
    [str(project_root / 'src' / 'main.py')],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'markdown_it',
        'markdown_it.main',
        'mdit_py_plugins',
        'yaml',
        'ebooklib',
        'ebooklib.epub',
        'playwright',
        'playwright.async_api',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Markdown to eBook',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # Hide console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Markdown to eBook',
)

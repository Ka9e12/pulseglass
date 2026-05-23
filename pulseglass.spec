# -*- mode: python ; coding: utf-8 -*-
import os, sys
from pathlib import Path

block_cipher = None

# 项目根目录
ROOT = os.path.abspath('.')

# site-packages 路径
site_packages = os.path.join(
    os.path.dirname(sys.executable), 'Lib', 'site-packages'
)

a = Analysis(
    ['src/pulseglass/__main__.py'],
    pathex=[ROOT, os.path.join(ROOT, 'src')],
    binaries=[],
    datas=[
        # 字体文件
        ('assets/fonts', 'assets/fonts'),
        # winrt 运行时（bleak 3.x 的 BLE 后端）
        (os.path.join(site_packages, 'winrt'), 'winrt'),
    ],
    hiddenimports=[
        # bleak BLE 后端
        'bleak',
        'bleak.backends.winrt',
        'bleak.backends.winrt.client',
        'bleak.backends.winrt.scanner',
        'bleak.backends.winrt.util',
        # winrt 运行时
        'winrt',
        'winrt.runtime',
        'winrt.runtime.interop',
        'winrt.runtime._internals',
        'winrt.system',
        'winrt.system.hresult',
        'winrt.windows',
        'winrt.windows.devices',
        'winrt.windows.devices.bluetooth',
        'winrt.windows.devices.bluetooth.advertisement',
        'winrt.windows.devices.bluetooth.genericattributeprofile',
        'winrt.windows.devices.enumeration',
        'winrt.windows.devices.radios',
        'winrt.windows.foundation',
        'winrt.windows.foundation.collections',
        'winrt.windows.storage',
        'winrt.windows.storage.streams',
        # PyQt5
        'PyQt5',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        # pulseglass 内部模块
        'pulseglass',
        'pulseglass.app',
        'pulseglass.core',
        'pulseglass.core.config',
        'pulseglass.core.zones',
        'pulseglass.ble',
        'pulseglass.ble.monitor',
        'pulseglass.ble.parser',
        'pulseglass.ble.scanner',
        'pulseglass.ui',
        'pulseglass.ui.overlay',
        'pulseglass.ui.themes',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除不需要的大包
        'tkinter',
        'unittest',
        'test',
        'tests',
        'pytest',
        'numpy',
        'pandas',
        'scipy',
        'matplotlib',
        'PIL',
        'xml',
        'html',
        'http',
        'urllib',
        'email',
        'pydoc',
    ],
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
    name='pulseglass',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='pulseglass',
)

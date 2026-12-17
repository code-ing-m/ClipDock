# -*- mode: python ; coding: utf-8 -*-
import os

ROOT_DIR = os.path.abspath(os.path.join(SPECPATH, '..'))
SRC_DIR = os.path.join(ROOT_DIR, 'src')

a = Analysis(
    [os.path.join(ROOT_DIR, 'main.py')],
    pathex=[SRC_DIR, ROOT_DIR],
    binaries=[],
    datas=[('../assets/icon.ico', 'assets'), ('../assets/icon.png', 'assets'), ('../src/clipdock/ui/web/index.html', 'clipdock/ui/web')],
    hiddenimports=[
        'clipdock',
        'clipdock.ui',
        'clipdock.ui.main_window',
        'clipdock.ui.theme',
        'clipdock.core',
        'clipdock.core.config',
        'clipdock.core.downloader',
        'clipdock.core.updater',
        'clipdock.core.history',
        'clipdock.i18n',
        'clipdock.i18n.translations',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

splash = Splash(
    os.path.join(ROOT_DIR, 'assets', 'splash.png'),
    binaries=a.binaries,
    datas=a.datas,
    text_pos=None,
    text_size=12,
    minify_script=True,
    always_on_top=True,
)

exe = EXE(
    pyz,
    a.scripts,
    splash,
    splash.binaries,
    a.binaries,
    a.datas,
    [],
    name='ClipDock',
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
    icon=['../assets/icon.ico'],
)

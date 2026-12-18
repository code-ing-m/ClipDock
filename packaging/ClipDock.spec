# -*- mode: python ; coding: utf-8 -*-
import os
import shutil
from PyInstaller.utils.hooks import collect_data_files

ROOT_DIR = os.path.abspath(os.path.join(SPECPATH, '..'))
SRC_DIR = os.path.join(ROOT_DIR, 'src')
CERTIFI_DATAS = collect_data_files('certifi')

FFMPEG_BINARIES = []
try:
    import imageio_ffmpeg
    _ff_src = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    _ff_src = shutil.which('ffmpeg')
if _ff_src and os.path.exists(_ff_src):
    _ff_stage = os.path.join(ROOT_DIR, 'build', 'ffmpeg_stage')
    os.makedirs(_ff_stage, exist_ok=True)
    _ff_dst = os.path.join(_ff_stage, 'ffmpeg.exe')
    shutil.copy2(_ff_src, _ff_dst)
    FFMPEG_BINARIES.append((_ff_dst, '.'))

_deno_src = os.path.join(ROOT_DIR, 'packaging', 'deno.exe')
if not os.path.exists(_deno_src):
    _deno_src = shutil.which('deno')
if _deno_src and os.path.exists(_deno_src):
    FFMPEG_BINARIES.append((_deno_src, '.'))

a = Analysis(
    [os.path.join(ROOT_DIR, 'main.py')],
    pathex=[SRC_DIR, ROOT_DIR],
    binaries=FFMPEG_BINARIES,
    datas=[('../assets/icon.ico', 'assets'), ('../assets/icon.png', 'assets'), ('../src/clipdock/ui/web/index.html', 'clipdock/ui/web')] + CERTIFI_DATAS,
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
    text_pos=(24, 206),
    text_size=10,
    text_color='#9ca3af',
    minify_script=True,
    always_on_top=True,
)

ONEDIR = os.environ.get('CLIPDOCK_ONEDIR', '').strip().lower() in ('1', 'true', 'yes')

if ONEDIR:
    exe = EXE(
        pyz,
        a.scripts,
        splash,
        [],
        exclude_binaries=True,
        name='ClipDock',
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
        icon=['../assets/icon.ico'],
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        splash.binaries,
        strip=False,
        upx=True,
        upx_exclude=[],
        name='ClipDock',
    )
else:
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

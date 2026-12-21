# -*- mode: python ; coding: utf-8 -*-
import os
import shutil
import sys
from PyInstaller.utils.hooks import collect_data_files

IS_WIN = sys.platform == 'win32'
IS_MAC = sys.platform == 'darwin'
EXE_EXT = '.exe' if IS_WIN else ''
APP_ICON = '../assets/icon.ico' if IS_WIN else '../assets/icon.png'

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
    _ff_dst = os.path.join(_ff_stage, f'ffmpeg{EXE_EXT}')
    shutil.copy2(_ff_src, _ff_dst)
    FFMPEG_BINARIES.append((_ff_dst, '.'))

_deno_src = os.path.join(ROOT_DIR, 'packaging', f'deno{EXE_EXT}')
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

splash = None
if not IS_MAC:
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
    _onedir_args = [pyz, a.scripts]
    if splash is not None:
        _onedir_args.append(splash)
    _onedir_args.append([])
    exe = EXE(
        *_onedir_args,
        exclude_binaries=True,
        name='ClipDock',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=not IS_MAC,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=[APP_ICON],
    )
    _coll_args = [exe, a.binaries, a.datas]
    if splash is not None:
        _coll_args.append(splash.binaries)
    coll = COLLECT(
        *_coll_args,
        strip=False,
        upx=not IS_MAC,
        upx_exclude=[],
        name='ClipDock',
    )
    if IS_MAC:
        app = BUNDLE(
            coll,
            name='ClipDock.app',
            icon=APP_ICON,
            bundle_identifier='com.clipdock.app',
        )
else:
    _onefile_args = [pyz, a.scripts]
    if splash is not None:
        _onefile_args.extend([splash, splash.binaries])
    _onefile_args.extend([a.binaries, a.datas, []])
    exe = EXE(
        *_onefile_args,
        name='ClipDock',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=not IS_MAC,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=[APP_ICON],
    )

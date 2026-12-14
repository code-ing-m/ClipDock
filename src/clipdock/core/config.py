import os
import re
import subprocess
import sys


def parse_ver(v: str):
    nums = [int(x) for x in re.findall(r"\d+", v or "")]
    return tuple(nums) if nums else (0,)


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def get_project_root() -> str:
    if is_frozen():
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    # src/clipdock/core/config.py -> 4 levels up to project root
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def get_icon_path(ico_name: str = "icon.ico") -> str:
    base = get_project_root()
    asset_path = os.path.join(base, "assets", ico_name)
    if os.path.exists(asset_path):
        return asset_path
    return os.path.join(base, ico_name)


def silent_install(*packages):
    if is_frozen():
        raise RuntimeError("EXE 환경에서는 자동 설치 불가")
    si = None
    if os.name == "nt":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir", *packages],
        startupinfo=si,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

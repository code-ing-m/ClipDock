import json
import os
import re
import shutil
import subprocess
import sys
import tempfile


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


def atomic_write_json(file_path: str, data, *, indent: int = 2) -> None:
    """Write JSON data atomically via a temporary file and os.replace."""
    parent = os.path.dirname(os.path.abspath(file_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=parent or None)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, file_path)
    except Exception:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        raise


def export_config(config_path: str, backup_path: str) -> None:
    """Export configuration JSON to a backup file."""
    if not os.path.isfile(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")
    parent = os.path.dirname(backup_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copy2(config_path, backup_path)


def import_config(backup_path: str, config_path: str) -> dict:
    """Validate and restore configuration JSON from a backup file."""
    with open(backup_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("Invalid config backup: expected a JSON object.")
    parent = os.path.dirname(config_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copy2(backup_path, config_path)
    return data

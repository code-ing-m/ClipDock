"""Manage and update an external yt-dlp binary for frozen/exe builds."""

import os
import shutil
import subprocess
import sys
import tempfile
from typing import Optional

import requests


def get_ytdlp_bin_dir() -> str:
    """Return the platform-specific directory for storing the external yt-dlp binary."""
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "ClipDock", "bin")
    if sys.platform == "darwin":
        return os.path.join(
            os.path.expanduser("~"), "Library", "Application Support", "ClipDock", "bin"
        )
    xdg_data = os.environ.get("XDG_DATA_HOME") or os.path.join(
        os.path.expanduser("~"), ".local", "share"
    )
    return os.path.join(xdg_data, "ClipDock", "bin")


def get_ytdlp_binary_name() -> str:
    """Return the local executable filename for yt-dlp."""
    return "yt-dlp.exe" if sys.platform == "win32" else "yt-dlp"


def get_ytdlp_release_asset_name() -> str:
    """Return the official GitHub release asset name for the current OS."""
    if sys.platform == "win32":
        return "yt-dlp.exe"
    if sys.platform == "darwin":
        return "yt-dlp_macos"
    return "yt-dlp_linux"


def get_ytdlp_bin_path() -> str:
    """Return the full path to the managed external yt-dlp binary."""
    return os.path.join(get_ytdlp_bin_dir(), get_ytdlp_binary_name())


def has_external_ytdlp() -> bool:
    """Return True if the managed external yt-dlp binary exists."""
    return os.path.isfile(get_ytdlp_bin_path())


def get_external_ytdlp_version(timeout: int = 10) -> Optional[str]:
    """Return the version string of the external yt-dlp binary, or None if unavailable."""
    bin_path = get_ytdlp_bin_path()
    if not os.path.isfile(bin_path):
        return None
    try:
        res = subprocess.run(
            [bin_path, "--version"],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True,
        )
        return res.stdout.strip() or None
    except Exception:
        return None


def update_ytdlp_binary(timeout: int = 120) -> str:
    """Download or self-update the external yt-dlp binary and return its version.

    If the binary already exists, runs `yt-dlp -U` first; if that fails or the
    binary does not exist yet, downloads the latest release asset from GitHub.
    """
    bin_path = get_ytdlp_bin_path()
    os.makedirs(os.path.dirname(bin_path), exist_ok=True)

    if os.path.isfile(bin_path):
        try:
            subprocess.run(
                [bin_path, "-U"],
                capture_output=True,
                text=True,
                timeout=timeout,
                check=True,
            )
            ver = get_external_ytdlp_version()
            if ver:
                return ver
        except Exception:
            pass

    asset = get_ytdlp_release_asset_name()
    url = f"https://github.com/yt-dlp/yt-dlp/releases/latest/download/{asset}"

    fd, tmp_path = tempfile.mkstemp(prefix="ytdlp_", dir=os.path.dirname(bin_path))
    os.close(fd)
    try:
        with requests.get(url, stream=True, timeout=timeout) as resp:
            resp.raise_for_status()
            with open(tmp_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=65536):
                    if chunk:
                        f.write(chunk)
        if sys.platform != "win32":
            os.chmod(tmp_path, 0o755)
        shutil.move(tmp_path, bin_path)
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    return get_external_ytdlp_version() or "updated"

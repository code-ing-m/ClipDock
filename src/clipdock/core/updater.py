import hashlib
import os
import shutil
import sys
from typing import Optional


def get_platform_release_asset_names() -> tuple[str, ...]:
    """Return expected GitHub release asset filenames for the current OS."""
    if sys.platform == "win32":
        return ("ClipDock_Setup.exe", "ClipDock.zip")
    if sys.platform == "darwin":
        return ("ClipDock_macOS_arm64.dmg",)
    return ("ClipDock_Linux_x86_64.tar.gz",)


class UpdateBlockedError(RuntimeError):
    """Raised when an update cannot proceed (e.g. active download or hash mismatch)."""


def compute_sha256(file_path: str) -> str:
    """Compute the SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_sha256(file_path: str, expected_hash: str) -> bool:
    """Verify that a file's SHA-256 digest matches the expected hex string."""
    if not expected_hash:
        return False
    actual = compute_sha256(file_path)
    return actual.lower() == expected_hash.strip().lower()


def apply_update_with_rollback(
    target_path: str,
    new_file_path: str,
    expected_sha256: Optional[str] = None,
    is_downloading: bool = False,
) -> None:
    """Safely replace target_path with new_file_path, with hash check and rollback.

    Raises UpdateBlockedError if a download is in progress or hash verification fails.
    Restores the original target_path from backup if replacement fails.
    """
    if is_downloading:
        raise UpdateBlockedError("Cannot apply update while a download is in progress.")

    if expected_sha256 is not None and not verify_sha256(new_file_path, expected_sha256):
        raise UpdateBlockedError("SHA-256 verification failed for update package.")

    backup_path = f"{target_path}.bak"
    had_original = os.path.exists(target_path)

    if had_original:
        shutil.copy2(target_path, backup_path)

    try:
        shutil.copy2(new_file_path, target_path)
    except Exception as exc:
        if had_original and os.path.exists(backup_path):
            shutil.copy2(backup_path, target_path)
        raise RuntimeError(f"Update failed and was rolled back: {exc}") from exc
    finally:
        if os.path.exists(backup_path):
            try:
                os.remove(backup_path)
            except OSError:
                pass

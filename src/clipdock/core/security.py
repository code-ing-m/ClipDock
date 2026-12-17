"""Security utilities for URL validation, path sanitization, and safe filename handling."""

import ipaddress
import os
import re
import unicodedata
from urllib.parse import urlparse


_ALLOWED_SCHEMES = {"http", "https"}
_INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED_WINDOWS_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def validate_url(url: str, *, allow_private_ips: bool = False) -> str:
    """Validate that a URL uses http/https and does not target disallowed hosts.

    Returns the stripped URL if valid; raises ValueError otherwise.
    """
    if not isinstance(url, str):
        raise ValueError("URL must be a string.")
    cleaned = url.strip()
    if not cleaned:
        raise ValueError("URL cannot be empty.")

    parsed = urlparse(cleaned)
    scheme = (parsed.scheme or "").lower()
    if scheme not in _ALLOWED_SCHEMES:
        raise ValueError(f"Unsupported URL scheme: {scheme or 'none'}. Only http/https are allowed.")

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        raise ValueError("URL must include a valid hostname.")

    if not allow_private_ips:
        if hostname in ("localhost", "localhost.localdomain"):
            raise ValueError("Localhost URLs are not allowed.")
        try:
            ip = ipaddress.ip_address(hostname)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                raise ValueError(f"Disallowed IP address: {hostname}")
        except ValueError as exc:
            # If it's not an IP literal (e.g. a domain name), ip_address raises ValueError.
            # Re-raise only if it was our own disallowed IP error.
            if "Disallowed IP address" in str(exc):
                raise

    return cleaned


def sanitize_filename(name: str, default: str = "download") -> str:
    """Sanitize a string for safe use as a Windows/POSIX filename."""
    if not isinstance(name, str):
        return default
    name = unicodedata.normalize("NFC", name)
    cleaned = _INVALID_FILENAME_CHARS.sub("_", name).strip(" .")
    if not cleaned:
        return default
    stem, ext = os.path.splitext(cleaned)
    if stem.upper() in _RESERVED_WINDOWS_NAMES:
        cleaned = f"_{stem}{ext}"
    return cleaned[:200]


def ensure_safe_path(base_dir: str, target_path: str) -> str:
    """Ensure target_path resolves inside base_dir (prevents path traversal).

    Returns the resolved absolute path; raises ValueError if it escapes base_dir.
    """
    base_abs = os.path.abspath(base_dir)
    target_abs = os.path.abspath(os.path.join(base_abs, target_path) if not os.path.isabs(target_path) else target_path)
    try:
        common = os.path.commonpath([base_abs, target_abs])
    except ValueError as exc:
        raise ValueError("Path is on a different drive than base directory.") from exc
    if common != base_abs:
        raise ValueError("Path traversal detected: target escapes base directory.")
    return target_abs

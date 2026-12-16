import os
import pytest

from clipdock.core.security import ensure_safe_path, sanitize_filename, validate_url


def test_validate_url_allows_http_https():
    assert validate_url("  https://www.youtube.com/watch?v=dQw4w9WgXcQ  ") == "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    assert validate_url("http://example.com/video") == "http://example.com/video"


@pytest.mark.parametrize(
    "bad_url",
    [
        "",
        "   ",
        "file:///C:/Windows/System32/cmd.exe",
        "javascript:alert(1)",
        "ftp://example.com/file",
        "http://localhost:8080/admin",
        "http://127.0.0.1/secret",
        "http://192.168.1.1/router",
        "http://10.0.0.1/internal",
    ],
)
def test_validate_url_blocks_unsafe_inputs(bad_url):
    with pytest.raises(ValueError):
        validate_url(bad_url)


def test_sanitize_filename():
    assert sanitize_filename('bad<>:"/\\|?*name.mp4') == "bad_________name.mp4"
    assert sanitize_filename("CON.txt") == "_CON.txt"
    assert sanitize_filename("   ...") == "download"


def test_ensure_safe_path_blocks_traversal(tmp_path):
    base = str(tmp_path)
    safe = ensure_safe_path(base, "videos/clip.mp4")
    assert safe.startswith(os.path.abspath(base))

    with pytest.raises(ValueError):
        ensure_safe_path(base, "../outside.txt")

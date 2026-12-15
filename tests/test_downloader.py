import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))

from clipdock.core import downloader


def test_base_opts_defaults():
    opts = downloader.base_opts()
    assert opts["quiet"] is True
    assert opts["no_warnings"] is True
    assert opts["retries"] == 10
    assert opts["fragment_retries"] == 10
    assert opts["extractor_retries"] == 5
    assert opts["file_access_retries"] == 3
    assert opts["socket_timeout"] == 30
    assert opts["geo_bypass"] is True
    assert opts["ignoreerrors"] is False
    assert opts["cachedir"] is False


def test_make_opts_merges_extra():
    opts = downloader.make_opts({"format": "best", "retries": 5})
    assert opts["format"] == "best"
    assert opts["retries"] == 5


def test_make_opts_cookies_from_browser(monkeypatch):
    monkeypatch.setitem(downloader.YT_COOKIE_CFG, "source", "chrome")
    monkeypatch.setitem(downloader.YT_COOKIE_CFG, "file", "")
    opts = downloader.make_opts({})
    assert opts["cookiesfrombrowser"] == ("chrome",)
    assert "cookiefile" not in opts


def test_make_opts_cookies_from_file(monkeypatch, tmp_path):
    cookie_file = tmp_path / "cookies.txt"
    cookie_file.write_text("# Netscape HTTP Cookie File\n")
    monkeypatch.setitem(downloader.YT_COOKIE_CFG, "source", "file")
    monkeypatch.setitem(downloader.YT_COOKIE_CFG, "file", str(cookie_file))
    opts = downloader.make_opts({})
    assert opts["cookiefile"] == str(cookie_file)
    assert "cookiesfrombrowser" not in opts


def test_make_opts_none_extra():
    opts = downloader.make_opts(None)
    assert opts["retries"] == 10

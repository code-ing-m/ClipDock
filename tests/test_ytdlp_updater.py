import os
from unittest.mock import MagicMock, patch

from clipdock.core import ytdlp_updater


def test_get_ytdlp_bin_path_windows(monkeypatch):
    monkeypatch.setattr(ytdlp_updater.sys, "platform", "win32")
    monkeypatch.setenv("LOCALAPPDATA", r"C:\Users\Test\AppData\Local")
    path = ytdlp_updater.get_ytdlp_bin_path()
    assert path.endswith(os.path.join("ClipDock", "bin", "yt-dlp.exe"))
    assert ytdlp_updater.get_ytdlp_release_asset_name() == "yt-dlp.exe"


def test_get_ytdlp_bin_path_macos(monkeypatch):
    monkeypatch.setattr(ytdlp_updater.sys, "platform", "darwin")
    path = ytdlp_updater.get_ytdlp_bin_path()
    assert path.endswith(os.path.join("Library", "Application Support", "ClipDock", "bin", "yt-dlp"))
    assert ytdlp_updater.get_ytdlp_release_asset_name() == "yt-dlp_macos"


def test_get_ytdlp_bin_path_linux(monkeypatch):
    monkeypatch.setattr(ytdlp_updater.sys, "platform", "linux")
    monkeypatch.setenv("XDG_DATA_HOME", "/tmp/xdg")
    path = ytdlp_updater.get_ytdlp_bin_path()
    assert path == os.path.join("/tmp/xdg", "ClipDock", "bin", "yt-dlp")
    assert ytdlp_updater.get_ytdlp_release_asset_name() == "yt-dlp_linux"


def test_update_ytdlp_binary_downloads_when_missing(tmp_path, monkeypatch):
    bin_path = tmp_path / "bin" / "yt-dlp.exe"
    monkeypatch.setattr(ytdlp_updater, "get_ytdlp_bin_path", lambda: str(bin_path))
    monkeypatch.setattr(ytdlp_updater, "get_external_ytdlp_version", lambda: "2026.12.21")

    mock_resp = MagicMock()
    mock_resp.iter_content.return_value = [b"fake-binary"]
    mock_resp.__enter__.return_value = mock_resp
    mock_resp.__exit__.return_value = False

    with patch.object(ytdlp_updater.requests, "get", return_value=mock_resp) as mock_get:
        ver = ytdlp_updater.update_ytdlp_binary()

    assert ver == "2026.12.21"
    assert bin_path.read_bytes() == b"fake-binary"
    mock_get.assert_called_once()

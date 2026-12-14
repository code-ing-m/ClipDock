import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))

from clipdock.core import downloader
from clipdock.core.history import DownloadHistory


def test_history_add_and_search(tmp_path):
    hist_file = tmp_path / "history.json"
    hist = DownloadHistory(str(hist_file))
    hist.add_entry("Python Tutorial", "https://youtu.be/abc", "C:/Downloads/py.mp4")
    hist.add_entry("Lo-fi Beats", "https://youtu.be/xyz", "C:/Downloads/lofi.mp3")

    assert len(hist.search("")) == 2
    assert len(hist.search("python")) == 1
    assert hist.search("xyz")[0]["title"] == "Lo-fi Beats"

    # Reload from disk
    hist2 = DownloadHistory(str(hist_file))
    assert len(hist2.search("")) == 2


def test_make_opts_subtitles_metadata_chapters():
    opts = downloader.make_opts(
        {},
        embed_subtitles=True,
        embed_metadata=True,
        embed_chapters=True,
        resume=True,
    )
    assert opts["continuedl"] is True
    assert opts["writesubtitles"] is True
    assert opts["embedsubtitles"] is True
    assert opts["addmetadata"] is True
    assert opts["embedchapters"] is True

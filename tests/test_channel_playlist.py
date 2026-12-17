import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from clipdock.i18n.translations import I18N
from clipdock.ui.webview_app import ClipDockApi, _is_channel_url, _is_playlist_url


def test_url_detection():
    assert _is_channel_url("https://www.youtube.com/@somechannel")
    assert _is_channel_url("https://www.youtube.com/channel/UC12345")
    assert not _is_channel_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    assert _is_playlist_url("https://www.youtube.com/playlist?list=PL12345")
    assert not _is_playlist_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")


def test_i18n_12_languages_have_group_keys():
    required = [
        "cat_videos",
        "cat_shorts",
        "cat_live",
        "cat_other",
        "videos_count_unit",
        "select_all",
        "deselect_all",
        "start_download",
        "playlist_numbering",
    ]
    assert len(I18N) == 12
    for lang, strings in I18N.items():
        for key in required:
            assert key in strings, f"Missing {key} in {lang}"


def test_group_checks_numbering_and_progress(monkeypatch):
    api = ClipDockApi()
    monkeypatch.setattr(api, "_run_download", lambda item_id: None)
    api._groups.append({
        "id": "g1",
        "kind": "playlist",
        "url": "https://www.youtube.com/playlist?list=PL1",
        "title": "My Playlist",
        "thumbnail": "https://example.com/thumb.jpg",
        "status": "ready",
        "error": "",
        "format": "mp4",
        "quality": "최고 화질",
        "numbering": False,
        "total_count": 2,
        "categories": [
            {
                "key": "playlist",
                "title": "My Playlist",
                "entries": [
                    {"id": "e1", "index": 1, "title": "First", "url": "https://youtu.be/1", "checked": True, "status": "pending", "progress": 0.0, "item_id": None},
                    {"id": "e2", "index": 2, "title": "Second", "url": "https://youtu.be/2", "checked": True, "status": "pending", "progress": 0.0, "item_id": None},
                ],
            }
        ],
    })

    api.toggle_group_item("g1", "playlist", "e2", False)
    snap = api._compute_groups_snapshot()[0]
    assert snap["checked_count"] == 1

    api.set_group_checks("g1", "playlist", True)
    api.toggle_group_numbering("g1", True)
    created = api.start_group_download("g1")
    assert len(created) == 2
    assert created[0]["prefix"] == "1. "
    assert created[0]["title"] == "First"
    assert created[1]["prefix"] == "2. "
    assert created[1]["title"] == "Second"
    assert created[0]["subfolder"] == "My Playlist"


def test_group_pause_and_cancel():
    api = ClipDockApi()
    api._groups.append({
        "id": "g2",
        "kind": "playlist",
        "url": "https://youtube.com/playlist?list=PL2",
        "title": "P2",
        "status": "downloading",
        "numbering": False,
        "categories": [{"key": "playlist", "entries": []}],
    })
    api._items.append({"id": "i1", "group_id": "g2", "status": "downloading", "paused": False, "progress": 10.0})
    api._items.append({"id": "i2", "group_id": "g2", "status": "downloading", "paused": False, "progress": 20.0})

    api.toggle_pause_group("g2")
    g_items = [it for it in api._items if it.get("group_id") == "g2"]
    assert all(it["status"] == "paused" and it["paused"] for it in g_items)
    assert next(g for g in api._compute_groups_snapshot() if g["id"] == "g2")["paused"] is True

    api.toggle_pause_group("g2")
    assert all(it["status"] == "downloading" and not it["paused"] for it in g_items)
    assert next(g for g in api._compute_groups_snapshot() if g["id"] == "g2")["paused"] is False

    api.cancel_group("g2")
    assert all(it["status"] == "cancelling" for it in g_items)
    assert next(g for g in api._groups if g["id"] == "g2")["status"] == "cancelled"

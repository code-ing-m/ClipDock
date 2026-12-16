import pytest

from clipdock.core.downloader import classify_download_error
from clipdock.core.queue import DownloadQueue


def test_queue_lifecycle_and_concurrency():
    q = DownloadQueue(max_concurrent=1)
    item1 = q.enqueue("https://www.youtube.com/watch?v=abc", preset="1080p", title="Video 1")
    item2 = q.enqueue("https://www.youtube.com/watch?v=def", preset="audio_mp3", title="Video 2")

    first = q.next_pending()
    assert first is not None and first.id == item1.id
    assert first.status == "downloading"

    # max_concurrent=1 should block second item
    assert q.next_pending() is None

    q.set_status(item1.id, "completed")
    second = q.next_pending()
    assert second is not None and second.id == item2.id


def test_queue_pause_resume_and_validation():
    q = DownloadQueue()
    item = q.enqueue("https://example.com/v")
    assert q.pause(item.id)
    assert q.list_items("paused")[0].id == item.id
    assert q.resume(item.id)
    assert q.list_items("pending")[0].id == item.id

    with pytest.raises(ValueError):
        q.enqueue("file:///etc/passwd")
    with pytest.raises(ValueError):
        q.enqueue("https://example.com/v", preset="nonexistent")


def test_classify_download_error():
    cat, msg = classify_download_error("ERROR: Sign in to confirm your age")
    assert cat == "auth_or_age"
    assert "쿠키" in msg

    cat2, _ = classify_download_error("This video is private")
    assert cat2 == "private"

    cat3, _ = classify_download_error("urlopen error timed out")
    assert cat3 == "network"

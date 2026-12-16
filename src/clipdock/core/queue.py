"""Thread-safe download queue and quality preset definitions."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import threading
import uuid
from typing import Dict, List, Optional

from clipdock.core.security import validate_url


PRESETS: Dict[str, Dict[str, object]] = {
    "best_mp4": {
        "label": "최고 화질 (MP4)",
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
    },
    "1080p": {
        "label": "Full HD (1080p)",
        "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]",
        "merge_output_format": "mp4",
    },
    "720p": {
        "label": "HD (720p)",
        "format": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]",
        "merge_output_format": "mp4",
    },
    "audio_mp3": {
        "label": "오디오 추출 (MP3)",
        "format": "bestaudio/best",
        "extract_audio": True,
        "audio_format": "mp3",
    },
}


@dataclass
class DownloadItem:
    url: str
    preset: str = "best_mp4"
    title: str = ""
    status: str = "pending"  # pending | downloading | paused | completed | failed | cancelled
    error: str = ""
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class DownloadQueue:
    """Thread-safe download queue with URL validation and state transitions."""

    def __init__(self, max_concurrent: int = 2):
        self._lock = threading.RLock()
        self._items: List[DownloadItem] = []
        self.max_concurrent = max(1, int(max_concurrent))

    def enqueue(self, url: str, preset: str = "best_mp4", title: str = "") -> DownloadItem:
        clean_url = validate_url(url)
        if preset not in PRESETS:
            raise ValueError(f"Unknown preset: {preset}")
        item = DownloadItem(url=clean_url, preset=preset, title=title)
        with self._lock:
            self._items.append(item)
        return item

    def list_items(self, status: Optional[str] = None) -> List[DownloadItem]:
        with self._lock:
            if status is None:
                return list(self._items)
            return [i for i in self._items if i.status == status]

    def next_pending(self) -> Optional[DownloadItem]:
        with self._lock:
            active = sum(1 for i in self._items if i.status == "downloading")
            if active >= self.max_concurrent:
                return None
            for item in self._items:
                if item.status == "pending":
                    item.status = "downloading"
                    return item
        return None

    def set_status(self, item_id: str, status: str, error: str = "") -> bool:
        with self._lock:
            for item in self._items:
                if item.id == item_id:
                    item.status = status
                    item.error = error
                    return True
        return False

    def cancel(self, item_id: str) -> bool:
        return self.set_status(item_id, "cancelled")

    def pause(self, item_id: str) -> bool:
        return self.set_status(item_id, "paused")

    def resume(self, item_id: str) -> bool:
        with self._lock:
            for item in self._items:
                if item.id == item_id and item.status == "paused":
                    item.status = "pending"
                    return True
        return False

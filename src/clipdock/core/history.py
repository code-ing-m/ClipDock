import json
import os
import threading
from datetime import datetime, timezone
from typing import Dict, List, Optional


class DownloadHistory:
    """Thread-safe persistent JSON-backed download history with search support."""

    def __init__(self, history_file: str):
        self.history_file = history_file
        self._lock = threading.RLock()
        self._entries: List[Dict[str, str]] = []
        self.load()

    def load(self) -> None:
        with self._lock:
            if os.path.isfile(self.history_file):
                try:
                    with open(self.history_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    if isinstance(data, list):
                        self._entries = [e for e in data if isinstance(e, dict)]
                except (OSError, json.JSONDecodeError):
                    self._entries = []

    def save(self) -> None:
        from clipdock.core.config import atomic_write_json
        with self._lock:
            atomic_write_json(self.history_file, list(self._entries), indent=2)

    def add_entry(self, title: str, url: str, output_path: str, status: str = "completed") -> Dict[str, str]:
        entry = {
            "title": title,
            "url": url,
            "output_path": output_path,
            "status": status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        with self._lock:
            self._entries.insert(0, entry)
            self.save()
        return entry

    def search(self, query: str, status: Optional[str] = None) -> List[Dict[str, str]]:
        q = (query or "").strip().lower()
        with self._lock:
            entries = list(self._entries)
        if status:
            entries = [e for e in entries if e.get("status") == status]
        if not q:
            return entries
        return [
            e for e in entries
            if q in e.get("title", "").lower() or q in e.get("url", "").lower()
        ]

    def remove_entry(self, timestamp: str) -> bool:
        """Remove the first entry matching the given ISO timestamp."""
        with self._lock:
            for idx, entry in enumerate(self._entries):
                if entry.get("timestamp") == timestamp:
                    self._entries.pop(idx)
                    self.save()
                    return True
        return False

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()
            self.save()

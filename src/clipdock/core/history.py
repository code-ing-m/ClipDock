import json
import os
from datetime import datetime, timezone
from typing import Dict, List


class DownloadHistory:
    """Persistent JSON-backed download history with search support."""

    def __init__(self, history_file: str):
        self.history_file = history_file
        self._entries: List[Dict[str, str]] = []
        self.load()

    def load(self) -> None:
        if os.path.isfile(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self._entries = data
            except (OSError, json.JSONDecodeError):
                self._entries = []

    def save(self) -> None:
        parent = os.path.dirname(self.history_file)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self._entries, f, ensure_ascii=False, indent=2)

    def add_entry(self, title: str, url: str, output_path: str, status: str = "completed") -> Dict[str, str]:
        entry = {
            "title": title,
            "url": url,
            "output_path": output_path,
            "status": status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._entries.insert(0, entry)
        self.save()
        return entry

    def search(self, query: str) -> List[Dict[str, str]]:
        q = (query or "").strip().lower()
        if not q:
            return list(self._entries)
        return [
            e for e in self._entries
            if q in e.get("title", "").lower() or q in e.get("url", "").lower()
        ]

    def clear(self) -> None:
        self._entries.clear()
        self.save()

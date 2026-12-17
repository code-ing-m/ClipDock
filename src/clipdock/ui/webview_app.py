import json
import os
import re
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

import webview

from clipdock import CURRENT_VERSION
from clipdock.core.config import atomic_write_json, export_config, import_config
import yt_dlp
from clipdock.core.downloader import (
    FFMPEG_EXE,
    classify_download_error,
    extract_info_with_fallback,
    make_opts,
)
from clipdock.core.security import validate_url


def _default_download_dir() -> str:
    videos = Path.home() / "Videos" / "ClipDock"
    videos.mkdir(parents=True, exist_ok=True)
    return str(videos)


def _config_path() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).parent
    else:
        base = Path(__file__).resolve().parents[3]
    return base / "config.json"


def _load_config() -> Dict[str, Any]:
    path = _config_path()
    defaults: Dict[str, Any] = {
        "download_dir": _default_download_dir(),
        "format": "mp4",
        "quality": "최고 화질",
        "light_mode": False,
        "accent": "#6d5dfc",
        "max_workers": 4,
        "speed_limit": "Unlimited",
        "filename_tpl": "%(title)s.%(ext)s",
        "h264_prefer": True,
        "subtitles": False,
        "embed_thumbnail": True,
        "embed_chapters": True,
        "playlist_subfolder": False,
        "force_ipv4": False,
        "clipboard_watch": False,
        "notify_popup": True,
        "notify_sound": True,
        "auto_check_update": True,
        "enable_log": False,
        "minimize_to_tray": False,
        "language": "ko",
        "cookie_browser": "None",
    }
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                defaults.update(data)
        except Exception:
            pass
    return defaults


def _guess_thumbnail(url: str) -> str:
    match = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})", url)
    if not match:
        return ""
    return f"https://i.ytimg.com/vi/{match.group(1)}/mqdefault.jpg"


def _format_bytes(size: float) -> str:
    """Format byte count into human-readable string."""
    if not size or size <= 0:
        return ""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024.0 or unit == "TB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return ""


def _parse_timestamp(ts: str) -> Optional[float]:
    """Parse 'HH:MM:SS', 'MM:SS', or seconds string into float seconds."""
    val = (ts or "").strip()
    if not val:
        return None
    parts = val.split(":")
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        return None
    if len(nums) == 1:
        return max(0.0, nums[0])
    if len(nums) == 2:
        return max(0.0, nums[0] * 60.0 + nums[1])
    if len(nums) == 3:
        return max(0.0, nums[0] * 3600.0 + nums[1] * 60.0 + nums[2])
    return None


def _parse_speed_limit(val: str) -> Optional[int]:
    if not val or val == "Unlimited":
        return None
    parts = val.strip().split()
    try:
        num = float(parts[0])
        unit = parts[1].upper() if len(parts) > 1 else "MB/S"
        if "KB" in unit:
            return int(num * 1024)
        return int(num * 1024 * 1024)
    except Exception:
        return None


def _build_format_selector(fmt: str, quality: str, h264: bool) -> str:
    if fmt in ("mp3", "m4a", "flac", "wav"):
        return "bestaudio/best"
    q_map = {
        "1080p": "[height<=1080]",
        "720p": "[height<=720]",
        "480p": "[height<=480]",
        "360p": "[height<=360]",
    }
    h = q_map.get(quality, "")
    if fmt == "mp4" and h264:
        return f"bestvideo{h}[vcodec^=avc1]+bestaudio[ext=m4a]/bestvideo{h}+bestaudio/best{h}/best"
    return f"bestvideo{h}+bestaudio/best{h}/best"


from clipdock.i18n.translations import I18N


def _history_path() -> Path:
    return _config_path().parent / "history.json"


def _load_history() -> List[Dict[str, Any]]:
    p = _history_path()
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, list):
                for item in data:
                    if item.get("status") in ("downloading", "waiting"):
                        item["status"] = "failed"
                        item["status_label"] = "중단됨"
                return data
        except Exception:
            pass
    return []


def _save_history(items: List[Dict[str, Any]]) -> None:
    try:
        atomic_write_json(str(_history_path()), items[-200:])
    except Exception:
        pass


class ClipDockApi:
    """PyWebView JS-Python bridge for ClipDock."""

    def __init__(self):
        self._window: Optional[webview.Window] = None
        self._config: Dict[str, Any] = _load_config()
        self._items: List[Dict[str, Any]] = _load_history()
        self._logs: List[str] = ["[ClipDock] 앱이 시작되었습니다."]
        self._cancel_flags: Dict[str, bool] = {}
        self._pause_events: Dict[str, threading.Event] = {}
        self._global_pause = threading.Event()
        self._global_pause.set()
        self._global_paused = False
        self._lock = threading.Lock()
        self._maximized = False
        self._minimized = False
        self._status_text = "준비 완료"
        self._toast_seq = 0
        self._toast_msg = ""
        self._toast_actions: List[str] = []
        self._icon_uri = self._resolve_icon_uri()

    def _resolve_icon_uri(self) -> str:
        base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[3]
        png = base / "assets" / "icon.png"
        return png.as_uri() if png.exists() else ""

    def _is_window_minimized(self) -> bool:
        if self._minimized:
            return True
        if sys.platform != "win32" or not self._window:
            return False
        try:
            import ctypes
            own_hwnd = ctypes.windll.user32.FindWindowW(None, "ClipDock")
            if own_hwnd:
                return bool(ctypes.windll.user32.IsIconic(own_hwnd))
        except Exception:
            pass
        return False

    def _show_windows_toast(self, title: str, msg: str, actions: Optional[List[str]] = None) -> None:
        if sys.platform != "win32":
            return
        try:
            from winotify import Notification
            icon_path = str((Path(__file__).resolve().parents[3] / "assets" / "icon.ico"))
            toast = Notification(
                app_id="ClipDock",
                title=title,
                msg=msg,
                icon=icon_path if os.path.exists(icon_path) else "",
                launch="clipdock://focus",
            )
            if actions and "업데이트" in msg:
                toast.add_actions(label="업데이트 페이지 열기", launch="https://github.com/code-ing-m/ClipDock/releases/latest")
            toast.show()
        except Exception:
            pass

    def attach_window(self, window: webview.Window) -> None:
        self._window = window
        try:
            window.events.minimized += lambda: setattr(self, "_minimized", True)
            window.events.restored += lambda: setattr(self, "_minimized", False)
        except Exception:
            pass

    def _notify_toast(self, msg: str, actions: Optional[List[str]] = None) -> None:
        if self._config.get("notify_sound", True) and sys.platform == "win32":
            try:
                import winsound
                winsound.MessageBeep(winsound.MB_OK)
            except Exception:
                pass
        if self._is_window_minimized():
            self._show_windows_toast("ClipDock", msg, actions=actions)
            return
        self._toast_seq += 1
        self._toast_msg = msg
        self._toast_actions = actions or []

    def respond_toast(self, answer: str) -> None:
        self._toast_actions = []
        if answer in ("yes", "예"):
            if "업데이트" in self._toast_msg:
                import webbrowser
                webbrowser.open("https://github.com/code-ing-m/ClipDock/releases/latest")
            else:
                self.open_folder()

    def get_state(self) -> Dict[str, Any]:
        with self._lock:
            lang = self._config.get("language", "ko")
            return {
                "version": CURRENT_VERSION,
                "is_frozen": getattr(sys, "frozen", False),
                "icon_uri": self._icon_uri,
                "config": dict(self._config),
                "strings": I18N.get(lang, I18N.get("ko", {})),
                "items": list(self._items),
                "logs": list(self._logs[-200:]),
                "status_text": self._status_text,
                "global_paused": self._global_paused,
                "toast_seq": self._toast_seq,
                "toast_msg": self._toast_msg,
                "toast_actions": list(self._toast_actions),
            }

    def _log(self, msg: str) -> None:
        ts = time.strftime("%H:%M:%S")
        with self._lock:
            self._logs.append(f"[{ts}] {msg}")
            if len(self._logs) > 300:
                self._logs = self._logs[-200:]

    def remove_item(self, item_id: str, delete_file: bool = False) -> None:
        filepath = ""
        with self._lock:
            for x in self._items:
                if x["id"] == item_id:
                    filepath = x.get("filepath") or ""
                    break
            self._items = [x for x in self._items if x["id"] != item_id]
        _save_history(self._items)
        if delete_file and filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
                self._log(f"파일 삭제됨: {filepath}")
            except Exception as exc:
                self._log(f"파일 삭제 실패: {exc}")

    def update_setting(self, key: str, value: Any) -> Dict[str, Any]:
        self._config[key] = value
        self._log(f"설정 변경: {key} = {value}")
        atomic_write_json(str(_config_path()), self._config)
        return dict(self._config)

    def reset_accent(self) -> Dict[str, Any]:
        return self.update_setting("accent", "#6d5dfc")

    def check_update(self) -> None:
        def _worker():
            try:
                import requests
                r = requests.get(
                    "https://api.github.com/repos/code-ing-m/ClipDock/releases/latest",
                    headers={"User-Agent": "ClipDock"},
                    timeout=8,
                )
                if r.status_code == 200:
                    tag = (r.json().get("tag_name") or "").lstrip("v")
                    if tag and tag != CURRENT_VERSION:
                        self._notify_toast(f"새 버전 v{tag} 이(가) 있습니다! 업데이트하시겠습니까?", actions=["예", "아니오"])
                    else:
                        self._notify_toast(f"현재 최신 버전(v{CURRENT_VERSION})입니다.")
                else:
                    self._notify_toast("업데이트 확인에 실패했습니다.")
            except Exception as exc:
                self._notify_toast(f"업데이트 확인 오류: {exc}")

        threading.Thread(target=_worker, daemon=True).start()

    def pick_folder(self) -> Optional[str]:
        if not self._window:
            return None
        result = self._window.create_file_dialog(webview.FileDialog.FOLDER)
        if result and len(result) > 0:
            folder = result[0]
            self.update_setting("download_dir", folder)
            return folder
        return None

    def open_folder(self) -> None:
        folder = self._config.get("download_dir") or _default_download_dir()
        os.makedirs(folder, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(folder)

    def play_file(self, item_id: str) -> None:
        fp = ""
        with self._lock:
            for x in self._items:
                if x["id"] == item_id:
                    fp = x.get("filepath") or ""
                    break
        if fp and os.path.exists(fp) and sys.platform == "win32":
            os.startfile(fp)

    def reveal_file(self, item_id: str) -> None:
        fp = ""
        with self._lock:
            for x in self._items:
                if x["id"] == item_id:
                    fp = x.get("filepath") or ""
                    break
        if fp and os.path.exists(fp) and sys.platform == "win32":
            subprocess.Popen(["explorer", "/select,", os.path.normpath(fp)])
        else:
            self.open_folder()

    def redownload_as(self, item_id: str, fmt: str) -> None:
        url = ""
        qual = self._config.get("quality", "최고 화질")
        with self._lock:
            for x in self._items:
                if x["id"] == item_id:
                    url = x.get("url") or ""
                    break
        if url:
            self.add_download(url, fmt, qual)

    def backup_config(self) -> bool:
        if not self._window:
            return False
        dst = self._window.create_file_dialog(
            webview.FileDialog.SAVE,
            save_filename="clipdock_config_backup.json",
            file_types=("JSON (*.json)",),
        )
        if dst:
            path = dst[0] if isinstance(dst, (list, tuple)) else dst
            atomic_write_json(str(_config_path()), self._config)
            export_config(str(_config_path()), path)
            self._notify_toast("설정이 백업되었습니다.")
            return True
        return False

    def restore_config(self) -> Optional[Dict[str, Any]]:
        if not self._window:
            return None
        src = self._window.create_file_dialog(
            webview.FileDialog.OPEN,
            file_types=("JSON (*.json)",),
        )
        if src:
            path = src[0] if isinstance(src, (list, tuple)) else src
            import_config(path, str(_config_path()))
            self._config = _load_config()
            self._notify_toast("설정이 복원되었습니다.")
            return dict(self._config)
        return None

    def read_clipboard_url(self) -> str:
        """Return clipboard text if it looks like a YouTube URL, else empty string."""
        try:
            import tkinter as tk
            r = tk.Tk()
            r.withdraw()
            text = r.clipboard_get() or ""
            r.destroy()
        except Exception:
            return ""
        text = text.strip()
        if re.search(r"https?://(www\.|m\.)?(youtube\.com|youtu\.be)/", text):
            return text.splitlines()[0].strip()
        return ""

    def paste_and_download(self, fmt: str, quality: str) -> List[Dict[str, Any]]:
        text = ""
        try:
            import tkinter as tk
            r = tk.Tk()
            r.withdraw()
            text = r.clipboard_get()
            r.destroy()
        except Exception:
            text = ""
        if not text.strip():
            self._status_text = "클립보드가 비어 있습니다"
            return []
        return self.add_download(text, fmt, quality)

    def preview_url(self, raw_url: str) -> Dict[str, Any]:
        """Fetch lightweight metadata for a URL (video or playlist) without downloading."""
        try:
            url = validate_url(raw_url.strip())
        except ValueError as exc:
            return {"ok": False, "error": str(exc)}
        opts = make_opts(
            {"extract_flat": "in_playlist", "noplaylist": False},
            force_ipv4=bool(self._config.get("force_ipv4", False)),
        )
        browser = self._config.get("cookie_browser")
        if browser and browser != "None":
            opts["cookiesfrombrowser"] = (browser.lower(),)
        try:
            info = extract_info_with_fallback(yt_dlp.YoutubeDL, url, opts, download=False, log_fn=self._log)
        except Exception as exc:
            _, friendly = classify_download_error(exc)
            return {"ok": False, "error": friendly}
        if not info:
            return {"ok": False, "error": "영상 정보를 가져올 수 없습니다."}
        is_playlist = info.get("_type") == "playlist" or bool(info.get("entries"))
        entries = []
        if is_playlist:
            for e in (info.get("entries") or [])[:50]:
                if not e:
                    continue
                entries.append({
                    "title": e.get("title") or e.get("url") or "제목 없음",
                    "url": e.get("webpage_url") or e.get("url") or "",
                    "duration": e.get("duration") or 0,
                })
        return {
            "ok": True,
            "url": url,
            "title": info.get("title") or url,
            "uploader": info.get("uploader") or info.get("channel") or "",
            "duration": info.get("duration") or 0,
            "thumbnail": info.get("thumbnail") or _guess_thumbnail(url),
            "is_playlist": is_playlist,
            "entries": entries,
        }

    def add_download(
        self,
        raw_urls: str,
        fmt: str,
        quality: str,
        start_time: str = "",
        end_time: str = "",
    ) -> List[Dict[str, Any]]:
        urls = [u.strip() for u in raw_urls.splitlines() if u.strip()]
        created: List[Dict[str, Any]] = []
        for raw_url in urls:
            item_id = str(uuid.uuid4())[:8]
            try:
                url = validate_url(raw_url)
                validation_error = ""
            except ValueError as exc:
                url = raw_url
                validation_error = str(exc)
            item = {
                "id": item_id,
                "url": url,
                "title": url,
                "format": fmt,
                "quality": quality,
                "kind": "audio" if fmt in ("mp3", "m4a", "flac", "wav") else "video",
                "status": "failed" if validation_error else "downloading",
                "progress": 0.0,
                "speed": "",
                "size_text": "",
                "error": validation_error,
                "thumbnail": _guess_thumbnail(url),
                "filepath": "",
                "paused": False,
                "start_time": (start_time or "").strip(),
                "end_time": (end_time or "").strip(),
            }
            pause_ev = threading.Event()
            pause_ev.set()
            with self._lock:
                self._items.insert(0, item)
                self._cancel_flags[item_id] = False
                self._pause_events[item_id] = pause_ev
                self._refresh_status_locked()
            created.append(item)
            if not validation_error:
                threading.Thread(target=self._run_download, args=(item_id,), daemon=True).start()
        return created

    def _run_download(self, item_id: str) -> None:
        with self._lock:
            item = next((x for x in self._items if x["id"] == item_id), None)
        if not item:
            return

        out_dir = self._config.get("download_dir") or _default_download_dir()
        os.makedirs(out_dir, exist_ok=True)
        tpl = self._config.get("filename_tpl") or "%(title)s.%(ext)s"
        outtmpl = os.path.join(out_dir, tpl)

        def _wait_unpaused() -> None:
            ev = self._pause_events.get(item_id)
            while True:
                if self._cancel_flags.get(item_id):
                    raise yt_dlp.utils.DownloadCancelled("사용자 취소")
                item_running = ev.is_set() if ev is not None else True
                if self._global_pause.is_set() and item_running:
                    return
                if ev is not None:
                    ev.wait(timeout=0.25)
                else:
                    self._global_pause.wait(timeout=0.25)

        def _hook(d: Dict[str, Any]) -> None:
            _wait_unpaused()
            status = d.get("status")
            info = d.get("info_dict") or {}
            with self._lock:
                target = next((x for x in self._items if x["id"] == item_id), None)
                if not target:
                    return
                title = info.get("title")
                if title:
                    target["title"] = title
                thumb = info.get("thumbnail") or ""
                if thumb:
                    target["thumbnail"] = thumb
                if status == "downloading":
                    total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                    downloaded = d.get("downloaded_bytes") or 0
                    if total > 0:
                        target["progress"] = round(min(100.0, (downloaded / total) * 100.0), 1)
                        target["size_text"] = f"{_format_bytes(downloaded)} / {_format_bytes(total)}"
                    elif downloaded > 0:
                        target["size_text"] = _format_bytes(downloaded)
                    target["speed"] = (d.get("_speed_str") or "").strip()
                    if target["status"] not in ("paused", "cancelling"):
                        target["status"] = "downloading"
                elif status == "finished":
                    if target["progress"] < 98:
                        target["progress"] = 98.0
                    target["speed"] = ""

        extra: Dict[str, Any] = {
            "format": _build_format_selector(
                item["format"],
                item["quality"],
                bool(self._config.get("h264_prefer", True)),
            ),
            "outtmpl": outtmpl,
            "progress_hooks": [_hook],
        }
        if FFMPEG_EXE:
            extra["ffmpeg_location"] = FFMPEG_EXE
        if item["format"] in ("mp3", "m4a", "flac", "wav"):
            extra["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": item["format"],
                    "preferredquality": "0" if item["format"] in ("flac", "wav") else "192",
                }
            ]
        elif item["format"] in ("mp4", "webm", "mkv"):
            extra["merge_output_format"] = item["format"]

        ratelimit = _parse_speed_limit(str(self._config.get("speed_limit", "Unlimited")))
        if ratelimit:
            extra["ratelimit"] = ratelimit

        browser = self._config.get("cookie_browser")
        if browser and browser != "None":
            extra["cookiesfrombrowser"] = (browser.lower(),)

        try:
            embed_thumb = bool(self._config.get("embed_thumbnail", True))
            opts = make_opts(
                extra,
                embed_subtitles=bool(self._config.get("subtitles", False)),
                embed_metadata=embed_thumb,
                embed_chapters=bool(self._config.get("embed_chapters", True)),
                force_ipv4=bool(self._config.get("force_ipv4", False)),
            )
            if self._config.get("playlist_subfolder", False):
                opts["outtmpl"] = os.path.join(out_dir, "%(playlist_title,.)s", tpl)
            start_sec = _parse_timestamp(item.get("start_time", ""))
            end_sec = _parse_timestamp(item.get("end_time", ""))
            if start_sec is not None or end_sec is not None:
                s = start_sec if start_sec is not None else 0.0
                e = end_sec if end_sec is not None else float("inf")
                if e > s:
                    opts["download_ranges"] = yt_dlp.utils.download_range_func(None, [(s, e)])
                    opts["force_keyframes_at_cuts"] = True
            if embed_thumb:
                opts["writethumbnail"] = True
                pps = list(opts.get("postprocessors") or [])
                if not any(isinstance(p, dict) and p.get("key") == "EmbedThumbnail" for p in pps):
                    pps.append({"key": "EmbedThumbnail"})
                opts["postprocessors"] = pps
            info = extract_info_with_fallback(
                yt_dlp.YoutubeDL,
                item["url"],
                opts,
                download=True,
                log_fn=self._log,
            )
            title = info.get("title") or item["url"]
            filepath = ""
            downloads = info.get("requested_downloads") or []
            if downloads:
                filepath = downloads[-1].get("filepath") or downloads[-1].get("filename") or ""
            if not filepath:
                try:
                    with yt_dlp.YoutubeDL(opts) as ydl:
                        filepath = ydl.prepare_filename(info)
                except Exception:
                    filepath = ""
            thumb = info.get("thumbnail") or ""
            with self._lock:
                target = next((x for x in self._items if x["id"] == item_id), None)
                if target:
                    target["title"] = title
                    target["status"] = "completed"
                    target["progress"] = 100.0
                    target["speed"] = ""
                    target["paused"] = False
                    if filepath:
                        target["filepath"] = filepath
                        if os.path.isfile(filepath):
                            target["size_text"] = _format_bytes(os.path.getsize(filepath))
                    if thumb and not target.get("thumbnail"):
                        target["thumbnail"] = thumb
                self._refresh_status_locked()
            _save_history(self._items)
            if self._config.get("notify_popup", True):
                self._notify_toast(f"다운로드 완료: {title}")
        except Exception as exc:
            msg = str(exc)
            cancelled = (
                isinstance(exc, yt_dlp.utils.DownloadCancelled)
                or "취소" in msg
                or "cancelled" in msg.lower()
            )
            with self._lock:
                target = next((x for x in self._items if x["id"] == item_id), None)
                if target:
                    target["paused"] = False
                    target["speed"] = ""
                    if cancelled:
                        target["status"] = "cancelled"
                        target["error"] = ""
                    else:
                        target["status"] = "failed"
                        _, friendly_err = classify_download_error(exc)
                        target["error"] = friendly_err
                self._refresh_status_locked()
            _save_history(self._items)

    def _refresh_status_locked(self) -> None:
        statuses = [x.get("status") for x in self._items]
        active = any(s in ("downloading", "paused", "cancelling") for s in statuses)
        if self._global_paused and active:
            self._status_text = "일시 중지됨"
        elif any(s == "cancelling" for s in statuses):
            self._status_text = "취소 중..."
        elif active:
            self._status_text = "다운로드 중..."
        elif any(s == "failed" for s in statuses):
            self._status_text = "일부 항목 실패"
        else:
            self._status_text = "준비 완료"

    def _ensure_pause_event(self, item_id: str) -> threading.Event:
        ev = self._pause_events.get(item_id)
        if ev is None:
            ev = threading.Event()
            ev.set()
            self._pause_events[item_id] = ev
        return ev

    def toggle_pause_item(self, item_id: str) -> None:
        with self._lock:
            item = next((x for x in self._items if x["id"] == item_id), None)
            if not item or item.get("status") not in ("downloading", "paused"):
                return
            ev = self._ensure_pause_event(item_id)
            if item.get("paused"):
                ev.set()
                item["paused"] = False
                item["status"] = "downloading"
            else:
                ev.clear()
                item["paused"] = True
                item["status"] = "paused"
                item["speed"] = ""
            self._refresh_status_locked()

    def toggle_pause_all(self) -> None:
        with self._lock:
            active = any(x.get("status") in ("downloading", "paused", "cancelling") for x in self._items)
            if not active and not self._global_paused:
                return
            if self._global_paused:
                self._global_pause.set()
                self._global_paused = False
            else:
                self._global_pause.clear()
                self._global_paused = True
            self._refresh_status_locked()

    def cancel_item(self, item_id: str) -> None:
        with self._lock:
            item = next((x for x in self._items if x["id"] == item_id), None)
            if not item:
                return
            if item.get("status") in ("downloading", "paused", "cancelling"):
                self._cancel_flags[item_id] = True
                item["status"] = "cancelling"
                item["paused"] = False
                item["speed"] = ""
                self._ensure_pause_event(item_id).set()
                self._refresh_status_locked()
                return
            self._items = [x for x in self._items if x["id"] != item_id]
            self._cancel_flags.pop(item_id, None)
            self._pause_events.pop(item_id, None)
            self._refresh_status_locked()
        _save_history(self._items)

    def cancel_all(self) -> None:
        with self._lock:
            for item in self._items:
                if item.get("status") in ("downloading", "paused"):
                    self._cancel_flags[item["id"]] = True
                    item["status"] = "cancelling"
                    item["paused"] = False
                    item["speed"] = ""
                    self._ensure_pause_event(item["id"]).set()
            self._global_pause.set()
            self._global_paused = False
            self._refresh_status_locked()

    def open_item(self, item_id: str) -> None:
        with self._lock:
            item = next((x for x in self._items if x["id"] == item_id), None)
            path = (item or {}).get("filepath") or ""
        if path and os.path.exists(path):
            if sys.platform == "win32":
                os.startfile(path)
            return
        self.open_folder()

    def reveal_item(self, item_id: str) -> None:
        with self._lock:
            item = next((x for x in self._items if x["id"] == item_id), None)
            path = (item or {}).get("filepath") or ""
        if path and os.path.exists(path) and sys.platform == "win32":
            subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
            return
        self.open_folder()

    def retry_item(self, item_id: str) -> None:
        with self._lock:
            item = next((x for x in self._items if x["id"] == item_id), None)
            if not item:
                return
            item["status"] = "downloading"
            item["progress"] = 0.0
            item["error"] = ""
            item["paused"] = False
            item["speed"] = ""
            item["filepath"] = ""
            self._cancel_flags[item_id] = False
            self._ensure_pause_event(item_id).set()
            self._refresh_status_locked()
        threading.Thread(target=self._run_download, args=(item_id,), daemon=True).start()

    def retry_failed(self) -> None:
        with self._lock:
            failed_ids = [x["id"] for x in self._items if x["status"] == "failed"]
        for iid in failed_ids:
            self.retry_item(iid)

    def clear_completed(self) -> None:
        with self._lock:
            kept = []
            for x in self._items:
                if x["status"] == "completed":
                    self._cancel_flags.pop(x["id"], None)
                    self._pause_events.pop(x["id"], None)
                else:
                    kept.append(x)
            self._items = kept
            self._refresh_status_locked()
        _save_history(self._items)

    def clear_all(self, delete_files: bool = False) -> None:
        filepaths: List[str] = []
        with self._lock:
            for x in self._items:
                self._cancel_flags[x["id"]] = True
                ev = self._pause_events.get(x["id"])
                if ev:
                    ev.set()
                fp = x.get("filepath") or ""
                if delete_files and fp:
                    filepaths.append(fp)
            self._global_pause.set()
            self._global_paused = False
            self._items.clear()
            self._status_text = "준비 완료"
        _save_history(self._items)
        if delete_files:
            for fp in filepaths:
                try:
                    if os.path.isfile(fp):
                        os.remove(fp)
                except OSError:
                    pass

    def upgrade_ytdlp(self) -> None:
        self._status_text = "yt-dlp 업그레이드 중..."
        def _run():
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "-U", "yt-dlp", "--quiet"], check=True)
                self._status_text = "준비 완료"
                self._notify_toast("yt-dlp가 최신 버전으로 업그레이드되었습니다.")
            except Exception:
                self._status_text = "업그레이드 실패"
        threading.Thread(target=_run, daemon=True).start()

    def minimize_window(self) -> None:
        if self._window:
            self._window.minimize()

    def toggle_maximize(self) -> None:
        if not self._window:
            return
        if self._maximized:
            self._window.restore()
            self._maximized = False
        else:
            self._window.maximize()
            self._maximized = True
        self._minimized = False

    def close_window(self) -> None:
        if self._window:
            self._window.destroy()


def _register_focus_protocol() -> None:
    """Register clipdock://focus URL protocol in HKCU so Windows toast clicks focus the app."""
    if sys.platform != "win32":
        return
    try:
        import winreg
        if getattr(sys, "frozen", False):
            cmd = f'"{sys.executable}" "%1"'
        else:
            main_py = str(Path(__file__).resolve().parents[3] / "main.py")
            cmd = f'"{sys.executable}" "{main_py}" "%1"'
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\clipdock") as key:
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, "URL:ClipDock Protocol")
            winreg.SetValueEx(key, "URL Protocol", 0, winreg.REG_SZ, "")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\clipdock\shell\open\command") as key:
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, cmd)
    except Exception:
        pass


def run_webview_app() -> None:
    _register_focus_protocol()
    html_path = Path(__file__).resolve().parent / "web" / "index.html"
    api = ClipDockApi()
    win = webview.create_window(
        "ClipDock",
        url=html_path.as_uri(),
        js_api=api,
        width=1060,
        height=680,
        min_size=(860, 560),
        frameless=True,
        easy_drag=False,
        background_color="#0d0e11",
    )
    api.attach_window(win)
    webview.start(debug=False)

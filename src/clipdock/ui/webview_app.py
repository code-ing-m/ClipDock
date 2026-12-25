import json
import os
import re
import shutil
import subprocess
import sys
import threading
import unicodedata
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

import webview

from clipdock import CURRENT_VERSION
from clipdock.core.config import atomic_write_json, export_config, import_config
from clipdock.core.downloader import (
    FFMPEG_EXE,
    classify_download_error,
    cleanup_temp_files,
    extract_info_with_fallback,
    kill_child_ffmpeg_processes,
    make_opts,
)
from clipdock.core.security import validate_url

yt_dlp: Any = None


def _ensure_yt_dlp() -> Any:
    global yt_dlp
    if yt_dlp is None:
        import yt_dlp as _yt_dlp
        yt_dlp = _yt_dlp
    return yt_dlp


def _is_channel_url(url: str) -> bool:
    u = url.lower()
    if "youtube.com/" in u or "youtu.be/" in u:
        if any(p in u for p in ("/@", "/channel/", "/c/", "/user/")):
            return True
    return False


def _is_playlist_url(url: str) -> bool:
    u = url.lower()
    if "/playlist?" in u or ("list=" in u and "v=" not in u and "/watch" not in u):
        return True
    return False


def _sanitize_folder_name(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]+', "_", (name or "").strip())
    return cleaned.strip(". ") or "ClipDock"


def _categorize_channel_tab(title: str, url: str) -> str:
    t = (title or "").lower()
    u = (url or "").lower()
    if "short" in t or "/shorts" in u:
        return "shorts"
    if "live" in t or "stream" in t or "/streams" in u or "/live" in u:
        return "live"
    if "video" in t or "/videos" in u:
        return "videos"
    return "other"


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
        "confirm_before_download": False,
        "show_search_sidebar": False,
        "search_sidebar_collapsed": False,
        "hide_top_controls": False,
        "audio_quality": "192",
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


def _groups_history_path() -> Path:
    return _history_path().parent / "groups_history.json"


def _load_groups() -> List[Dict[str, Any]]:
    p = _groups_history_path()
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, list):
                for g in data:
                    if g.get("status") == "downloading":
                        g["status"] = "cancelled"
                return data
        except Exception:
            pass
    return []


def _save_groups(groups: List[Dict[str, Any]]) -> None:
    try:
        atomic_write_json(str(_groups_history_path()), groups[-50:])
    except Exception:
        pass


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
        self._groups: List[Dict[str, Any]] = _load_groups()
        self._groups: List[Dict[str, Any]] = []
        self._logs: List[str] = ["[ClipDock] 앱이 시작되었습니다."]
        self._cancel_flags: Dict[str, bool] = {}
        self._pause_events: Dict[str, threading.Event] = {}
        self._global_pause = threading.Event()
        self._dl_cond = threading.Condition()
        self._active_dl_count = 0
        self._global_pause.set()
        self._global_paused = False
        self._lock = threading.Lock()
        self._maximized = False
        self._minimized = False
        self._status_text = self._t().get("status_ready", "준비 완료")
        self._toast_seq = 0
        self._toast_msg = ""
        self._toast_actions: List[str] = []
        self._toast_kind: str = ""
        self._pending_update_info: Optional[Dict[str, Any]] = None
        self._update_status: Dict[str, Any] = {"active": False, "progress": 0, "message": ""}
        self._icon_uri = self._resolve_icon_uri()

    def _resolve_icon_uri(self) -> str:
        candidates = []
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.append(Path(meipass) / "assets" / "icon.png")
        if getattr(sys, "frozen", False):
            candidates.append(Path(sys.executable).parent / "assets" / "icon.png")
        candidates.append(Path(__file__).resolve().parents[3] / "assets" / "icon.png")
        for png in candidates:
            if png.exists():
                try:
                    import base64
                    b64 = base64.b64encode(png.read_bytes()).decode("ascii")
                    return f"data:image/png;base64,{b64}"
                except Exception:
                    return png.as_uri()
        return ""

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

    def _show_windows_toast(self, title: str, msg: str, actions: Optional[List[str]] = None, kind: str = "") -> None:
        if sys.platform != "win32":
            return
        try:
            from winotify import Notification
            base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[3]
            png_path = base / "assets" / "icon.png"
            icon_path = str(png_path if png_path.exists() else base / "assets" / "icon.ico")
            toast = Notification(
                app_id="ClipDock",
                title=title,
                msg=msg,
                icon=icon_path if os.path.exists(icon_path) else "",
                launch="clipdock://focus",
            )
            if actions and (kind == "update" or "업데이트" in msg or "update" in msg.lower()):
                lang = self._config.get("language", "ko")
                label = I18N.get(lang, I18N.get("ko", {})).get("update_open_page", "업데이트 페이지 열기")
                toast.add_actions(label=label, launch="https://github.com/code-ing-m/ClipDock/releases/latest")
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
        if self._config.get("auto_check_update", True):
            t = threading.Timer(2.0, lambda: self.check_update(silent=True))
            t.daemon = True
            t.start()

    def _t(self) -> Dict[str, str]:
        lang = str(self._config.get("language", "ko") or "ko")
        return I18N.get(lang, I18N.get("ko", {}))

    def _notify_toast(self, msg: str, actions: Optional[List[str]] = None, kind: str = "") -> None:
        if self._config.get("notify_sound", True) and sys.platform == "win32":
            try:
                import winsound
                winsound.MessageBeep(winsound.MB_OK)
            except Exception:
                pass
        if self._config.get("notify_popup", True):
            self._show_windows_toast("ClipDock", msg, actions=actions, kind=kind)
        self._toast_seq += 1
        self._toast_msg = msg
        self._toast_actions = actions or []
        self._toast_kind = kind

    def respond_toast(self, answer: str) -> None:
        kind = self._toast_kind
        self._toast_actions = []
        self._toast_kind = ""
        if answer in ("yes", "예"):
            if kind == "update" or "업데이트" in self._toast_msg or "update" in self._toast_msg.lower():
                self.start_self_update()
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
                "groups": self._compute_groups_snapshot(),
                "logs": list(self._logs[-200:]),
                "status_text": self._status_text,
                "global_paused": self._global_paused,
                "toast_seq": self._toast_seq,
                "toast_msg": self._toast_msg,
                "toast_actions": list(self._toast_actions),
                "update_status": dict(self._update_status),
            }

    def _log(self, msg: str) -> None:
        ts = time.strftime("%H:%M:%S")
        with self._lock:
            self._logs.append(f"[{ts}] {msg}")
            if len(self._logs) > 300:
                self._logs = self._logs[-200:]

    def _cleanup_item_temp_files(self, item_snapshot: Dict[str, Any], delete_final_file: bool = False) -> None:
        """Remove partial/temp/thumbnail files left behind by a cancelled or removed download."""
        filepath = item_snapshot.get("filepath") or ""
        out_dir = item_snapshot.get("out_dir") or (os.path.dirname(filepath) if filepath else "") or self._config.get("download_dir") or ""
        title = (item_snapshot.get("title") or "").strip()
        tracked = list(item_snapshot.get("_temp_files") or [])

        candidates: set[str] = set()
        stems: set[str] = set()

        for p in tracked:
            if not p:
                continue
            candidates.add(p)
            candidates.add(p + ".part")
            candidates.add(p + ".ytdl")
            candidates.add(p + ".temp")
            base = os.path.splitext(os.path.basename(p))[0]
            if base:
                # Strip format id suffix like ".f137" or ".f251"
                stems.add(re.sub(r"\.f\d+$", "", base).lower())

        if title:
            sanitized = yt_dlp.utils.sanitize_filename(title)
            if sanitized:
                stems.add(sanitized.lower())

        if delete_final_file and filepath:
            candidates.add(filepath)

        if out_dir and os.path.isdir(out_dir) and stems:
            temp_exts = (".part", ".ytdl", ".temp", ".webp", ".jpg", ".jpeg", ".png")
            try:
                for fn in os.listdir(out_dir):
                    low = fn.lower()
                    if low.endswith(temp_exts) and any(s in low for s in stems):
                        candidates.add(os.path.join(out_dir, fn))
            except OSError:
                pass

        for p in candidates:
            if not p or (not delete_final_file and filepath and os.path.normcase(p) == os.path.normcase(filepath)):
                continue
            for attempt in range(3):
                if not os.path.isfile(p):
                    break
                try:
                    os.remove(p)
                    break
                except OSError:
                    if attempt < 2:
                        time.sleep(0.15)

    def remove_item(self, item_id: str, delete_file: bool = False) -> None:
        item_snapshot: Optional[Dict[str, Any]] = None
        with self._lock:
            for x in self._items:
                if x["id"] == item_id:
                    item_snapshot = dict(x)
                    if "_temp_files" in x:
                        item_snapshot["_temp_files"] = list(x["_temp_files"])
                    break
            self._items = [x for x in self._items if x["id"] != item_id]
        _save_history(self._items)
        if item_snapshot:
            self._cleanup_item_temp_files(item_snapshot, delete_final_file=delete_file)

    def update_setting(self, key: str, value: Any) -> Dict[str, Any]:
        self._config[key] = value
        if key == "language":
            with self._lock:
                self._refresh_status_locked()
        self._log(f"설정 변경: {key} = {value}")
        atomic_write_json(str(_config_path()), self._config)
        return dict(self._config)

    def reset_accent(self) -> Dict[str, Any]:
        return self.update_setting("accent", "#6d5dfc")

    def check_update(self, silent: bool = False) -> None:
        def _worker():
            lang = self._config.get("language", "ko")
            s = I18N.get(lang, I18N.get("ko", {}))
            try:
                import requests
                r = requests.get(
                    "https://api.github.com/repos/code-ing-m/ClipDock/releases/latest",
                    headers={"User-Agent": "ClipDock"},
                    timeout=8,
                )
                if r.status_code == 200:
                    data = r.json()
                    tag = (data.get("tag_name") or "").strip().lstrip("vV")
                    cur_ver = str(CURRENT_VERSION).strip().lstrip("vV")

                    def _parse_ver(v: str) -> tuple[int, ...]:
                        return tuple(int(p) for p in re.findall(r"\d+", v))

                    if tag and _parse_ver(tag) > _parse_ver(cur_ver):
                        self._pending_update_info = {
                            "version": tag,
                            "assets": data.get("assets", []),
                            "html_url": data.get("html_url", "https://github.com/code-ing-m/ClipDock/releases/latest"),
                        }
                        msg = s.get("update_available", "새 버전 v{ver} 이(가) 있습니다! 업데이트하시겠습니까?").format(ver=tag.lstrip("vV"))
                        self._notify_toast(msg, actions=["yes", "no"], kind="update")
                    elif not silent:
                        msg = s.get("update_latest", "현재 최신 버전(v{ver})입니다.").format(ver=CURRENT_VERSION.lstrip("vV"))
                        self._notify_toast(msg)
                elif not silent:
                    self._notify_toast(s.get("update_check_failed", "업데이트 확인에 실패했습니다."))
            except Exception as exc:
                if not silent:
                    self._notify_toast(f"{s.get('update_check_failed', '업데이트 확인에 실패했습니다.')} ({exc})")

        threading.Thread(target=_worker, daemon=True).start()

    def start_self_update(self) -> None:
        if self._update_status.get("active"):
            return
        info = self._pending_update_info or {}
        assets = info.get("assets") or []
        html_url = info.get("html_url") or "https://github.com/code-ing-m/ClipDock/releases/latest"

        def _worker():
            lang = self._config.get("language", "ko")
            s = I18N.get(lang, I18N.get("ko", {}))
            try:
                is_onedir = getattr(sys, "frozen", False) and os.path.isdir(
                    os.path.join(os.path.dirname(sys.executable), "_internal")
                )
                setup_asset = None
                zip_asset = None
                for a in assets:
                    name = (a.get("name") or "").lower()
                    if name.endswith(".exe") and "setup" in name and setup_asset is None:
                        setup_asset = a
                    elif name.endswith(".zip") and zip_asset is None:
                        zip_asset = a

                target_asset = setup_asset if (is_onedir and setup_asset) else zip_asset
                if not target_asset:
                    import webbrowser
                    webbrowser.open(html_url)
                    return

                self._update_status = {
                    "active": True,
                    "progress": 5,
                    "message": s.get("updating_downloading", "새 버전 다운로드 중..."),
                }
                import requests
                import tempfile
                import zipfile

                url = target_asset.get("browser_download_url")
                if not isinstance(url, str) or not url.lower().startswith("https://"):
                    raise ValueError("Insecure or invalid update URL: HTTPS is required.")

                r = requests.get(url, stream=True, timeout=30, headers={"User-Agent": "ClipDock"})
                r.raise_for_status()
                total = int(r.headers.get("content-length") or 0)
                downloaded = 0
                temp_dir = tempfile.mkdtemp(prefix="clipdock_upd_")
                is_setup_exe = target_asset is setup_asset
                dl_path = os.path.join(
                    temp_dir,
                    "ClipDock_Setup.exe" if is_setup_exe else "ClipDock_update.zip",
                )
                with open(dl_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=65536):
                        if not chunk:
                            continue
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            pct = min(85, int(5 + (downloaded / total) * 80))
                            self._update_status["progress"] = pct

                self._update_status["progress"] = 90
                self._update_status["message"] = s.get("updating_applying", "업데이트 적용 중...")

                if is_setup_exe:
                    subprocess.Popen(
                        [dl_path, "/SILENT", "/CLOSEAPPLICATIONS", "/RESTARTAPPLICATIONS"],
                        creationflags=0x08000000 if sys.platform == "win32" else 0,
                    )
                    os._exit(0)

                extract_dir = os.path.join(temp_dir, "extracted")
                with zipfile.ZipFile(dl_path, "r") as zf:
                    zf.extractall(extract_dir)

                if getattr(sys, "frozen", False):
                    cur_exe = sys.executable
                    app_dir = os.path.dirname(cur_exe)
                    exe_name = os.path.basename(cur_exe)
                    src_dir = extract_dir
                    if not os.path.exists(os.path.join(src_dir, exe_name)):
                        subdirs = [d for d in os.listdir(extract_dir) if os.path.isdir(os.path.join(extract_dir, d))]
                        if len(subdirs) == 1 and os.path.exists(os.path.join(extract_dir, subdirs[0], exe_name)):
                            src_dir = os.path.join(extract_dir, subdirs[0])
                    pid = os.getpid()
                    bat_path = os.path.join(temp_dir, "update.bat")
                    bat_content = (
                        "@echo off\r\n"
                        ":wait_loop\r\n"
                        f'tasklist /FI "PID eq {pid}" 2>nul | find "{pid}" >nul\r\n'
                        "if not errorlevel 1 (\r\n"
                        "    timeout /t 1 /nobreak > nul\r\n"
                        "    goto wait_loop\r\n"
                        ")\r\n"
                        "timeout /t 1 /nobreak > nul\r\n"
                        "set RETRY=0\r\n"
                        ":copy_loop\r\n"
                        f'xcopy /s /y /i "{src_dir}\\*" "{app_dir}\\" > nul\r\n'
                        "if errorlevel 1 (\r\n"
                        "    set /a RETRY+=1\r\n"
                        "    if %RETRY% LSS 5 (\r\n"
                        "        timeout /t 1 /nobreak > nul\r\n"
                        "        goto copy_loop\r\n"
                        "    )\r\n"
                        ")\r\n"
                        f'start "" "{cur_exe}"\r\n'
                        f'rmdir /s /q "{temp_dir}"\r\n'
                    )
                    with open(bat_path, "w", encoding="utf-8") as bf:
                        bf.write(bat_content)

                    clean_env = {
                        k: v for k, v in os.environ.items()
                        if not k.startswith(("_PYI_", "_MEI")) and k not in ("TCL_LIBRARY", "TK_LIBRARY")
                    }
                    flags = (subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP) if os.name == "nt" else 0
                    self._update_status["progress"] = 100
                    self._update_status["message"] = s.get("updating_restarting", "앱을 다시 시작하는 중...")
                    time.sleep(0.4)
                    needs_admin = False
                    try:
                        probe = os.path.join(app_dir, ".clipdock_write_test")
                        with open(probe, "w", encoding="utf-8") as pf:
                            pf.write("ok")
                        os.remove(probe)
                    except OSError:
                        needs_admin = True
                    if needs_admin and os.name == "nt":
                        import ctypes
                        ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f'/c "{bat_path}"', None, 0)
                    else:
                        subprocess.Popen(["cmd", "/c", bat_path], env=clean_env, creationflags=flags)
                    os._exit(0)
                else:
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    self._update_status["progress"] = 100
                    self._update_status["message"] = s.get("updating_restarting", "앱을 다시 시작하는 중...")
                    time.sleep(0.6)
                    subprocess.Popen([sys.executable] + sys.argv)
                    os._exit(0)
            except Exception as exc:
                self._update_status = {"active": False, "progress": 0, "message": ""}
                self._notify_toast(f"{s.get('update_check_failed', '업데이트 실패')}: {exc}")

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
            self._notify_toast(self._t().get("toast_config_backed_up", "설정이 백업되었습니다."))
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
            self._notify_toast(self._t().get("toast_config_restored", "설정이 복원되었습니다."))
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
            self._status_text = self._t().get("status_clipboard_empty", "클립보드가 비어 있습니다")
            return []
        return self.add_download(text, fmt, quality)

    def preview_url(self, raw_url: str) -> Dict[str, Any]:
        """Fetch lightweight metadata for a URL (video or playlist) without downloading."""
        try:
            url = validate_url(raw_url.strip())
        except ValueError as exc:
            return {"ok": False, "error": str(exc)}
        is_pl_or_ch = _is_playlist_url(url) or _is_channel_url(url)
        opts = make_opts(
            {"extract_flat": "in_playlist", "noplaylist": not is_pl_or_ch},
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
        is_channel = _is_channel_url(url) or info.get("extractor_key", "").lower().startswith("youtube:tab")
        entries = []
        if is_playlist:
            for e in (info.get("entries") or [])[:50]:
                if not e:
                    continue
                e_url = e.get("webpage_url") or e.get("url") or ""
                e_id = e.get("id") or ""
                if not e_url and e_id:
                    e_url = f"https://www.youtube.com/watch?v={e_id}"
                entries.append({
                    "id": e_id,
                    "title": e.get("title") or e_url or "제목 없음",
                    "url": e_url,
                    "duration": e.get("duration") or 0,
                    "thumbnail": e.get("thumbnail") or (_guess_thumbnail(e_url) if e_url else ""),
                    "uploader": e.get("uploader") or e.get("channel") or info.get("uploader") or info.get("channel") or "",
                })
        filesize = info.get("filesize") or info.get("filesize_approx") or 0
        stream_url = ""
        audio_url = ""
        if info.get("formats"):
            best_v = max((f.get("filesize") or f.get("filesize_approx") or 0 for f in info["formats"] if f.get("vcodec") != "none"), default=0)
            best_a = max((f.get("filesize") or f.get("filesize_approx") or 0 for f in info["formats"] if f.get("acodec") != "none" and f.get("vcodec") == "none"), default=0)
            if not filesize:
                filesize = best_v + best_a
            prog = [
                f for f in info["formats"]
                if f.get("url")
                and f.get("vcodec") not in (None, "none")
                and f.get("acodec") not in (None, "none")
                and f.get("protocol") in ("https", "http", None)
            ]
            if prog:
                prog.sort(key=lambda f: (1 if f.get("ext") == "mp4" else 0, f.get("height") or 0), reverse=True)
                stream_url = prog[0]["url"]
            else:
                v_only = [
                    f for f in info["formats"]
                    if f.get("url")
                    and f.get("vcodec") not in (None, "none")
                    and f.get("protocol") in ("https", "http", None)
                    and f.get("ext") == "mp4"
                ]
                if v_only:
                    v_only.sort(key=lambda f: (1 if str(f.get("vcodec", "")).startswith("avc1") else 0, 1 if (f.get("height") or 0) <= 720 else 0, f.get("height") or 0), reverse=True)
                    stream_url = v_only[0]["url"]
                    a_only = [
                        f for f in info["formats"]
                        if f.get("url")
                        and f.get("acodec") not in (None, "none")
                        and f.get("vcodec") in (None, "none")
                        and f.get("protocol") in ("https", "http", None)
                    ]
                    if a_only:
                        a_only.sort(key=lambda f: (1 if f.get("ext") in ("m4a", "mp4") else 0, f.get("abr") or 0), reverse=True)
                        audio_url = a_only[0]["url"]
        width = info.get("width") or 0
        height = info.get("height") or 0
        resolution = f"{width}x{height}" if width and height else (info.get("resolution") or "")
        return {
            "ok": True,
            "url": url,
            "video_id": info.get("id") or "",
            "title": info.get("title") or url,
            "uploader": info.get("uploader") or info.get("channel") or "",
            "duration": info.get("duration") or 0,
            "thumbnail": info.get("thumbnail") or _guess_thumbnail(url),
            "stream_url": stream_url,
            "audio_url": audio_url,
            "filesize_approx": filesize,
            "view_count": info.get("view_count") or 0,
            "upload_date": info.get("upload_date") or "",
            "resolution": resolution,
            "fps": info.get("fps") or 0,
            "is_playlist": is_playlist,
            "kind": "channel" if is_channel else ("playlist" if is_playlist else "video"),
            "entries": entries,
        }

    def _compute_groups_snapshot(self) -> List[Dict[str, Any]]:
        item_map = {it["id"]: it for it in self._items}
        out: List[Dict[str, Any]] = []
        for g in self._groups:
            g_copy = dict(g)
            cats_out = []
            total_checked = 0
            total_progress = 0.0
            active_count = 0
            for cat in g.get("categories", []):
                c_copy = dict(cat)
                entries_out = []
                c_checked = 0
                c_prog = 0.0
                for e in cat.get("entries", []):
                    e_copy = dict(e)
                    linked = item_map.get(e_copy.get("item_id") or "")
                    if linked:
                        e_copy["status"] = linked.get("status", "pending")
                        e_copy["progress"] = float(linked.get("progress", 0.0))
                        e_copy["error"] = linked.get("error", "")
                    if e_copy.get("checked"):
                        c_checked += 1
                        c_prog += float(e_copy.get("progress", 0.0))
                        if e_copy.get("status") in ("downloading", "paused", "cancelling"):
                            active_count += 1
                    entries_out.append(e_copy)
                c_copy["entries"] = entries_out
                c_copy["checked_count"] = c_checked
                c_copy["total_count"] = len(entries_out)
                c_copy["progress"] = round(c_prog / c_checked, 1) if c_checked > 0 else 0.0
                total_checked += c_checked
                total_progress += c_prog
                cats_out.append(c_copy)
            g_copy["categories"] = cats_out
            g_copy["checked_count"] = total_checked
            g_copy["progress"] = round(total_progress / total_checked, 1) if total_checked > 0 else 0.0
            group_items = [it for it in self._items if it.get("group_id") == g.get("id")]
            g_copy["done_count"] = sum(1 for it in group_items if it.get("status") == "completed")
            active_items = [it for it in group_items if it.get("status") in ("downloading", "paused", "cancelling")]
            g_copy["paused"] = bool(active_items) and all(it.get("status") == "paused" or it.get("paused") for it in active_items)
            if g_copy.get("status") == "downloading" and active_count == 0 and total_checked > 0:
                if all(
                    e.get("status") in ("completed", "failed", "cancelled")
                    for c in cats_out
                    for e in c.get("entries", [])
                    if e.get("checked")
                ):
                    g_copy["status"] = "completed"
            out.append(g_copy)
        return out

    def _fetch_group_metadata(self, group_id: str) -> None:
        with self._lock:
            grp = next((g for g in self._groups if g["id"] == group_id), None)
            if not grp:
                return
            url = grp["url"]
        opts = make_opts(
            {"extract_flat": "in_playlist", "noplaylist": False, "playlistend": 100},
            force_ipv4=bool(self._config.get("force_ipv4", False)),
        )
        lang = self._config.get("language", "ko")
        if lang == "ko":
            opts.setdefault("extractor_args", {}).setdefault("youtube", {})["lang"] = ["ko"]
            opts.setdefault("http_headers", {})["Accept-Language"] = "ko-KR,ko;q=0.9"
        browser = self._config.get("cookie_browser")
        if browser and browser != "None":
            opts["cookiesfrombrowser"] = (browser.lower(),)
        try:
            info = extract_info_with_fallback(yt_dlp.YoutubeDL, url, opts, download=False, log_fn=self._log)
        except Exception as exc:
            _, friendly = classify_download_error(exc)
            with self._lock:
                target = next((g for g in self._groups if g["id"] == group_id), None)
                if target:
                    target["status"] = "failed"
                    target["error"] = friendly
            return

        if not info:
            with self._lock:
                target = next((g for g in self._groups if g["id"] == group_id), None)
                if target:
                    target["status"] = "failed"
                    target["error"] = "정보를 가져올 수 없습니다."
            return

        with self._lock:
            target = next((g for g in self._groups if g["id"] == group_id), None)
            if not target:
                return
            kind = target["kind"]
            raw_entries = [e for e in (info.get("entries") or []) if e]
            thumb = info.get("thumbnail") or ""
            if not thumb and info.get("thumbnails"):
                thumb = info["thumbnails"][-1].get("url") or ""

            if kind == "channel":
                target["title"] = info.get("channel") or info.get("uploader") or info.get("title") or url
                categories: List[Dict[str, Any]] = []
                # Check if yt-dlp returned channel tabs (nested playlists)
                if raw_entries and any(e.get("_type") == "playlist" or e.get("ie_key") == "YoutubeTab" for e in raw_entries):
                    for tab in raw_entries:
                        tab_url = tab.get("webpage_url") or tab.get("url") or ""
                        tab_title = tab.get("title") or ""
                        cat_key = _categorize_channel_tab(tab_title, tab_url)
                        tab_entries = [te for te in (tab.get("entries") or []) if te]
                        if not tab_entries and tab_url:
                            # Fetch flat entries for this tab
                            try:
                                tab_info = extract_info_with_fallback(yt_dlp.YoutubeDL, tab_url, opts, download=False, log_fn=self._log)
                                tab_entries = [te for te in ((tab_info or {}).get("entries") or []) if te]
                            except Exception:
                                tab_entries = []
                        if not tab_entries:
                            continue
                        formatted = []
                        for idx, te in enumerate(tab_entries, 1):
                            e_url = te.get("webpage_url") or te.get("url") or ""
                            if not e_url:
                                continue
                            e_thumb = te.get("thumbnail") or (te.get("thumbnails")[-1].get("url") if te.get("thumbnails") else "") or _guess_thumbnail(e_url)
                            formatted.append({
                                "id": f"{group_id}_{cat_key}_{idx}",
                                "index": idx,
                                "title": te.get("title") or e_url,
                                "url": e_url,
                                "duration": te.get("duration") or 0,
                                "thumbnail": e_thumb,
                                "checked": True,
                                "status": "pending",
                                "progress": 0.0,
                                "item_id": None,
                            })
                        if formatted:
                            existing = next((c for c in categories if c["key"] == cat_key), None)
                            if existing:
                                existing["entries"].extend(formatted)
                            else:
                                categories.append({"key": cat_key, "title": tab_title, "entries": formatted})
                else:
                    buckets: Dict[str, List[Dict[str, Any]]] = {"videos": [], "shorts": [], "live": []}
                    for idx, e in enumerate(raw_entries, 1):
                        e_url = e.get("webpage_url") or e.get("url") or ""
                        if not e_url:
                            continue
                        cat_key = "shorts" if "/shorts/" in e_url.lower() else "videos"
                        e_thumb = e.get("thumbnail") or (e.get("thumbnails")[-1].get("url") if e.get("thumbnails") else "") or _guess_thumbnail(e_url)
                        buckets[cat_key].append({
                            "id": f"{group_id}_{cat_key}_{idx}",
                            "index": idx,
                            "title": e.get("title") or e_url,
                            "url": e_url,
                            "duration": e.get("duration") or 0,
                            "thumbnail": e_thumb,
                            "checked": True,
                            "status": "pending",
                            "progress": 0.0,
                            "item_id": None,
                        })
                    for k in ("videos", "shorts", "live"):
                        if buckets[k]:
                            categories.append({"key": k, "title": k, "entries": buckets[k]})
                if not thumb and categories and categories[0]["entries"]:
                    thumb = categories[0]["entries"][0]["thumbnail"]
                target["thumbnail"] = thumb
                target["categories"] = categories
                target["total_count"] = sum(len(c["entries"]) for c in categories)
                target["status"] = "ready"
            else:
                target["title"] = info.get("title") or url
                formatted = []
                for idx, e in enumerate(raw_entries, 1):
                    e_url = e.get("webpage_url") or e.get("url") or ""
                    if not e_url:
                        continue
                    e_thumb = e.get("thumbnail") or (e.get("thumbnails")[-1].get("url") if e.get("thumbnails") else "") or _guess_thumbnail(e_url)
                    formatted.append({
                        "id": f"{group_id}_pl_{idx}",
                        "index": idx,
                        "title": e.get("title") or e_url,
                        "url": e_url,
                        "duration": e.get("duration") or 0,
                        "thumbnail": e_thumb,
                        "checked": True,
                        "status": "pending",
                        "progress": 0.0,
                        "item_id": None,
                    })
                if not thumb and formatted:
                    thumb = formatted[0]["thumbnail"]
                target["thumbnail"] = thumb
                target["categories"] = [{"key": "playlist", "title": target["title"], "entries": formatted}]
                target["total_count"] = len(formatted)
                target["status"] = "ready"

    def toggle_group_item(self, group_id: str, category_key: str, entry_id: str, checked: bool) -> None:
        with self._lock:
            grp = next((g for g in self._groups if g["id"] == group_id), None)
            if not grp:
                return
            for cat in grp.get("categories", []):
                if cat["key"] == category_key:
                    for e in cat.get("entries", []):
                        if e["id"] == entry_id:
                            e["checked"] = bool(checked)
                            return

    def set_group_checks(self, group_id: str, category_key: Optional[str], checked: bool) -> None:
        with self._lock:
            grp = next((g for g in self._groups if g["id"] == group_id), None)
            if not grp:
                return
            for cat in grp.get("categories", []):
                if category_key is None or cat["key"] == category_key:
                    for e in cat.get("entries", []):
                        e["checked"] = bool(checked)

    def toggle_group_numbering(self, group_id: str, enabled: bool) -> None:
        with self._lock:
            grp = next((g for g in self._groups if g["id"] == group_id), None)
            if grp:
                grp["numbering"] = bool(enabled)

    def remove_group(self, group_id: str, delete_files: bool = False) -> None:
        grp_title = ""
        snapshots: List[Dict[str, Any]] = []
        with self._lock:
            for g in self._groups:
                if g["id"] == group_id:
                    grp_title = g.get("title") or ""
                    break
            self._groups = [g for g in self._groups if g["id"] != group_id]
            kept: List[Dict[str, Any]] = []
            for x in self._items:
                if x.get("group_id") == group_id:
                    self._cancel_flags[x["id"]] = True
                    ev = self._pause_events.get(x["id"])
                    if ev:
                        ev.set()
                    snap = dict(x)
                    if "_temp_files" in x:
                        snap["_temp_files"] = list(x["_temp_files"])
                    snapshots.append(snap)
                else:
                    kept.append(x)
            self._items = kept
            self._refresh_status_locked()
        _save_history(self._items)
        for snap in snapshots:
            self._cleanup_item_temp_files(snap, delete_final_file=delete_files)
        if delete_files and grp_title:
            base_dir = self._config.get("output_dir") or ""
            subfolder = _sanitize_folder_name(grp_title)
            if base_dir and subfolder:
                grp_dir = os.path.join(base_dir, subfolder)
                if os.path.isdir(grp_dir):
                    try:
                        os.rmdir(grp_dir)
                    except OSError:
                        pass

    def start_group_download(self, group_id: str) -> List[Dict[str, Any]]:
        created: List[Dict[str, Any]] = []
        with self._lock:
            grp = next((g for g in self._groups if g["id"] == group_id), None)
            if not grp or grp.get("status") not in ("ready", "completed", "failed"):
                return []
            grp["status"] = "downloading"
            fmt = grp.get("format") or self._config.get("format", "mp4")
            quality = grp.get("quality") or self._config.get("quality", "최고 화질")
            subfolder = _sanitize_folder_name(grp.get("title") or "")
            use_numbering = grp.get("kind") == "playlist" and bool(grp.get("numbering", False))
            for cat in grp.get("categories", []):
                for e in cat.get("entries", []):
                    if not e.get("checked") or e.get("status") == "completed":
                        continue
                    item_id = str(uuid.uuid4())[:8]
                    prefix = f"{e['index']}. " if use_numbering else ""
                    item = {
                        "id": item_id,
                        "url": e["url"],
                        "title": e["title"],
                        "format": fmt,
                        "quality": quality,
                        "kind": "audio" if fmt in ("mp3", "m4a", "flac", "wav") else "video",
                        "status": "downloading",
                        "progress": 0.0,
                        "speed": "",
                        "size_text": "",
                        "error": "",
                        "thumbnail": e.get("thumbnail") or _guess_thumbnail(e["url"]),
                        "filepath": "",
                        "paused": False,
                        "start_time": "",
                        "end_time": "",
                        "subfolder": subfolder,
                        "prefix": prefix,
                        "group_id": group_id,
                    }
                    e["item_id"] = item_id
                    e["status"] = "downloading"
                    e["progress"] = 0.0
                    pause_ev = threading.Event()
                    pause_ev.set()
                    self._items.insert(0, item)
                    self._cancel_flags[item_id] = False
                    self._pause_events[item_id] = pause_ev
                    created.append(item)
            self._refresh_status_locked()
        for it in created:
            threading.Thread(target=self._run_download, args=(it["id"],), daemon=True).start()
        return created

    def inspect_url(self, raw_url: str) -> Dict[str, Any]:
        url = (raw_url or "").strip()
        if not url:
            return {"ok": False, "error": "URL이 비어 있습니다."}
        try:
            url = validate_url(url)
        except ValueError as exc:
            return {"ok": False, "error": str(exc)}
        try:
            _ensure_yt_dlp()
            opts = make_opts(
                {"quiet": True, "no_warnings": True, "noplaylist": True},
                force_ipv4=bool(self._config.get("force_ipv4", False)),
            )
            browser = self._config.get("cookie_browser")
            if browser and browser != "None":
                opts["cookiesfrombrowser"] = (browser.lower(),)
            info = extract_info_with_fallback(yt_dlp.YoutubeDL, url, opts, download=False, log_fn=self._log)
            if not info:
                return {"ok": False, "error": "영상 정보를 가져올 수 없습니다."}
            size = info.get("filesize") or info.get("filesize_approx") or 0
            if not size and isinstance(info.get("formats"), list):
                best = max((f.get("filesize") or f.get("filesize_approx") or 0 for f in info["formats"]), default=0)
                size = best
            return {
                "ok": True,
                "url": url,
                "title": info.get("title") or url,
                "thumbnail": info.get("thumbnail") or _guess_thumbnail(url),
                "duration": info.get("duration") or 0,
                "uploader": info.get("uploader") or info.get("channel") or "",
                "size_text": _format_bytes(size) if size else "",
                "is_playlist": bool(_is_playlist_url(url) or _is_channel_url(url)),
            }
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def search_youtube(self, query: str, limit: int = 10) -> Dict[str, Any]:
        q = (query or "").strip()
        if not q:
            return {"ok": False, "items": [], "error": "검색어를 입력해 주세요."}
        try:
            _ensure_yt_dlp()
            opts = make_opts(
                {"quiet": True, "no_warnings": True, "extract_flat": True},
                force_ipv4=bool(self._config.get("force_ipv4", False)),
            )
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(f"ytsearch{max(1, min(20, int(limit)))}:{q}", download=False)
            entries = (info or {}).get("entries") or []
            results = []
            for entry in entries:
                if not entry:
                    continue
                vid = entry.get("id") or ""
                url = entry.get("url") or (f"https://www.youtube.com/watch?v={vid}" if vid else "")
                if not url:
                    continue
                if not url.startswith("http"):
                    url = f"https://www.youtube.com/watch?v={url}"
                thumb = entry.get("thumbnail") or (f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else "")
                results.append({
                    "id": vid,
                    "title": entry.get("title") or url,
                    "url": url,
                    "duration": entry.get("duration") or 0,
                    "uploader": entry.get("uploader") or entry.get("channel") or "",
                    "thumbnail": thumb,
                })
            return {"ok": True, "items": results}
        except Exception as exc:
            return {"ok": False, "items": [], "error": str(exc)}

    def add_download(
        self,
        raw_urls: str,
        fmt: str,
        quality: str,
        start_time: str = "",
        end_time: str = "",
        subtitles: Optional[bool] = None,
        audio_quality: str = "",
        target_size_mb: str = "",
    ) -> List[Dict[str, Any]]:
        urls = [u.strip() for u in raw_urls.splitlines() if u.strip()]
        created: List[Dict[str, Any]] = []
        for raw_url in urls:
            try:
                url = validate_url(raw_url)
                validation_error = ""
            except ValueError as exc:
                self._notify_toast(self._t().get("toast_invalid_url", "유효하지 않은 URL입니다: {url}").format(url=raw_url))
                continue

            if _is_channel_url(url) or _is_playlist_url(url):
                group_id = str(uuid.uuid4())[:8]
                kind = "channel" if _is_channel_url(url) else "playlist"
                grp = {
                    "id": group_id,
                    "kind": kind,
                    "url": url,
                    "title": url,
                    "thumbnail": "",
                    "status": "fetching",
                    "error": "",
                    "format": fmt,
                    "quality": quality,
                    "numbering": False,
                    "total_count": 0,
                    "categories": [],
                }
                with self._lock:
                    self._groups.insert(0, grp)
                    groups_snapshot = list(self._groups)
                _save_groups(groups_snapshot)
                threading.Thread(target=self._fetch_group_metadata, args=(group_id,), daemon=True).start()
                created.append(grp)
                continue

            item_id = str(uuid.uuid4())[:8]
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
                "subtitles": subtitles,
                "audio_quality": (audio_quality or "").strip(),
                "target_size_mb": (target_size_mb or "").strip(),
                "logs": [],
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
        with self._dl_cond:
            while self._active_dl_count >= max(1, min(4, int(self._config.get("max_workers", 4)))):
                self._dl_cond.wait(timeout=1.0)
            self._active_dl_count += 1
        try:
            self._run_download_inner(item_id)
        finally:
            with self._dl_cond:
                self._active_dl_count = max(0, self._active_dl_count - 1)
                self._dl_cond.notify_all()

    def _run_download_inner(self, item_id: str) -> None:
        with self._lock:
            item = next((x for x in self._items if x["id"] == item_id), None)
        if not item:
            return

        out_dir = self._config.get("download_dir") or _default_download_dir()
        os.makedirs(out_dir, exist_ok=True)
        tpl = self._config.get("filename_tpl") or "%(title)s.%(ext)s"
        prefix = item.get("prefix") or ""
        if prefix:
            tpl = f"{prefix}{tpl}"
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
                target["out_dir"] = out_dir
                tf = target.setdefault("_temp_files", [])
                for k in ("filename", "tmpfilename"):
                    p = d.get(k)
                    if p and p not in tf:
                        tf.append(p)
                title = info.get("title")
                if title:
                    target["title"] = title
                thumb = info.get("thumbnail") or ""
                if thumb:
                    target["thumbnail"] = thumb
                channel = info.get("channel") or info.get("uploader") or ""
                if channel:
                    target["channel"] = channel
                if status == "downloading":
                    target["phase"] = "downloading"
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
                    target["phase"] = "converting"
                    if target["progress"] < 98:
                        target["progress"] = 98.0
                    target["speed"] = ""

        def _pp_hook(d: Dict[str, Any]) -> None:
            if d.get("status") in ("started", "processing"):
                with self._lock:
                    target = next((x for x in self._items if x["id"] == item_id), None)
                    if target and target.get("status") not in ("paused", "cancelling", "cancelled"):
                        target["phase"] = "converting"
                        if target.get("progress", 0) < 98:
                            target["progress"] = 98.0
                        target["speed"] = ""

        def _append_item_log(line: str) -> None:
            if not line:
                return
            with self._lock:
                target = next((x for x in self._items if x["id"] == item_id), None)
                if target is not None:
                    logs = target.setdefault("logs", [])
                    logs.append(str(line))
                    if len(logs) > 300:
                        del logs[: len(logs) - 300]

        class _ItemLogger:
            def debug(self, msg: str) -> None:
                _append_item_log(msg)

            def info(self, msg: str) -> None:
                _append_item_log(msg)

            def warning(self, msg: str) -> None:
                _append_item_log(f"[warning] {msg}")

            def error(self, msg: str) -> None:
                _append_item_log(f"[error] {msg}")

        extra: Dict[str, Any] = {
            "format": _build_format_selector(
                item["format"],
                item["quality"],
                bool(self._config.get("h264_prefer", True)),
            ),
            "outtmpl": outtmpl,
            "progress_hooks": [_hook],
            "postprocessor_hooks": [_pp_hook],
            "logger": _ItemLogger(),
        }
        if FFMPEG_EXE:
            extra["ffmpeg_location"] = FFMPEG_EXE
        if item["format"] in ("mp3", "m4a", "flac", "wav", "opus"):
            aq = item.get("audio_quality") or str(self._config.get("audio_quality", "192"))
            if aq == "best":
                aq = "0"
            extra["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": item["format"],
                    "preferredquality": "0" if item["format"] in ("flac", "wav") else aq,
                }
            ]
        elif item["format"] in ("mp4", "webm", "mkv"):
            extra["merge_output_format"] = item["format"]
            if item["format"] == "mp4":
                ppa = dict(extra.get("postprocessor_args") or {})
                ppa["merger"] = ["-movflags", "+faststart"]
                extra["postprocessor_args"] = ppa

        ratelimit = _parse_speed_limit(str(self._config.get("speed_limit", "Unlimited")))
        if ratelimit:
            extra["ratelimit"] = ratelimit

        browser = self._config.get("cookie_browser")
        if browser and browser != "None":
            extra["cookiesfrombrowser"] = (browser.lower(),)

        speed_limit = str(self._config.get("speed_limit") or "Unlimited").strip()
        if speed_limit and speed_limit.lower() != "unlimited":
            m_rate = re.match(r"^\s*(\d+(?:\.\d+)?)\s*([kmg]?)", speed_limit, re.IGNORECASE)
            if m_rate:
                val = float(m_rate.group(1))
                unit = m_rate.group(2).lower()
                mult = {"k": 1024, "m": 1024 * 1024, "g": 1024 * 1024 * 1024}.get(unit, 1024 * 1024)
                extra["ratelimit"] = int(val * mult)

        if self._config.get("h264_prefer", True):
            extra["format_sort"] = ["vcodec:h264"]

        try:
            embed_thumb = bool(self._config.get("embed_thumbnail", True))
            use_subs = item.get("subtitles")
            if use_subs is None:
                use_subs = bool(self._config.get("subtitles", False))
            opts = make_opts(
                extra,
                embed_subtitles=bool(use_subs),
                embed_metadata=embed_thumb,
                embed_chapters=bool(self._config.get("embed_chapters", True)),
                force_ipv4=bool(self._config.get("force_ipv4", False)),
            )
            if self._config.get("playlist_subfolder", False):
                sub = item.get("subfolder") or "%(playlist_title,.)s"
                opts["outtmpl"] = os.path.join(out_dir, sub, tpl)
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
                if not any(isinstance(p, dict) and p.get("key") == "FFmpegThumbnailsConvertor" for p in pps):
                    pps.append({"key": "FFmpegThumbnailsConvertor", "format": "jpg"})
                if not any(isinstance(p, dict) and p.get("key") == "EmbedThumbnail" for p in pps):
                    pps.append({"key": "EmbedThumbnail"})
                opts["postprocessors"] = pps
            target_mb_raw = (item.get("target_size_mb") or "").strip()
            if target_mb_raw:
                try:
                    target_bytes = int(float(target_mb_raw) * 1024 * 1024)
                    if target_bytes > 0:
                        ppa = dict(opts.get("postprocessor_args") or {})
                        ffmpeg_args = list(ppa.get("ffmpeg") or [])
                        ffmpeg_args.extend(["-fs", str(target_bytes)])
                        ppa["ffmpeg"] = ffmpeg_args
                        opts["postprocessor_args"] = ppa
                except ValueError:
                    pass
            with self._lock:
                target = next((x for x in self._items if x["id"] == item_id), None)
                if target:
                    target["phase"] = "extracting"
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
            if filepath and os.path.exists(filepath):
                d_dir = os.path.dirname(filepath)
                b_name = os.path.basename(filepath)
                nfc_name = unicodedata.normalize("NFC", b_name)
                if nfc_name != b_name:
                    nfc_path = os.path.join(d_dir, nfc_name)
                    try:
                        os.replace(filepath, nfc_path)
                        filepath = nfc_path
                    except OSError:
                        pass
            thumb = info.get("thumbnail") or ""
            channel = info.get("channel") or info.get("uploader") or ""
            with self._lock:
                target = next((x for x in self._items if x["id"] == item_id), None)
                if target:
                    target["title"] = title
                    target["status"] = "completed"
                    target["phase"] = "done"
                    target["progress"] = 100.0
                    target["speed"] = ""
                    target["paused"] = False
                    if filepath:
                        target["filepath"] = filepath
                        if os.path.isfile(filepath):
                            target["size_text"] = _format_bytes(os.path.getsize(filepath))
                    if thumb and not target.get("thumbnail"):
                        target["thumbnail"] = thumb
                    if channel:
                        target["channel"] = channel
                self._refresh_status_locked()
            _save_history(self._items)
            self._notify_toast(self._t().get("toast_download_done_item", "다운로드 완료: {title}").format(title=title))
        except Exception as exc:
            msg = str(exc)
            cancelled = (
                isinstance(exc, yt_dlp.utils.DownloadCancelled)
                or "취소" in msg
                or "cancelled" in msg.lower()
            )
            cancelled_snapshot: Optional[Dict[str, Any]] = None
            with self._lock:
                target = next((x for x in self._items if x["id"] == item_id), None)
                if target:
                    target["paused"] = False
                    target["speed"] = ""
                    if cancelled:
                        target["status"] = "cancelled"
                        target["error"] = ""
                        cancelled_snapshot = dict(target)
                        if "_temp_files" in target:
                            cancelled_snapshot["_temp_files"] = list(target["_temp_files"])
                    else:
                        target["status"] = "failed"
                        _, friendly_err = classify_download_error(exc)
                        target["error"] = friendly_err
                self._refresh_status_locked()
            if cancelled and cancelled_snapshot:
                cancelled_snapshot.setdefault("out_dir", out_dir)
                self._cleanup_item_temp_files(cancelled_snapshot, delete_final_file=False)
            _save_history(self._items)

    def _refresh_status_locked(self) -> None:
        statuses = [x.get("status") for x in self._items]
        active = any(s in ("downloading", "paused", "cancelling") for s in statuses)
        if self._global_paused and active:
            self._status_text = self._t().get("status_paused", "일시 중지됨")
        elif any(s == "cancelling" for s in statuses):
            self._status_text = self._t().get("status_cancelling", "취소 중...")
        elif active:
            self._status_text = self._t().get("status_downloading_simple", "다운로드 중...")
        elif any(s == "failed" for s in statuses):
            self._status_text = self._t().get("status_partial_failed", "일부 항목 실패")
        else:
            self._status_text = self._t().get("status_ready", "준비 완료")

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

    def toggle_pause_group(self, group_id: str) -> None:
        with self._lock:
            targets = [
                x for x in self._items
                if x.get("group_id") == group_id and x.get("status") in ("downloading", "paused")
            ]
            if not targets:
                return
            any_running = any(x.get("status") == "downloading" and not x.get("paused") for x in targets)
            for item in targets:
                ev = self._ensure_pause_event(item["id"])
                if any_running:
                    ev.clear()
                    item["paused"] = True
                    item["status"] = "paused"
                    item["speed"] = ""
                else:
                    ev.set()
                    item["paused"] = False
                    item["status"] = "downloading"
            self._refresh_status_locked()

    def cancel_group(self, group_id: str) -> None:
        with self._lock:
            for item in self._items:
                if item.get("group_id") == group_id and item.get("status") in ("downloading", "paused", "cancelling"):
                    item_id = item["id"]
                    self._cancel_flags[item_id] = True
                    item["status"] = "cancelling"
                    item["paused"] = False
                    item["speed"] = ""
                    self._ensure_pause_event(item_id).set()
            grp = next((g for g in self._groups if g["id"] == group_id), None)
            if grp and grp.get("status") == "downloading":
                grp["status"] = "cancelled"
            self._refresh_status_locked()
        _save_groups(self._groups)

    def open_group_folder(self, group_id: str) -> None:
        folder = ""
        with self._lock:
            for it in self._items:
                if it.get("group_id") == group_id and it.get("filepath"):
                    p = Path(it["filepath"])
                    if p.exists():
                        folder = str(p.parent)
                        break
            if not folder:
                folder = str(self._output_dir)
        try:
            if os.name == "nt":
                os.startfile(folder)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", folder])
            else:
                subprocess.Popen(["xdg-open", folder])
        except Exception:
            pass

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
        kill_child_ffmpeg_processes()

    def open_item(self, item_id: str) -> None:
        with self._lock:
            item = next((x for x in self._items if x["id"] == item_id), None)
            path = (item or {}).get("filepath") or ""
            temp_files = list((item or {}).get("_temp_files") or [])
        if path and os.path.exists(path):
            if sys.platform == "win32":
                os.startfile(path)
            return
        # Allow playing in-progress downloaded temp/part files while downloading
        candidates = [p for p in reversed(temp_files) if p and os.path.exists(p)]
        for cand in candidates:
            if sys.platform == "win32":
                try:
                    os.startfile(cand)
                    return
                except OSError:
                    continue
        self.open_folder()

    def cleanup_temp_files(self) -> Dict[str, Any]:
        removed = cleanup_temp_files(self._output_dir)
        return {"removed": removed}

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
        snapshots: List[Dict[str, Any]] = []
        with self._lock:
            for x in self._items:
                self._cancel_flags[x["id"]] = True
                ev = self._pause_events.get(x["id"])
                if ev:
                    ev.set()
                snap = dict(x)
                if "_temp_files" in x:
                    snap["_temp_files"] = list(x["_temp_files"])
                snapshots.append(snap)
            self._global_pause.set()
            self._global_paused = False
            self._items.clear()
            self._status_text = self._t().get("status_ready", "준비 완료")
        _save_history(self._items)
        for snap in snapshots:
            self._cleanup_item_temp_files(snap, delete_final_file=delete_files)

    def upgrade_ytdlp(self) -> None:
        self._status_text = self._t().get("status_upgrading", "yt-dlp 업그레이드 중...")
        def _run():
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "--no-cache-dir", "--upgrade", "--pre", "yt-dlp", "--quiet"], check=True)
                self._status_text = self._t().get("status_ready", "준비 완료")
                self._notify_toast(self._t().get("toast_ytdlp_upgraded", "yt-dlp가 최신 버전으로 업그레이드되었습니다."))
            except Exception:
                self._status_text = self._t().get("status_upgrade_fail", "업그레이드 실패")
        threading.Thread(target=_run, daemon=True).start()

    def minimize_window(self) -> None:
        if self._window:
            self._window.minimize()

    def start_drag(self) -> None:
        if sys.platform != "win32" or not self._window:
            return
        try:
            import ctypes
            user32 = ctypes.windll.user32
            hwnd = None
            if self._window.native is not None and hasattr(self._window.native, "Handle"):
                hwnd = int(self._window.native.Handle.ToInt64())
            if hwnd:
                def _drag() -> None:
                    user32.ReleaseCapture()
                    user32.SendMessageW(hwnd, 0x00A1, 2, 0)  # WM_NCLBUTTONDOWN, HTCAPTION
                if getattr(self._window.native, "InvokeRequired", False):
                    import System  # type: ignore
                    self._window.native.Invoke(System.Action(_drag))
                else:
                    _drag()
        except Exception:
            pass

    def start_resize(self, hit: int) -> None:
        if sys.platform != "win32" or not self._window:
            return
        if hit not in (10, 11, 12, 13, 14, 15, 16, 17):
            return
        try:
            import ctypes
            user32 = ctypes.windll.user32
            hwnd = None
            if self._window.native is not None and hasattr(self._window.native, "Handle"):
                hwnd = int(self._window.native.Handle.ToInt64())
            if hwnd:
                def _resize() -> None:
                    user32.ReleaseCapture()
                    user32.SendMessageW(hwnd, 0x0112, 0xF000 + (int(hit) - 9), 0)  # WM_SYSCOMMAND, SC_SIZE
                if getattr(self._window.native, "InvokeRequired", False):
                    import System  # type: ignore
                    self._window.native.Invoke(System.Action(_resize))
                else:
                    _resize()
        except Exception:
            pass

    def is_maximized(self) -> bool:
        if sys.platform == "win32" and self._window:
            try:
                import ctypes
                hwnd = None
                for attr in ("hwnd", "native"):
                    val = getattr(self._window, attr, None)
                    if isinstance(val, int) and val:
                        hwnd = val
                        break
                    if val is not None and hasattr(val, "Handle"):
                        try:
                            hwnd = int(val.Handle.ToInt64())
                            break
                        except Exception:
                            pass
                if not hwnd:
                    hwnd = ctypes.windll.user32.FindWindowW(None, "ClipDock")
                if hwnd:
                    zoomed = bool(ctypes.windll.user32.IsZoomed(hwnd))
                    self._maximized = zoomed
                    return zoomed
            except Exception:
                pass
        return bool(self._maximized)

    def toggle_maximize(self) -> bool:
        if not self._window:
            return False
        if self.is_maximized():
            self._window.restore()
            self._maximized = False
        else:
            self._window.maximize()
            self._maximized = True
        self._minimized = False
        return self._maximized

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


def _build_splash_html() -> str:
    import base64

    logo_html = (
        '<svg width="72" height="72" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<rect width="64" height="64" rx="16" fill="url(#g)"/>'
        '<path d="M26 20L46 32L26 44V20Z" fill="#fff"/>'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">'
        '<stop stop-color="#6366f1"/><stop offset="1" stop-color="#ec4899"/></linearGradient></defs></svg>'
    )
    candidates = [
        Path(getattr(sys, "_MEIPASS", "")) / "assets" / "icon.png",
        Path(__file__).resolve().parents[3] / "assets" / "icon.png",
    ]
    for p in candidates:
        if p.is_file():
            try:
                b64 = base64.b64encode(p.read_bytes()).decode("ascii")
                logo_html = f'<img src="data:image/png;base64,{b64}" alt="ClipDock" class="logo-img" />'
                break
            except OSError:
                pass

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%; height: 100%; overflow: hidden;
    background: #0d0e11; color: #f4f4f5;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex; align-items: center; justify-content: center;
    user-select: none;
  }}
  .splash {{
    display: flex; flex-direction: column; align-items: center; gap: 18px;
    animation: fadeUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) forwards;
  }}
  .logo-wrap {{
    position: relative; width: 84px; height: 84px;
    display: flex; align-items: center; justify-content: center;
  }}
  .logo-glow {{
    position: absolute; inset: -10px; border-radius: 26px;
    background: radial-gradient(circle, rgba(99,102,241,0.35) 0%, transparent 70%);
    animation: pulse 2s ease-in-out infinite;
  }}
  .logo-img {{
    width: 76px; height: 76px; border-radius: 18px; position: relative; z-index: 1;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
  }}
  .title {{ font-size: 22px; font-weight: 700; letter-spacing: 0.4px; }}
  .bar {{
    width: 160px; height: 3px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.1); overflow: hidden;
  }}
  .bar-fill {{
    width: 45%; height: 100%; border-radius: 999px;
    background: linear-gradient(90deg, #6366f1, #ec4899);
    animation: slide 1.1s ease-in-out infinite;
  }}
  @keyframes fadeUp {{
    from {{ opacity: 0; transform: translateY(10px) scale(0.96); }}
    to {{ opacity: 1; transform: translateY(0) scale(1); }}
  }}
  @keyframes pulse {{
    0%, 100% {{ opacity: 0.55; transform: scale(0.96); }}
    50% {{ opacity: 1; transform: scale(1.06); }}
  }}
  @keyframes slide {{
    0% {{ transform: translateX(-100%); }}
    100% {{ transform: translateX(260%); }}
  }}
</style>
</head>
<body>
  <div class="splash">
    <div class="logo-wrap">
      <div class="logo-glow"></div>
      {logo_html}
    </div>
    <div class="title">ClipDock</div>
    <div class="bar"><div class="bar-fill"></div></div>
  </div>
</body>
</html>"""


def _enable_win32_frameless_behaviors(win) -> None:
    """Enable native resize, Aero Snap, and Alt+Space menu on frameless Windows."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.WinDLL("user32")
        dwmapi = ctypes.WinDLL("dwmapi")
        gdi32 = ctypes.WinDLL("gdi32")
        gdi32.CreateSolidBrush.restype = wintypes.HBRUSH
        dark_brush = gdi32.CreateSolidBrush(0x00110E0D)

        hwnd = None
        for attr in ("hwnd", "native"):
            val = getattr(win, attr, None)
            if isinstance(val, int) and val:
                hwnd = val
                break
            if val is not None and hasattr(val, "Handle"):
                try:
                    hwnd = int(val.Handle.ToInt64())
                    break
                except Exception:
                    pass
        if not hwnd:
            hwnd = user32.FindWindowW(None, "ClipDock")
        if not hwnd:
            return

        GWL_STYLE = -16
        GWLP_WNDPROC = -4
        WS_THICKFRAME = 0x00040000
        WS_SYSMENU = 0x00080000
        WS_MINIMIZEBOX = 0x00020000
        WS_MAXIMIZEBOX = 0x00010000
        SWP_NOMOVE = 0x0002
        SWP_NOSIZE = 0x0001
        SWP_NOZORDER = 0x0004
        SWP_FRAMECHANGED = 0x0020

        WM_NCCALCSIZE = 0x0083
        WM_NCHITTEST = 0x0084
        HTLEFT = 10
        HTRIGHT = 11
        HTTOP = 12
        HTTOPLEFT = 13
        HTTOPRIGHT = 14
        HTBOTTOM = 15
        HTBOTTOMLEFT = 16
        HTBOTTOMRIGHT = 17

        class MARGINS(ctypes.Structure):
            _fields_ = [
                ("cxLeftWidth", ctypes.c_int),
                ("cxRightWidth", ctypes.c_int),
                ("cyTopHeight", ctypes.c_int),
                ("cyBottomHeight", ctypes.c_int),
            ]

        class MONITORINFO(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.DWORD),
                ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT),
                ("dwFlags", wintypes.DWORD),
            ]

        class MINMAXINFO(ctypes.Structure):
            _fields_ = [
                ("ptReserved", wintypes.POINT),
                ("ptMaxSize", wintypes.POINT),
                ("ptMaxPosition", wintypes.POINT),
                ("ptMinTrackSize", wintypes.POINT),
                ("ptMaxTrackSize", wintypes.POINT),
            ]

        is_64 = ctypes.sizeof(ctypes.c_void_p) == 8
        get_long = user32.GetWindowLongPtrW if is_64 else user32.GetWindowLongW
        set_long = user32.SetWindowLongPtrW if is_64 else user32.SetWindowLongW
        LRESULT = ctypes.c_ssize_t
        WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

        get_long.restype = ctypes.c_ssize_t
        get_long.argtypes = [wintypes.HWND, ctypes.c_int]
        set_long.restype = ctypes.c_ssize_t
        set_long.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
        user32.CallWindowProcW.restype = LRESULT
        user32.CallWindowProcW.argtypes = [ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
        user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.FillRect.argtypes = [wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.HBRUSH]
        user32.IsZoomed.argtypes = [wintypes.HWND]
        user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
        user32.MonitorFromWindow.restype = wintypes.HMONITOR
        user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFO)]
        dwmapi.DwmExtendFrameIntoClientArea.argtypes = [wintypes.HWND, ctypes.POINTER(MARGINS)]

        def _apply() -> None:
            nonlocal hwnd
            if win.native is not None and hasattr(win.native, "Handle"):
                hwnd = int(win.native.Handle.ToInt64())
                try:
                    import clr  # type: ignore
                    clr.AddReference("System.Drawing")
                    import System.Drawing as Drawing  # type: ignore
                    win.native.BackColor = Drawing.Color.FromArgb(13, 14, 17)
                except Exception:
                    pass
            if not hwnd:
                hwnd = user32.FindWindowW(None, "ClipDock")
            if not hwnd:
                return

            style = get_long(hwnd, GWL_STYLE)
            style |= WS_THICKFRAME | WS_SYSMENU | WS_MINIMIZEBOX | WS_MAXIMIZEBOX
            set_long(hwnd, GWL_STYLE, style)

            try:
                DWMWA_BORDER_COLOR = 34
                DWMWA_COLOR_NONE = ctypes.c_uint32(0xFFFFFFFE)
                dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_BORDER_COLOR, ctypes.byref(DWMWA_COLOR_NONE), 4)
            except Exception:
                pass

            orig_proc = get_long(hwnd, GWLP_WNDPROC)

            def _wnd_proc(h, msg, wparam, lparam):
                if msg == 0x0024 and lparam:  # WM_GETMINMAXINFO
                    mmi = ctypes.cast(lparam, ctypes.POINTER(MINMAXINFO)).contents
                    mmi.ptMinTrackSize.x = max(mmi.ptMinTrackSize.x, 980)
                    mmi.ptMinTrackSize.y = max(mmi.ptMinTrackSize.y, 560)
                    hmon = user32.MonitorFromWindow(h, 2)
                    mi = MONITORINFO()
                    mi.cbSize = ctypes.sizeof(MONITORINFO)
                    if user32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
                        rc_work = mi.rcWork
                        rc_mon = mi.rcMonitor
                        mmi.ptMaxPosition.x = rc_work.left - rc_mon.left
                        mmi.ptMaxPosition.y = rc_work.top - rc_mon.top
                        mmi.ptMaxSize.x = rc_work.right - rc_work.left
                        mmi.ptMaxSize.y = rc_work.bottom - rc_work.top
                    return 0
                if msg == 0x0014:  # WM_ERASEBKGND
                    rc = wintypes.RECT()
                    if user32.GetClientRect(h, ctypes.byref(rc)):
                        user32.FillRect(wparam, ctypes.byref(rc), dark_brush)
                        return 1
                if msg in (0x0086, 0x0006):  # WM_NCACTIVATE, WM_ACTIVATE
                    res = user32.CallWindowProcW(orig_proc, h, msg, wparam, lparam)
                    try:
                        c = ctypes.c_uint32(0xFFFFFFFE)
                        dwmapi.DwmSetWindowAttribute(h, 34, ctypes.byref(c), 4)
                    except Exception:
                        pass
                    return res
                if msg == WM_NCCALCSIZE and wparam:
                    if user32.IsZoomed(h):
                        rect = ctypes.cast(lparam, ctypes.POINTER(wintypes.RECT)).contents
                        hmon = user32.MonitorFromWindow(h, 2)
                        mi = MONITORINFO()
                        mi.cbSize = ctypes.sizeof(MONITORINFO)
                        if user32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
                            rect.left = mi.rcWork.left
                            rect.top = mi.rcWork.top
                            rect.right = mi.rcWork.right
                            rect.bottom = mi.rcWork.bottom
                    return 0
                if msg == WM_NCHITTEST:
                    x = ctypes.c_short(lparam & 0xFFFF).value
                    y = ctypes.c_short((lparam >> 16) & 0xFFFF).value
                    wr = wintypes.RECT()
                    if user32.GetWindowRect(h, ctypes.byref(wr)) and not user32.IsZoomed(h):
                        b = 8
                        left = x < wr.left + b
                        right = x >= wr.right - b
                        top = y < wr.top + b
                        bottom = y >= wr.bottom - b
                        if top and left:
                            return HTTOPLEFT
                        if top and right:
                            return HTTOPRIGHT
                        if bottom and left:
                            return HTBOTTOMLEFT
                        if bottom and right:
                            return HTBOTTOMRIGHT
                        if left:
                            return HTLEFT
                        if right:
                            return HTRIGHT
                        if top:
                            return HTTOP
                        if bottom:
                            return HTBOTTOM
                return user32.CallWindowProcW(orig_proc, h, msg, wparam, lparam)

            new_proc = WNDPROC(_wnd_proc)
            win._clipdock_wndproc = new_proc
            set_long(hwnd, GWLP_WNDPROC, ctypes.cast(new_proc, ctypes.c_void_p).value)
            user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED)

        if win.native is not None and getattr(win.native, "InvokeRequired", False):
            import System  # type: ignore
            win.native.Invoke(System.Action(_apply))
        else:
            _apply()
    except Exception as exc:
        print(f"[ClipDock win32] {exc}", file=sys.stderr)


def run_webview_app() -> None:
    html_path = Path(__file__).resolve().parent / "web" / "index.html"
    api = ClipDockApi()
    win = webview.create_window(
        "ClipDock",
        html=_build_splash_html(),
        js_api=api,
        width=1060,
        height=680,
        min_size=(980, 560),
        frameless=True,
        easy_drag=False,
        background_color="#0d0e11",
    )
    api.attach_window(win)
    win.events.shown += lambda: _enable_win32_frameless_behaviors(win)

    def _on_closing() -> None:
        try:
            kill_child_ffmpeg_processes()
        except Exception:
            pass

    win.events.closing += _on_closing

    def _on_started() -> None:
        started_at = time.monotonic()
        try:
            import pyi_splash  # type: ignore
            if pyi_splash.is_alive():
                pyi_splash.close()
        except Exception:
            pass
        _register_focus_protocol()
        _ensure_yt_dlp()
        elapsed = time.monotonic() - started_at
        if elapsed < 0.45:
            time.sleep(0.45 - elapsed)
        win.load_url(html_path.as_uri())

    webview.start(func=_on_started, debug=False, private_mode=False)

import os
import sys

yt_dlp = None
FFMPEG_EXE = None

YT_COOKIE_CFG = {"source": "", "file": ""}


def base_opts():
    if sys.platform == "win32":
        os.environ.setdefault("PYTHONUTF8", "1")
    return {
        "quiet": True,
        "no_warnings": True,
        "encoding": "utf-8",
        "windowsfilenames": True,
        "retries": 10,
        "fragment_retries": 10,
        "extractor_retries": 5,
        "file_access_retries": 3,
        "socket_timeout": 30,
        "remote_components": ["ejs:github"],
        "sleep_interval_requests": 1,
        "geo_bypass": True,
        "ignoreerrors": False,
        "ffmpeg_location": FFMPEG_EXE,
        "cachedir": False,
    }


def make_opts(
    extra: dict,
    *,
    embed_subtitles: bool = False,
    embed_metadata: bool = False,
    embed_chapters: bool = False,
    resume: bool = True,
    force_ipv4: bool = False,
) -> dict:
    o = base_opts()
    if resume:
        o["continuedl"] = True
    if force_ipv4:
        o["force_ipv4"] = True
    if embed_subtitles:
        o["writesubtitles"] = True
        o["writeautomaticsub"] = True
        o["embedsubtitles"] = True
    if embed_metadata:
        o["addmetadata"] = True
    if embed_chapters:
        o["embedchapters"] = True
    if "ffmpeg_location" not in o or not o["ffmpeg_location"]:
        search_dirs = []
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            search_dirs.append(meipass)
        exe_dir = (
            os.path.dirname(os.path.abspath(sys.executable))
            if getattr(sys, "frozen", False)
            else os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        )
        search_dirs.append(exe_dir)
        _ff_name = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
        for d in search_dirs:
            if os.path.exists(os.path.join(d, _ff_name)):
                o["ffmpeg_location"] = d
                break
    src = YT_COOKIE_CFG.get("source", "")
    cfile = YT_COOKIE_CFG.get("file", "")
    if src in ("chrome", "edge", "firefox", "whale", "brave"):
        o["cookiesfrombrowser"] = (src,)
    elif src == "file" and cfile and os.path.isfile(cfile):
        o["cookiefile"] = cfile
    o.update(extra or {})
    return o


_ERROR_PATTERNS = (
    (("sign in to confirm", "age-restricted", "confirm your age"), "auth_or_age", "로그인이 필요하거나 연령 제한이 걸린 영상입니다. 쿠키 설정을 확인해 주세요."),
    (("private video", "this video is private"), "private", "비공개 영상은 다운로드할 수 없습니다."),
    (("video unavailable", "has been removed", "account associated with this video has been terminated"), "unavailable", "삭제되었거나 이용할 수 없는 영상입니다."),
    (("geo-restricted", "not available in your country"), "geo_blocked", "지역 제한으로 인해 현재 국가에서 접근할 수 없습니다."),
    (("timed out", "connection", "name resolution", "network is unreachable", "urlopen error"), "network", "네트워크 연결이 불안정하거나 시간 초과되었습니다."),
    (("no space left", "permission denied", "disk full"), "disk", "저장 공간이 부족하거나 폴더 쓰기 권한이 없습니다."),
)


def classify_download_error(error: Exception | str) -> tuple[str, str]:
    """Classify a yt-dlp/download error into (category, user_message)."""
    msg = str(error or "").lower()
    for keywords, category, friendly in _ERROR_PATTERNS:
        if any(kw in msg for kw in keywords):
            return category, friendly
    return "unknown", f"다운로드 중 오류가 발생했습니다: {error}"


CLIENT_FALLBACK_PROFILES = (
    None,
    {"youtube": {"player_client": ["android", "web"]}},
    {"youtube": {"player_client": ["ios", "tv"]}},
    {"youtube": {"player_client": ["mweb", "android_vr"]}},
)


def should_retry_with_fallback(error: Exception | str) -> bool:
    """Return True if an error may be resolved by switching YouTube player_client."""
    msg = str(error or "").lower()
    if "cancelled" in msg or "취소" in msg:
        return False
    category, _ = classify_download_error(error)
    return category not in ("private", "unavailable", "disk")


def extract_info_with_fallback(ydl_cls, url: str, opts: dict, *, download: bool = True, log_fn=None) -> dict:
    """Run yt-dlp extract_info, falling back to alternative YouTube player clients on retryable errors."""
    last_exc = None
    for idx, profile in enumerate(CLIENT_FALLBACK_PROFILES):
        attempt_opts = dict(opts)
        if profile is not None:
            existing_args = dict(attempt_opts.get("extractor_args") or {})
            existing_args.update(profile)
            attempt_opts["extractor_args"] = existing_args
            if log_fn:
                clients = profile.get("youtube", {}).get("player_client", [])
                log_fn(f"클라이언트 폴백 재시도 ({', '.join(clients)}): {url}")
        try:
            with ydl_cls(attempt_opts) as ydl:
                return ydl.extract_info(url, download=download) or {}
        except Exception as exc:
            last_exc = exc
            if "requested format is not available" in str(exc).lower() and attempt_opts.get("format") != "bestvideo*+bestaudio/best":
                relaxed_opts = dict(attempt_opts)
                relaxed_opts["format"] = "bestvideo*+bestaudio/best"
                relaxed_opts.pop("format_sort", None)
                if log_fn:
                    log_fn(f"포맷 완화 재시도 (bestvideo*+bestaudio/best): {url}")
                try:
                    with ydl_cls(relaxed_opts) as ydl:
                        return ydl.extract_info(url, download=download) or {}
                except Exception as relaxed_exc:
                    last_exc = relaxed_exc
            if idx == len(CLIENT_FALLBACK_PROFILES) - 1 or not should_retry_with_fallback(last_exc):
                raise
    if last_exc is not None:
        raise last_exc
    return {}


_TEMP_FILE_SUFFIXES = (
    ".temp.mp4",
    ".temp.mkv",
    ".temp.webm",
    ".temp.m4a",
    ".temp.mp3",
    ".part",
    ".ytdl",
)


def kill_child_ffmpeg_processes() -> int:
    """Terminate descendant ffmpeg processes spawned by this ClipDock process (Windows)."""
    if sys.platform != "win32":
        return 0
    import ctypes
    from ctypes import wintypes

    TH32CS_SNAPPROCESS = 0x00000002
    PROCESS_TERMINATE = 0x0001
    INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.POINTER(wintypes.ULONG)),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.WCHAR * wintypes.MAX_PATH),
        ]

    kernel32 = ctypes.windll.kernel32
    snapshot = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if snapshot == INVALID_HANDLE_VALUE:
        return 0

    children: dict[int, list[tuple[int, str]]] = {}
    try:
        entry = PROCESSENTRY32W()
        entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        if kernel32.Process32FirstW(snapshot, ctypes.byref(entry)):
            while True:
                children.setdefault(entry.th32ParentProcessID, []).append(
                    (entry.th32ProcessID, entry.szExeFile.lower())
                )
                if not kernel32.Process32NextW(snapshot, ctypes.byref(entry)):
                    break
    finally:
        kernel32.CloseHandle(snapshot)

    root_pid = os.getpid()
    stack = [root_pid]
    seen: set[int] = {root_pid}
    killed = 0
    while stack:
        pid = stack.pop()
        for child_pid, exe_name in children.get(pid, []):
            if child_pid in seen:
                continue
            seen.add(child_pid)
            stack.append(child_pid)
            if exe_name.startswith("ffmpeg"):
                handle = kernel32.OpenProcess(PROCESS_TERMINATE, False, child_pid)
                if handle:
                    try:
                        if kernel32.TerminateProcess(handle, 1):
                            killed += 1
                    finally:
                        kernel32.CloseHandle(handle)
    return killed


def cleanup_temp_files(output_dir: str | os.PathLike, *, retries: int = 3, delay: float = 0.25) -> int:
    """Remove leftover yt-dlp temporary files in output_dir with retries."""
    import time

    if not output_dir or not os.path.isdir(output_dir):
        return 0

    removed = 0
    for root, _dirs, files in os.walk(output_dir):
        for name in files:
            low = name.lower()
            if not any(low.endswith(suf) for suf in _TEMP_FILE_SUFFIXES):
                continue
            path = os.path.join(root, name)
            for attempt in range(max(1, retries)):
                try:
                    os.remove(path)
                    removed += 1
                    break
                except FileNotFoundError:
                    break
                except OSError:
                    if attempt < retries - 1:
                        time.sleep(delay)
    return removed

import os
import sys

yt_dlp = None
FFMPEG_EXE = None

YT_COOKIE_CFG = {"source": "", "file": ""}


def base_opts():
    return {
        "quiet": True,
        "no_warnings": True,
        "retries": 10,
        "fragment_retries": 10,
        "extractor_retries": 5,
        "file_access_retries": 3,
        "socket_timeout": 30,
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
) -> dict:
    o = base_opts()
    if resume:
        o["continuedl"] = True
    if embed_subtitles:
        o["writesubtitles"] = True
        o["writeautomaticsub"] = True
        o["embedsubtitles"] = True
    if embed_metadata:
        o["addmetadata"] = True
    if embed_chapters:
        o["embedchapters"] = True
    if "ffmpeg_location" not in o or not o["ffmpeg_location"]:
        exe_dir = (
            os.path.dirname(os.path.abspath(sys.executable))
            if getattr(sys, "frozen", False)
            else os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        )
        local_ff = os.path.join(exe_dir, "ffmpeg.exe")
        if os.path.exists(local_ff):
            o["ffmpeg_location"] = exe_dir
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

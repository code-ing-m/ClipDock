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

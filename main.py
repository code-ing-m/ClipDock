import sys, os, multiprocessing, threading, subprocess, re, unicodedata
import urllib.request, json

CURRENT_VERSION = "v1.0.3"

def _parse_ver(v: str):
    nums = [int(x) for x in re.findall(r'\d+', v or "")]
    return tuple(nums) if nums else (0,)

if __name__ == "__main__":
    multiprocessing.freeze_support()

def is_frozen():
    return getattr(sys, "frozen", False)

def get_icon_path(ico_name="icon.ico"):
    base = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, ico_name)

def _silent_install(*packages):
    if is_frozen():
        raise RuntimeError("EXE 환경에서는 자동 설치 불가")
    si = None
    if os.name == "nt":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", *packages],
                          startupinfo=si, stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

yt_dlp = None
FFMPEG_EXE = None

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

def _base_opts():
    return {"quiet":True,"no_warnings":True,"retries":10,"fragment_retries":10,
            "ignoreerrors":False,"ffmpeg_location":FFMPEG_EXE}

def _make_opts(extra):
    o=_base_opts(); o.update(extra); return o

# ── 색상/폰트 ─────────────────────────────────────
BG      = "#0d0d0f"
SURFACE = "#16161a"
CARD    = "#1c1c21"
CARD2   = "#22222a"
ACCENT  = "#7c3aed"
ACCENT2 = "#9d5cf6"
ACCENT3 = "#c084fc"
RED     = "#ef4444"
RED2    = "#f87171"
AMBER   = "#f59e0b"
GREEN   = "#10b981"
TEXT    = "#f1f0f5"
TEXT2   = "#a0a0b0"
BORDER  = "#2e2e3a"
INPUT   = "#13131a"

UI_FONT  = "Malgun Gothic"
F_TITLE  = (UI_FONT, 14, "bold")
F_LABEL  = (UI_FONT, 10)
F_SMALL  = (UI_FONT, 9)
F_MONO   = (UI_FONT, 9)
F_BTN    = (UI_FONT, 10, "bold")
F_STATUS = (UI_FONT, 9)
F_TINY   = (UI_FONT, 8)


class YouTubeDownloaderApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ClipDock")
        self.root.geometry("880x600")
        self.root.minsize(780, 585)
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.option_add("*TCombobox*Listbox.font", F_SMALL)

        try:
            p = get_icon_path("icon.ico")
            if os.path.exists(p): self.root.iconbitmap(p)
        except: pass

        self.download_path = tk.StringVar(value=os.path.expanduser("~/Downloads"))
        self.format_var    = tk.StringVar(value="mp4")
        self.quality_var   = tk.StringVar(value="최고 화질")
        self.is_running    = False
        self.is_paused     = False
        self._pause_event  = threading.Event()
        self._pause_event.set()
        self._cancel_event = threading.Event()
        self._last_save_path = ""
        self._log_visible = True
        self._saved_log_width = 330

        self._load_config()
        self._build_ui()
        if not self._log_visible:
            self._log_visible = True
            self._toggle_log_panel()
        self._center_window()
        self.root.bind("<FocusIn>", self._check_clipboard_url)
        self.dl_btn.config(state="disabled")
        self.info_btn.config(state="disabled")
        self.info_label.config(text="⏳ 모듈을 로딩 중입니다...", fg=AMBER)
        threading.Thread(target=self._load_modules, daemon=True).start()

    def _load_modules(self):
        global yt_dlp, FFMPEG_EXE
        try:
            if not is_frozen():
                try: import yt_dlp as yt
                except ImportError: _silent_install("yt-dlp"); import yt_dlp as yt
            else: import yt_dlp as yt
            yt_dlp = yt
        except Exception as ex:
            err_msg = str(ex)
            self._log(f"yt-dlp 로딩 실패: {err_msg}", "err")
            self.root.after(0, lambda m=err_msg: messagebox.showerror("오류", f"yt-dlp 로딩 실패:\n{m}"))
            return

        try:
            if not is_frozen():
                try: import imageio_ffmpeg as iio; FFMPEG_EXE=iio.get_ffmpeg_exe()
                except ImportError: _silent_install("imageio-ffmpeg"); import imageio_ffmpeg as iio; FFMPEG_EXE=iio.get_ffmpeg_exe()
            else: import imageio_ffmpeg as iio; FFMPEG_EXE=iio.get_ffmpeg_exe()
        except Exception as ex:
            err_msg = str(ex)
            self._log(f"imageio-ffmpeg 로딩 실패: {err_msg}", "err")
            self.root.after(0, lambda m=err_msg: messagebox.showerror("오류", f"imageio-ffmpeg 로딩 실패:\n{m}"))
            return

        self.root.after(0, self._on_modules_loaded)

    def _on_modules_loaded(self):
        self.dl_btn.config(state="normal")
        self.info_btn.config(state="normal")
        self.info_label.config(text="")
        self._log("모듈 및 FFmpeg 준비됨", "info")
        self._check_for_updates()

    def _check_for_updates(self):
        if not is_frozen():
            return
        def checker():
            try:
                req = urllib.request.Request("https://api.github.com/repos/xeroxhelper-rgb/ClipDock/releases/latest")
                with urllib.request.urlopen(req, timeout=5) as res:
                    data = json.loads(res.read().decode())
                    latest_ver = data.get("tag_name", "")
                    if latest_ver and _parse_ver(latest_ver) > _parse_ver(CURRENT_VERSION):
                        zip_url = ""
                        for asset in data.get("assets", []):
                            if asset.get("name", "").endswith(".zip"):
                                zip_url = asset.get("browser_download_url")
                                break
                        if zip_url:
                            self.root.after(0, lambda v=latest_ver, u=zip_url: self._prompt_update(v, u))
            except:
                pass
        threading.Thread(target=checker, daemon=True).start()

    def _prompt_update(self, version, zip_url):
        if messagebox.askyesno("업데이트 알림", f"새로운 버전({version})이 있습니다.\n지금 업데이트 하시겠습니까?"):
            threading.Thread(target=self._download_and_apply_update, args=(zip_url,), daemon=True).start()

    def _download_and_apply_update(self, zip_url):
        self.root.after(0, lambda: self.info_label.config(text="⏳ 업데이트 다운로드 중...", fg=AMBER))
        self.root.after(0, lambda: self.dl_btn.config(state="disabled"))
        try:
            import tempfile
            temp_dir = tempfile.gettempdir()
            zip_path = os.path.join(temp_dir, "ClipDock_update.zip")
            urllib.request.urlretrieve(zip_url, zip_path)
            
            bat_path = os.path.join(temp_dir, "update_clipdock.bat")
            current_dir = os.path.dirname(os.path.abspath(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))
            
            with open(bat_path, "w", encoding="utf-8") as f:
                f.write("@echo off\n")
                f.write("timeout /t 2 /nobreak > nul\n")
                f.write(f'powershell -command "Expand-Archive -Force \'{zip_path}\' \'{temp_dir}\\ClipDock_extracted\'"\n')
                # Try to copy contents. If the zip contained a root folder, copy from inside it. Otherwise copy directly.
                f.write(f'if exist "{temp_dir}\\ClipDock_extracted\\ClipDock\\*" (xcopy /y /e /q "{temp_dir}\\ClipDock_extracted\\ClipDock\\*" "{current_dir}\\") else (xcopy /y /e /q "{temp_dir}\\ClipDock_extracted\\*" "{current_dir}\\")\n')
                f.write(f'del "{zip_path}"\n')
                f.write(f'rd /s /q "{temp_dir}\\ClipDock_extracted"\n')
                f.write(f'start "" "{sys.executable}"\n')
                f.write(f'del "%~f0"\n')
                
            subprocess.Popen(bat_path, shell=True)
            os._exit(0)
        except Exception as e:
            err_msg = str(e)
            self.root.after(0, lambda m=err_msg: messagebox.showerror("오류", f"업데이트 실패: {m}"))
            self.root.after(0, lambda: self.info_label.config(text="업데이트 실패", fg=RED))
            self.root.after(0, lambda: self.dl_btn.config(state="normal"))


    def _config_path(self):
        base = os.path.dirname(os.path.abspath(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, "config.json")

    def _load_config(self):
        try:
            p = self._config_path()
            if os.path.exists(p):
                with open(p, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                if cfg.get("download_path") and os.path.isdir(cfg["download_path"]):
                    self.download_path.set(cfg["download_path"])
                if cfg.get("format") in ("mp4", "mp3", "mkv", "webm"):
                    self.format_var.set(cfg["format"])
                if cfg.get("quality") in ("최고 화질", "1080p", "720p", "480p", "360p"):
                    self.quality_var.set(cfg["quality"])
                if isinstance(cfg.get("log_visible"), bool):
                    self._log_visible = cfg["log_visible"]
        except Exception:
            pass

    def _save_config(self):
        try:
            cfg = {
                "download_path": self.download_path.get(),
                "format": self.format_var.get(),
                "quality": self.quality_var.get(),
                "log_visible": self._log_visible,
            }
            with open(self._config_path(), "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _check_clipboard_url(self, event=None):
        if event and event.widget != self.root:
            return
        if self._get_url():
            return
        try:
            clip = self.root.clipboard_get().strip()
            if re.match(r'^https?://(www\.)?(youtube\.com|youtu\.be)/', clip):
                self.url_entry.delete("1.0", "end")
                self.url_entry.config(fg=TEXT)
                self.url_entry.insert("1.0", clip)
                self._log("클립보드에서 YouTube URL을 감지했습니다.", "info")
        except Exception:
            pass

    def _center_window(self):
        self.root.update_idletasks()
        w,h = self.root.winfo_width(), self.root.winfo_height()
        sw,sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    # ── UI 빌드 ──────────────────────────────────
    def _build_ui(self):
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(fill="both", expand=True)

        # 헤더 그라디언트 바
        hbar = tk.Frame(outer, bg=ACCENT, height=3)
        hbar.pack(fill="x")

        # 타이틀 영역
        tf = tk.Frame(outer, bg=BG, pady=12)
        tf.pack(fill="x", padx=20)
        left = tk.Frame(tf, bg=BG)
        left.pack(side="left")
        tk.Label(left, text="▶", font=(UI_FONT, 14, "bold"), bg=BG, fg=ACCENT).pack(side="left")
        tk.Label(left, text="  ClipDock", font=F_TITLE, bg=BG, fg=TEXT).pack(side="left")
        tk.Label(left, text="  yt-dlp", font=F_SMALL, bg=BG, fg=TEXT2).pack(side="left", pady=4)

        self.log_toggle_btn = tk.Button(
            tf, text="📋  로그 접기 ◀", font=F_SMALL,
            bg=CARD2, fg=TEXT2, activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=10, pady=4, bd=0,
            command=self._toggle_log_panel)
        self.log_toggle_btn.pack(side="right")

        # 메인 2열 영역 (왼쪽: 컨트롤, 오른쪽: 접기/펼치기 가능한 로그)
        self.body = tk.Frame(outer, bg=BG)
        self.body.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        self.body.grid_rowconfigure(0, weight=1)
        self.body.grid_columnconfigure(0, weight=0, minsize=490)
        self.body.grid_columnconfigure(1, weight=1, minsize=250)

        self.left_pane = tk.Frame(self.body, bg=BG)
        self.left_pane.grid(row=0, column=0, sticky="nsew")

        self._card(self.left_pane, self._ui_url)
        self._card(self.left_pane, self._ui_settings)
        self._card(self.left_pane, self._ui_path)
        self._build_controls(self.left_pane)

        # 오른쪽 로그 카드
        self.log_card = tk.Frame(self.body, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        self.log_card.grid(row=0, column=1, sticky="nsew", padx=(14, 0), pady=3)
        log_inner = tk.Frame(self.log_card, bg=CARD, padx=12, pady=10)
        log_inner.pack(fill="both", expand=True)
        self._ui_log(log_inner)

    def _toggle_log_panel(self):
        self.root.update_idletasks()
        cur_w = self.root.winfo_width()
        cur_h = self.root.winfo_height()
        cur_x = self.root.winfo_x()
        cur_y = self.root.winfo_y()

        if self._log_visible:
            log_w = self.log_card.winfo_width()
            if log_w > 50:
                self._saved_log_width = log_w + 14  # padx=(14, 0) 포함
            self.log_card.grid_remove()
            self.body.grid_columnconfigure(1, weight=0, minsize=0)
            self.body.grid_columnconfigure(0, weight=1, minsize=480)
            self._log_visible = False
            self.log_toggle_btn.config(text="📋  로그 펼치기 ▶", fg=TEXT)
            new_w = max(530, cur_w - self._saved_log_width)
            self.root.minsize(520, 585)
            self.root.geometry(f"{new_w}x{cur_h}+{cur_x}+{cur_y}")
        else:
            self.body.grid_columnconfigure(0, weight=0, minsize=490)
            self.body.grid_columnconfigure(1, weight=1, minsize=250)
            self.log_card.grid()
            self._log_visible = True
            self.log_toggle_btn.config(text="📋  로그 접기 ◀", fg=TEXT2)
            sw = self.root.winfo_screenwidth()
            new_w = min(sw - 40, cur_w + self._saved_log_width)
            new_x = min(cur_x, max(0, sw - new_w - 20))
            self.root.minsize(780, 585)
            self.root.geometry(f"{new_w}x{cur_h}+{new_x}+{cur_y}")

    def _card(self, parent, builder):
        f = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        f.pack(fill="x", pady=3)
        inner = tk.Frame(f, bg=CARD, padx=12, pady=8)
        inner.pack(fill="x")
        builder(inner)

    def _build_controls(self, parent):
        cf = tk.Frame(parent, bg=BG, pady=4)
        cf.pack(fill="x")

        # 1행: 다운로드 시작 버튼
        self.dl_btn = tk.Button(
            cf, text="⬇  다운로드 시작", font=F_BTN,
            bg=ACCENT, fg=TEXT, activebackground=ACCENT2, activeforeground=TEXT,
            relief="flat", cursor="hand2", pady=8, bd=0,
            command=self._start_download)
        self.dl_btn.pack(fill="x")

        self.upgrade_btn = tk.Button(
            cf, text="🔄  라이브러리 자가 업그레이드", font=F_BTN,
            bg=CARD2, fg=ACCENT3, activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", pady=5, bd=0,
            command=self._start_self_upgrade)
        self.upgrade_btn.pack(fill="x", pady=(4, 0))

        # 2행: 일시중지 / 취소 / 폴더열기
        row2 = tk.Frame(cf, bg=BG, pady=3)
        row2.pack(fill="x")
        self.pause_btn = tk.Button(
            row2, text="⏸  일시 중지", font=F_BTN,
            bg=CARD2, fg=TEXT2, activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", pady=6, bd=0,
            state="disabled", command=self._toggle_pause)
        self.pause_btn.pack(side="left", fill="x", expand=True, padx=(0,3))

        self.cancel_btn = tk.Button(
            row2, text="✕  취소", font=F_BTN,
            bg=CARD2, fg=TEXT2, activebackground=RED, activeforeground=TEXT,
            relief="flat", cursor="hand2", pady=6, bd=0,
            state="disabled", command=self._cancel_download)
        self.cancel_btn.pack(side="left", fill="x", expand=True, padx=(3,3))

        self.open_btn = tk.Button(
            row2, text="📂  폴더 열기", font=F_BTN,
            bg=CARD2, fg=TEXT2, activebackground=CARD, activeforeground=GREEN,
            relief="flat", cursor="hand2", pady=6, bd=0,
            state="disabled", command=self._open_folder)
        self.open_btn.pack(side="left", fill="x", expand=True, padx=(3,0))

        # 진행바
        pf = tk.Frame(parent, bg=BG, pady=2)
        pf.pack(fill="x")
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Y.Horizontal.TProgressbar",
                        troughcolor=CARD, background=ACCENT,
                        darkcolor=ACCENT, lightcolor=ACCENT2, bordercolor=CARD)
        self.progress = ttk.Progressbar(pf, mode="determinate", maximum=100,
                                        style="Y.Horizontal.TProgressbar")
        self.progress.pack(fill="x")
        self.pct_label = tk.Label(parent, text="", font=F_STATUS, bg=BG, fg=TEXT2)
        self.pct_label.pack()

    def _ui_url(self, f):
        hdr = tk.Frame(f, bg=CARD)
        hdr.pack(fill="x")
        tk.Label(hdr, text="YouTube URL", font=F_SMALL, bg=CARD, fg=TEXT2).pack(side="left")
        tk.Label(hdr, text="여러 개는 줄바꿈으로 구분", font=F_TINY, bg=CARD, fg=TEXT2).pack(side="right")

        row = tk.Frame(f, bg=CARD)
        row.pack(fill="x", pady=(3,0))
        self.url_entry = tk.Text(
            row, height=3, font=F_LABEL, bg=INPUT, fg=TEXT2,
            insertbackground=TEXT, relief="flat",
            highlightbackground=BORDER, highlightthickness=1, wrap="word")
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0,4))
        self.url_entry.insert("1.0", "https://www.youtube.com/watch?v=...")
        self.url_entry.bind("<FocusIn>", self._ph_clear)
        self.url_entry.bind("<FocusOut>", self._ph_restore)

        tk.Button(row, text="✕", font=F_LABEL, bg=BORDER, fg=TEXT2,
                  activebackground=RED, activeforeground=TEXT,
                  relief="flat", cursor="hand2", padx=6,
                  command=self._clear_url).pack(side="left", fill="y")

        self.info_btn = tk.Button(f, text="🔍  영상 정보 확인", font=F_SMALL,
                  bg=CARD2, fg=TEXT, activebackground=BORDER, activeforeground=TEXT,
                  relief="flat", cursor="hand2", pady=4, padx=8,
                  command=self._fetch_info)
        self.info_btn.pack(anchor="w", pady=(6,0))

        self.info_label = tk.Label(f, text="", font=F_SMALL, bg=CARD,
                                   fg=GREEN, wraplength=440, justify="left")
        self.info_label.pack(anchor="w", pady=(4,0))

    def _ui_settings(self, f):
        tk.Label(f, text="다운로드 설정", font=F_SMALL, bg=CARD, fg=TEXT2).pack(anchor="w", pady=(0,6))
        row = tk.Frame(f, bg=CARD)
        row.pack(fill="x")

        fmt_f = tk.LabelFrame(row, text=" 포맷 ", font=F_SMALL,
                              bg=CARD, fg=TEXT2, bd=1, relief="solid")
        fmt_f.pack(side="left", fill="x", expand=True, padx=(0,8))
        for fmt in ["mp4","mp3","webm","mkv"]:
            tk.Radiobutton(fmt_f, text=fmt.upper(), variable=self.format_var,
                           value=fmt, font=F_SMALL, bg=CARD, fg=TEXT,
                           selectcolor=ACCENT, activebackground=CARD,
                           activeforeground=ACCENT3, cursor="hand2",
                           command=self._on_fmt).pack(side="left", padx=4, pady=4)

        qual_f = tk.LabelFrame(row, text=" 화질 ", font=F_SMALL,
                               bg=CARD, fg=TEXT2, bd=1, relief="solid")
        qual_f.pack(side="left", fill="x", expand=True)
        style = ttk.Style()
        style.configure("TCombobox", fieldbackground=INPUT,
                        background=INPUT, foreground=TEXT,
                        selectbackground=ACCENT, selectforeground=TEXT)
        self.qual_menu = ttk.Combobox(qual_f, textvariable=self.quality_var,
                                      values=["최고 화질","1080p","720p","480p","360p"],
                                      state="readonly", width=12, font=F_SMALL)
        self.qual_menu.pack(padx=8, pady=6)

    def _ui_path(self, f):
        tk.Label(f, text="저장 경로", font=F_SMALL, bg=CARD, fg=TEXT2).pack(anchor="w")
        row = tk.Frame(f, bg=CARD)
        row.pack(fill="x", pady=(3,0))
        tk.Entry(row, textvariable=self.download_path, font=F_MONO,
                 bg=INPUT, fg=TEXT, insertbackground=TEXT, relief="flat",
                 highlightbackground=BORDER, highlightthickness=1
                 ).pack(side="left", fill="x", expand=True, ipady=6, padx=(0,4))
        tk.Button(row, text="📁  찾아보기", font=F_SMALL, bg=CARD2, fg=TEXT,
                  activebackground=BORDER, activeforeground=TEXT,
                  relief="flat", cursor="hand2", padx=8, pady=6,
                  command=self._browse).pack(side="left")

    def _ui_log(self, f):
        hdr = tk.Frame(f, bg=CARD)
        hdr.pack(fill="x")
        tk.Label(hdr, text="로그", font=F_SMALL, bg=CARD, fg=TEXT2).pack(side="left")
        tk.Button(hdr, text="지우기", font=F_TINY, bg=CARD, fg=TEXT2,
                  activebackground=CARD, activeforeground=TEXT,
                  relief="flat", cursor="hand2",
                  command=self._clear_log).pack(side="right")
        lf = tk.Frame(f, bg=INPUT, highlightbackground=BORDER, highlightthickness=1)
        lf.pack(fill="both", expand=True, pady=(4,0))
        sb = tk.Scrollbar(lf, bg=BORDER, troughcolor=CARD)
        sb.pack(side="right", fill="y")
        self.log_box = tk.Text(lf, width=32, height=12, font=F_MONO, bg=INPUT, fg="#b0b0c0",
                               relief="flat", yscrollcommand=sb.set,
                               state="disabled", wrap="word", padx=6, pady=6)
        self.log_box.pack(fill="both", expand=True)
        sb.config(command=self.log_box.yview)
        self.log_box.tag_configure("ok",   foreground=GREEN)
        self.log_box.tag_configure("err",  foreground=RED2)
        self.log_box.tag_configure("warn", foreground=AMBER)
        self.log_box.tag_configure("info", foreground="#98a0b8")

    # ── 이벤트 ──────────────────────────────────
    def _ph_clear(self, e):
        if self.url_entry.get("1.0", "end-1c").strip() == "https://www.youtube.com/watch?v=...":
            self.url_entry.delete("1.0", "end"); self.url_entry.config(fg=TEXT)

    def _ph_restore(self, e):
        if not self.url_entry.get("1.0", "end-1c").strip():
            self.url_entry.insert("1.0", "https://www.youtube.com/watch?v=...")
            self.url_entry.config(fg=TEXT2)

    def _clear_url(self):
        self.url_entry.delete("1.0", "end"); self.info_label.config(text="")

    def _browse(self):
        p = filedialog.askdirectory(initialdir=self.download_path.get())
        if p: self.download_path.set(p)

    def _clear_log(self):
        self.log_box.config(state="normal")
        self.log_box.delete(1.0,"end")
        self.log_box.config(state="disabled")

    def _on_fmt(self):
        if self.format_var.get() == "mp3":
            self.qual_menu.set("오디오만"); self.qual_menu.config(state="disabled")
        else:
            if self.qual_menu.get() == "오디오만": self.qual_menu.set("최고 화질")
            self.qual_menu.config(state="readonly")

    def _log(self, msg, tag="info"):
        def _do():
            self.log_box.config(state="normal")
            self.log_box.insert("end", msg+"\n", tag)
            self.log_box.see("end")
            self.log_box.config(state="disabled")
        self.root.after(0, _do)

    def _set_progress(self, pct, text=""):
        def _do():
            self.progress["value"] = pct
            self.pct_label.config(text=text)
        self.root.after(0, _do)

    def _get_url(self):
        url = self.url_entry.get("1.0", "end-1c").strip()
        return "" if url == "https://www.youtube.com/watch?v=..." else url

    def _open_folder(self):
        p = self._last_save_path
        if p and os.path.isdir(p):
            os.startfile(p)

    # ── 일시중지/취소 ────────────────────────────
    def _toggle_pause(self):
        if not self.is_running: return
        if self.is_paused:
            self._pause_event.set()
            self.is_paused = False
            self.pause_btn.config(text="⏸  일시 중지", fg=TEXT2)
            self._log("▶ 다운로드 재개", "warn")
            self._set_progress(self.progress["value"], "다운로드 중...")
        else:
            self._pause_event.clear()
            self.is_paused = True
            self.pause_btn.config(text="▶  재개", fg=AMBER)
            self._log("⏸ 일시 중지됨", "warn")
            self._set_progress(self.progress["value"], "일시 중지")

    def _cancel_download(self):
        if not self.is_running: return
        self._cancel_event.set()
        self._pause_event.set()  # 일시중지 해제해서 훅이 실행되도록
        self._log("✕ 취소 요청됨...", "err")
        self.cancel_btn.config(state="disabled")

    def _set_dl_controls(self, running: bool):
        def _do():
            if running:
                self.dl_btn.config(text="⏳ 다운로드 중...", state="disabled", bg="#2a2a35")
                self.pause_btn.config(state="normal", fg=TEXT2)
                self.cancel_btn.config(state="normal", fg=RED2)
                self.open_btn.config(state="disabled", fg=TEXT2)
            else:
                self.dl_btn.config(text="⬇  다운로드 시작", state="normal", bg=ACCENT)
                self.pause_btn.config(state="disabled", text="⏸  일시 중지", fg=TEXT2)
                self.cancel_btn.config(state="disabled", fg=TEXT2)
        self.root.after(0, _do)

    # ── 영상 정보 ────────────────────────────────
    def _fetch_info(self):
        if yt_dlp is None:
            self.info_label.config(text="⏳ 모듈을 로딩 중입니다. 잠시 후 다시 시도해주세요.", fg=AMBER)
            return
        url = self._get_url()
        if not url:
            messagebox.showwarning("URL 필요","YouTube URL을 먼저 입력해주세요."); return
        self.info_btn.config(state="disabled")
        self.info_label.config(text="⏳ 정보 불러오는 중...", fg=AMBER)

        def worker():
            try:
                with yt_dlp.YoutubeDL(_make_opts({})) as ydl:
                    info = ydl.extract_info(url, download=False)
                
                # 한글 깨짐 (NFD 분해 현상) 방지를 위해 NFC 정규화 적용
                title = unicodedata.normalize('NFC', info.get("title") or "알 수 없음")
                uploader = unicodedata.normalize('NFC', info.get("uploader") or "알 수 없음")
                
                duration = int(info.get("duration", 0) or 0)
                m, s = divmod(duration, 60)
                text = f"✅ {title}\n채널: {uploader}  |  길이: {m}분 {s}초"
                self.root.after(0, lambda t=text: self.info_label.config(text=t, fg=GREEN))
            except Exception as ex:
                err = str(ex)
                self.root.after(0, lambda e=err: self.info_label.config(text=f"❌ {e}", fg=RED2))
                self._log(f"정보 오류: {err}", "err")
            finally:
                self.root.after(0, lambda: self.info_btn.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()

    def _start_self_upgrade(self):
        if self.is_running:
            messagebox.showwarning("작업 중", "다운로드 중에는 업그레이드할 수 없습니다.")
            return
        if is_frozen():
            messagebox.showinfo("안내", "EXE 실행 환경에서는 앱 업데이트를 통해 라이브러리가 함께 갱신됩니다.")
            return

        self.upgrade_btn.config(state="disabled")
        self.info_label.config(text="⏳ 라이브러리 업그레이드 중...", fg=AMBER)
        self._log("🔄 yt-dlp / imageio-ffmpeg 업그레이드 시작...", "info")

        def worker():
            global yt_dlp, FFMPEG_EXE
            try:
                _silent_install("--upgrade", "yt-dlp", "imageio-ffmpeg")
                for mod_name in list(sys.modules):
                    if mod_name == "yt_dlp" or mod_name.startswith("yt_dlp.") or mod_name == "imageio_ffmpeg" or mod_name.startswith("imageio_ffmpeg."):
                        sys.modules.pop(mod_name, None)
                import yt_dlp as yt
                yt_dlp = yt
                import imageio_ffmpeg as iio
                FFMPEG_EXE = iio.get_ffmpeg_exe()
                ver = getattr(yt_dlp, "version", None)
                ver_str = getattr(ver, "__version__", "") if ver else ""
                msg = f"업그레이드 완료! (yt-dlp {ver_str})" if ver_str else "업그레이드 완료!"
                self._log(f"✅ {msg}", "ok")
                self.root.after(0, lambda m=msg: self.info_label.config(text=f"✅ {m}", fg=GREEN))
                self.root.after(0, lambda m=msg: messagebox.showinfo("완료", m))
            except Exception as e:
                err_msg = str(e)
                self._log(f"❌ 라이브러리 업그레이드 실패: {err_msg}", "err")
                self.root.after(0, lambda: self.info_label.config(text="❌ 업그레이드 실패", fg=RED))
                self.root.after(0, lambda m=err_msg: messagebox.showerror("오류", f"업그레이드 실패:\n{m}"))
            finally:
                self.root.after(0, lambda: self.upgrade_btn.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()

    # ── 다운로드 시작 ────────────────────────────
    def _start_download(self):
        if self.is_running: return
        url = self._get_url()
        if not url:
            messagebox.showwarning("URL 필요","YouTube URL을 먼저 입력해주세요."); return
        save_path = self.download_path.get()
        if not os.path.isdir(save_path):
            messagebox.showerror("경로 오류","저장 경로가 올바르지 않습니다."); return

        urls = [u.strip() for u in re.split(r'[\s,]+', url) if u.strip()]
        self.is_running = True
        self.is_paused  = False
        self._pause_event.set()
        self._cancel_event.clear()
        self._last_save_path = save_path
        self._set_dl_controls(True)
        self._set_progress(0,"준비 중...")
        self._log(f"▶ 시작 ({len(urls)}개): {urls[0]}" + (" 외" if len(urls) > 1 else ""), "warn")
        threading.Thread(target=self._worker, args=(urls, save_path), daemon=True).start()

    def _worker(self, urls, save_path):
        fmt     = self.format_var.get()
        quality = self.quality_var.get()

        def h264_fmt(max_h):
            h = f"[height<={max_h}]" if max_h else ""
            return (f"bestvideo[vcodec^=avc1]{h}+bestaudio[ext=m4a]"
                    f"/bestvideo[vcodec^=avc1]{h}+bestaudio"
                    f"/best[ext=mp4]{h}/best")

        quality_map = {"최고 화질":h264_fmt(None),"1080p":h264_fmt(1080),
                       "720p":h264_fmt(720),"480p":h264_fmt(480),"360p":h264_fmt(360)}

        cancelled = False
        downloaded_files = []

        def hook(d):
            nonlocal cancelled
            # 취소 체크
            if self._cancel_event.is_set():
                cancelled = True
                raise yt_dlp.utils.DownloadCancelled("사용자 취소")
            # 일시중지 대기
            self._pause_event.wait()
            if self._cancel_event.is_set():
                cancelled = True
                raise yt_dlp.utils.DownloadCancelled("사용자 취소")

            if d["status"] == "downloading":
                raw = re.sub(r'\x1b\[[0-9;]*m', '', d.get("_percent_str","0%").strip())
                try: pct = float(raw.replace("%",""))
                except: pct = 0
                speed = d.get("_speed_str","").strip()
                eta   = d.get("_eta_str","").strip()
                self._set_progress(pct, f"{raw}  |  {speed}  |  남은 {eta}")
            elif d["status"] == "finished":
                fn = d.get("filename")
                if fn:
                    downloaded_files.append(fn)
                self._set_progress(98,"후처리 중...")
                self._log("✔ 다운로드 완료, 변환 중...", "ok")

        def pp_hook(d):
            if d["status"] == "finished":
                fp = d.get("info_dict", {}).get("filepath")
                if fp:
                    downloaded_files.append(fp)

        try:
            outtmpl = os.path.join(save_path,"%(title)s.%(ext)s")
            if fmt == "mp3":
                extra = {"format":"bestaudio[ext=m4a]/bestaudio/best","outtmpl":outtmpl,
                         "progress_hooks":[hook],
                         "postprocessors":[{"key":"FFmpegExtractAudio",
                                            "preferredcodec":"mp3","preferredquality":"192"}]}
            elif fmt in ("webm","mkv"):
                extra = {"format":"bestvideo+bestaudio/best","outtmpl":outtmpl,
                         "progress_hooks":[hook],"merge_output_format":fmt}
            else:
                extra = {"format":quality_map.get(quality, h264_fmt(None)),
                         "outtmpl":outtmpl,"progress_hooks":[hook],
                         "merge_output_format":"mp4",
                         "postprocessor_args":{"ffmpeg":["-c:v","copy","-c:a","copy","-movflags","+faststart"]}}

            opts = _make_opts(extra)
            opts["postprocessor_hooks"] = [pp_hook]
            self._log(f"포맷: {extra['format']}", "info")

            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download(urls)

            if cancelled or self._cancel_event.is_set():
                raise Exception("취소됨")

            # 저장된 파일 이름에 NFC 정규화 적용 (중복 extract_info 호출 없이 처리)
            for final_filename in dict.fromkeys(downloaded_files):
                normalized_filename = unicodedata.normalize('NFC', final_filename)
                if final_filename != normalized_filename and os.path.exists(final_filename):
                    try:
                        os.rename(final_filename, normalized_filename)
                    except OSError:
                        pass

            self._log(f"✅ 완료! 저장: {save_path}", "ok")
            self._set_progress(100,"완료!")
            self.root.after(0, lambda: self.open_btn.config(state="normal", fg=GREEN))
            self.root.after(0, lambda: messagebox.showinfo("완료", f"다운로드 완료!\n저장 위치: {save_path}"))

        except Exception as ex:
            err = str(ex)
            if "취소" in err or "DownloadCancelled" in err or "cancelled" in err.lower():
                self._log("✕ 다운로드 취소됨", "err")
                self._set_progress(0,"취소됨")
            else:
                self._log(f"❌ 오류: {err}", "err")
                self._set_progress(0,"오류 발생")
                self.root.after(0, lambda: messagebox.showerror("오류", f"다운로드 실패:\n{err}"))
        finally:
            self.is_running = False
            self.is_paused  = False
            self._pause_event.set()
            self._set_dl_controls(False)


def on_closing(app, root):
    app._save_config()
    app._cancel_event.set()
    app._pause_event.set()
    root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloaderApp(root)
    root.protocol("WM_DELETE_WINDOW", lambda: on_closing(app, root))
    root.mainloop()
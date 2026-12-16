import colorsys
import math
import sys
import tkinter as tk
import tkinter.font as tkfont

try:
    from PIL import Image, ImageDraw, ImageTk
except ImportError:
    Image = ImageDraw = ImageTk = None

# ── 색상/폰트 (Antigravity / Codex Sleek Dark Theme) ─────────────────
BG      = "#0d0e11"
SURFACE = "#131418"
CARD    = "#16181f"
CARD2   = "#1d2029"
HOVER   = "#262a36"
ACCENT  = "#6d5dfc"
ACCENT2 = "#8b7eff"
ACCENT3 = "#c4b5fd"
RED     = "#f43f5e"
AMBER   = "#f59e0b"
GREEN   = "#10b981"
TEXT    = "#f3f4f6"
TEXT2   = "#9ca3af"
BORDER  = "#23252c"
INPUT   = "#0f1015"

UI_FONT  = "Malgun Gothic"
F_TITLE  = (UI_FONT, 12, "bold")
F_LABEL  = (UI_FONT, 10)
F_SMALL  = (UI_FONT, 9)
F_MONO   = (UI_FONT, 9)
F_BTN    = (UI_FONT, 9, "bold")
F_STATUS = (UI_FONT, 9)
F_TINY   = (UI_FONT, 8)


def create_icon(kind: str, color: str = TEXT, size: int = 16):
    """4x 슈퍼샘플링으로 안티앨리어싱된 깔끔한 벡터 스타일 아이콘 생성."""
    if Image is None:
        return None
    S = size * 4
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    m = 8
    w = 6
    if kind == "paste":
        d.rounded_rectangle([m + 4, m + 8, S - m - 4, S - m], radius=6, outline=color, width=w)
        d.rounded_rectangle([m + 12, m, S - m - 12, m + 12], radius=4, fill=color)
    elif kind == "download":
        cx = S // 2
        d.line([cx, m, cx, S - m - 14], fill=color, width=w)
        d.polygon([(cx - 14, S - m - 22), (cx + 14, S - m - 22), (cx, S - m - 6)], fill=color)
        d.line([m + 4, S - m, S - m - 4, S - m], fill=color, width=w)
    elif kind == "folder":
        d.polygon(
            [(m, m + 8), (m + 20, m + 8), (m + 26, m + 16), (S - m, m + 16), (S - m, S - m - 4), (m, S - m - 4)],
            outline=color,
            width=w,
        )
    elif kind == "upgrade":
        d.arc([m, m, S - m, S - m], start=40, end=315, fill=color, width=w)
        d.polygon([(S - m - 14, m + 2), (S - m + 2, m + 16), (S - m - 18, m + 18)], fill=color)
    elif kind == "log":
        d.rounded_rectangle([m + 4, m, S - m - 4, S - m], radius=6, outline=color, width=w)
        d.line([m + 14, m + 16, S - m - 14, m + 16], fill=color, width=4)
        d.line([m + 14, m + 28, S - m - 14, m + 28], fill=color, width=4)
        d.line([m + 14, m + 40, S - m - 22, m + 40], fill=color, width=4)
    elif kind == "pause":
        d.rounded_rectangle([m + 6, m + 4, m + 18, S - m - 4], radius=3, fill=color)
        d.rounded_rectangle([S - m - 18, m + 4, S - m - 6, S - m - 4], radius=3, fill=color)
    elif kind == "cancel":
        d.line([m + 6, m + 6, S - m - 6, S - m - 6], fill=color, width=w)
        d.line([S - m - 6, m + 6, m + 6, S - m - 6], fill=color, width=w)
    elif kind == "video":
        d.rounded_rectangle([m, m + 6, S - m, S - m - 6], radius=6, outline=color, width=w)
        d.polygon([(m + 20, m + 16), (m + 20, S - m - 16), (S - m - 16, S // 2)], fill=color)
    elif kind == "list":
        d.line([m + 4, m + 12, S - m - 4, m + 12], fill=color, width=w)
        d.line([m + 4, S // 2, S - m - 4, S // 2], fill=color, width=w)
        d.line([m + 4, S - m - 12, S - m - 4, S - m - 12], fill=color, width=w)
    elif kind == "search":
        r = S * 0.27
        cx, cy = S * 0.43, S * 0.43
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=w)
        d.line([cx + r * 0.72, cy + r * 0.72, S - m - 2, S - m - 2], fill=color, width=w)
    elif kind == "settings":
        cx, cy = S / 2, S / 2
        r_out, r_in = S * 0.40, S * 0.27
        for i in range(8):
            ang = math.radians(i * 45)
            x1 = cx + (r_out + 4) * math.cos(ang)
            y1 = cy + (r_out + 4) * math.sin(ang)
            x2 = cx + (r_in - 2) * math.cos(ang)
            y2 = cy + (r_in - 2) * math.sin(ang)
            d.line([x2, y2, x1, y1], fill=color, width=8)
        d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=color, width=7)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=color)
    img = img.resize((size, size), Image.LANCZOS)
    return ImageTk.PhotoImage(img)


class PillButton(tk.Canvas):
    """Anti-aliased rounded pill button with fluid 12-language text sizing."""

    def __init__(
        self,
        master,
        text: str = "",
        image=None,
        command=None,
        bg: str = CARD2,
        hover_bg: str = HOVER,
        fg: str = TEXT,
        border: str = "",
        font=F_SMALL,
        padx: int = 12,
        pady: int = 6,
        radius: int = 999,
        parent_bg: str = None,
        **kwargs,
    ):
        p_bg = parent_bg or master.cget("bg")
        super().__init__(master, bg=p_bg, highlightthickness=0, bd=0, cursor="hand2", **kwargs)
        self._text = text
        self._image = image
        self._command = command
        self._bg_color = bg
        self._hover_bg = hover_bg
        self._fg_color = fg
        self._border_color = border
        self._font = font
        self._padx = padx
        self._pady = pady
        self._radius = radius
        self._state = "normal"
        self._hovered = False
        self._bg_photo = None

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self._redraw()

    def _measure(self):
        f = tkfont.Font(font=self._font)
        tw = f.measure(self._text) if self._text else 0
        th = f.metrics("linespace")
        iw = self._image.width() if self._image else 0
        ih = self._image.height() if self._image else 0
        gap = 6 if (self._text and self._image) else 0
        w = max(28, tw + iw + gap + self._padx * 2)
        h = max(26, max(th, ih) + self._pady * 2)
        return int(w), int(h), iw, gap

    def _redraw(self):
        self.delete("all")
        w, h, iw, gap = self._measure()
        super().configure(width=w, height=h)

        fill = self._hover_bg if (self._hovered and self._state != "disabled") else self._bg_color
        r = min(self._radius, h // 2)

        if Image is not None:
            S = 2
            img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            outline = self._border_color if self._border_color else None
            d.rounded_rectangle(
                [1, 1, w * S - 2, h * S - 2],
                radius=r * S,
                fill=fill,
                outline=outline,
                width=2 if outline else 0,
            )
            img = img.resize((w, h), Image.LANCZOS)
            self._bg_photo = ImageTk.PhotoImage(img)
            self.create_image(0, 0, image=self._bg_photo, anchor="nw")
        else:
            self.create_rectangle(0, 0, w, h, fill=fill, outline=self._border_color or fill)

        cy = h // 2
        if self._image and self._text:
            f = tkfont.Font(font=self._font)
            tw = f.measure(self._text)
            total_w = iw + gap + tw
            start_x = (w - total_w) // 2
            self.create_image(start_x + iw // 2, cy, image=self._image, anchor="center")
            self.create_text(start_x + iw + gap, cy, text=self._text, fill=self._fg_color, font=self._font, anchor="w")
        elif self._image:
            self.create_image(w // 2, cy, image=self._image, anchor="center")
        elif self._text:
            self.create_text(w // 2, cy, text=self._text, fill=self._fg_color, font=self._font, anchor="center")

    def _on_enter(self, _e=None):
        if self._state != "disabled":
            self._hovered = True
            self._redraw()

    def _on_leave(self, _e=None):
        self._hovered = False
        self._redraw()

    def _on_click(self, _e=None):
        if self._state != "disabled" and self._command:
            self._command()

    def cget(self, key):
        if key == "state":
            return self._state
        return super().cget(key)

    def __getitem__(self, key):
        return self.cget(key)

    def configure(self, cnf=None, **kw):
        if isinstance(cnf, dict):
            kw.update(cnf)
        redraw = False
        if "text" in kw:
            self._text = kw.pop("text")
            redraw = True
        if "image" in kw:
            self._image = kw.pop("image")
            redraw = True
        if "command" in kw:
            self._command = kw.pop("command")
        if "bg" in kw:
            self._bg_color = kw.pop("bg")
            redraw = True
        if "hover_bg" in kw:
            self._hover_bg = kw.pop("hover_bg")
            redraw = True
        if "fg" in kw:
            self._fg_color = kw.pop("fg")
            redraw = True
        if "border" in kw:
            self._border_color = kw.pop("border")
            redraw = True
        if "state" in kw:
            self._state = kw.pop("state")
            super().configure(cursor="arrow" if self._state == "disabled" else "hand2")
            redraw = True
        if "parent_bg" in kw:
            super().configure(bg=kw.pop("parent_bg"))
        if kw:
            super().configure(**kw)
        if redraw:
            self._redraw()

    config = configure


class PillDropdown(PillButton):
    """Rounded pill dropdown using PillButton + tk.Menu."""

    def __init__(
        self,
        master,
        textvariable: tk.StringVar,
        values: list,
        command=None,
        font=F_SMALL,
        bg: str = CARD2,
        hover_bg: str = HOVER,
        fg: str = TEXT,
        border: str = BORDER,
        padx: int = 12,
        pady: int = 5,
        **kwargs,
    ):
        self._var = textvariable
        self._values = list(values)
        self._on_select = command
        super().__init__(
            master,
            text=f"{self._var.get()}  ▾",
            command=self._open_menu,
            bg=bg,
            hover_bg=hover_bg,
            fg=fg,
            border=border,
            font=font,
            padx=padx,
            pady=pady,
            **kwargs,
        )
        self._var.trace_add("write", lambda *_: self.config(text=f"{self._var.get()}  ▾"))

    def _open_menu(self):
        pop = tk.Toplevel(self)
        pop.overrideredirect(True)
        pop.configure(bg=CARD2)
        wrap = tk.Frame(pop, bg=CARD2, highlightbackground=BORDER, highlightthickness=1, padx=4, pady=4)
        wrap.pack(fill="both", expand=True)

        def _pick(val):
            pop.destroy()
            self._var.set(val)
            if self._on_select:
                self._on_select()

        for v in self._values:
            lbl = tk.Label(
                wrap, text=str(v), font=self._font, bg=CARD2, fg=TEXT,
                anchor="w", padx=12, pady=5, cursor="hand2"
            )
            lbl.pack(fill="x")
            lbl.bind("<Enter>", lambda _e, w=lbl: w.config(bg=ACCENT, fg="#ffffff"))
            lbl.bind("<Leave>", lambda _e, w=lbl: w.config(bg=CARD2, fg=TEXT))
            lbl.bind("<Button-1>", lambda _e, val=v: _pick(val))

        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 4
        pop.geometry(f"+{x}+{y}")
        apply_rounded_window(pop, caption_hex=CARD2, text_hex=TEXT)
        pop.focus_set()
        pop.bind("<FocusOut>", lambda _e: pop.destroy() if pop.winfo_exists() else None)
        pop.bind("<Escape>", lambda _e: pop.destroy() if pop.winfo_exists() else None)

    def set_values(self, values: list):
        self._values = list(values)


class RoundedColorPicker(tk.Toplevel):
    """Sleek HSV rounded color picker popup."""

    def __init__(self, master, initial_hex: str = ACCENT, on_pick=None):
        super().__init__(master)
        self.overrideredirect(True)
        self.configure(bg=CARD)
        self._on_pick = on_pick
        self._h, self._s, self._v = self._hex_to_hsv(initial_hex)

        W, H = 228, 196
        wrap = tk.Frame(self, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=8, pady=8)
        wrap.pack(fill="both", expand=True)

        self._sv_w, self._sv_h = 210, 146
        self._sv_canvas = tk.Canvas(wrap, width=self._sv_w, height=self._sv_h, bg=CARD, highlightthickness=0, cursor="crosshair")
        self._sv_canvas.pack(pady=(0, 8))
        self._sv_canvas.bind("<Button-1>", self._on_sv)
        self._sv_canvas.bind("<B1-Motion>", self._on_sv)
        self._sv_canvas.bind("<ButtonRelease-1>", self._on_release)

        self._hue_w, self._hue_h = 210, 20
        self._hue_canvas = tk.Canvas(wrap, width=self._hue_w, height=self._hue_h, bg=CARD, highlightthickness=0, cursor="hand2")
        self._hue_canvas.pack()
        self._hue_canvas.bind("<Button-1>", self._on_hue)
        self._hue_canvas.bind("<B1-Motion>", self._on_hue)
        self._hue_canvas.bind("<ButtonRelease-1>", self._on_release)

        self._draw_hue()
        self._draw_sv()

        self.update_idletasks()
        apply_rounded_window(self, caption_hex=CARD, text_hex=TEXT)
        self.focus_set()
        self.bind("<FocusOut>", lambda _e: self.destroy() if self.winfo_exists() else None)
        self.bind("<Escape>", lambda _e: self.destroy() if self.winfo_exists() else None)

    @staticmethod
    def _hex_to_hsv(hx: str):
        c = (hx or "").lstrip("#")
        if len(c) != 6:
            return 0.72, 0.75, 0.95
        r, g, b = int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0
        return colorsys.rgb_to_hsv(r, g, b)

    def _current_hex(self) -> str:
        r, g, b = colorsys.hsv_to_rgb(self._h, self._s, self._v)
        return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"

    def _draw_hue(self):
        if Image is None:
            return
        img = Image.new("RGB", (self._hue_w, self._hue_h))
        px = img.load()
        for x in range(self._hue_w):
            r, g, b = colorsys.hsv_to_rgb(x / max(1, self._hue_w - 1), 1.0, 1.0)
            col = (int(r * 255), int(g * 255), int(b * 255))
            for y in range(self._hue_h):
                px[x, y] = col
        self._hue_photo = ImageTk.PhotoImage(img)
        self._hue_canvas.delete("all")
        self._hue_canvas.create_image(0, 0, image=self._hue_photo, anchor="nw")
        kx = int(self._h * (self._hue_w - 1))
        self._hue_canvas.create_oval(kx - 7, 3, kx + 7, self._hue_h - 3, outline="#ffffff", width=2)

    def _draw_sv(self):
        if Image is None:
            return
        img = Image.new("RGB", (self._sv_w, self._sv_h))
        px = img.load()
        for y in range(self._sv_h):
            v = 1.0 - y / max(1, self._sv_h - 1)
            for x in range(self._sv_w):
                s = x / max(1, self._sv_w - 1)
                r, g, b = colorsys.hsv_to_rgb(self._h, s, v)
                px[x, y] = (int(r * 255), int(g * 255), int(b * 255))
        self._sv_photo = ImageTk.PhotoImage(img)
        self._sv_canvas.delete("all")
        self._sv_canvas.create_image(0, 0, image=self._sv_photo, anchor="nw")
        kx = int(self._s * (self._sv_w - 1))
        ky = int((1.0 - self._v) * (self._sv_h - 1))
        self._sv_canvas.create_oval(kx - 6, ky - 6, kx + 6, ky + 6, outline="#ffffff", width=2)

    def _on_hue(self, e):
        self._h = max(0.0, min(1.0, e.x / max(1, self._hue_w - 1)))
        self._draw_hue()
        self._draw_sv()

    def _on_sv(self, e):
        self._s = max(0.0, min(1.0, e.x / max(1, self._sv_w - 1)))
        self._v = max(0.0, min(1.0, 1.0 - e.y / max(1, self._sv_h - 1)))
        self._draw_sv()

    def _on_release(self, _e=None):
        if self._on_pick:
            self._on_pick(self._current_hex())


def apply_rounded_window(win, caption_hex: str = SURFACE, text_hex: str = TEXT, dark_mode: bool = True):
    """Apply Windows 11 native rounded corners and dark/light titlebar (DWM)."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
        dwm = ctypes.windll.dwmapi

        # 1. Rounded corners (DWMWA_WINDOW_CORNER_PREFERENCE = 33, DWMWCP_ROUND = 2)
        dwm.DwmSetWindowAttribute(
            hwnd, 33, ctypes.byref(ctypes.c_int(2)), ctypes.sizeof(ctypes.c_int)
        )
        # 2. Dark/Light mode titlebar (DWMWA_USE_IMMERSIVE_DARK_MODE = 20)
        dwm.DwmSetWindowAttribute(
            hwnd, 20, ctypes.byref(ctypes.c_int(1 if dark_mode else 0)), ctypes.sizeof(ctypes.c_int)
        )
        # 3. Custom caption & text color (DWMWA_CAPTION_COLOR = 35, DWMWA_TEXT_COLOR = 36)
        def _to_colorref(hex_c: str) -> int:
            c = hex_c.lstrip("#")
            r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
            return (b << 16) | (g << 8) | r

        dwm.DwmSetWindowAttribute(
            hwnd, 35, ctypes.byref(ctypes.c_int(_to_colorref(caption_hex))), ctypes.sizeof(ctypes.c_int)
        )
        dwm.DwmSetWindowAttribute(
            hwnd, 36, ctypes.byref(ctypes.c_int(_to_colorref(text_hex))), ctypes.sizeof(ctypes.c_int)
        )
        # 4. Keep frameless window visible in Alt+Tab, Taskbar, and enable smooth DWM minimize animation
        GWL_STYLE = -16
        WS_MINIMIZEBOX = 0x00020000
        WS_SYSMENU = 0x00080000
        WS_CLIPCHILDREN = 0x02000000
        style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_STYLE)
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_STYLE, style | WS_MINIMIZEBOX | WS_SYSMENU | WS_CLIPCHILDREN)

        GWL_EXSTYLE = -20
        WS_EX_APPWINDOW = 0x00040000
        WS_EX_TOOLWINDOW = 0x00000080
        ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        new_style = (ex_style & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
        if new_style != ex_style:
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, new_style)
            win.withdraw()
            win.after(10, win.deiconify)
    except Exception:
        pass

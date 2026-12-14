import math

try:
    from PIL import Image, ImageDraw, ImageTk
except ImportError:
    Image = ImageDraw = ImageTk = None

# ── 색상/폰트 (Modern Dark Theme) ─────────────────
BG      = "#0b0c10"
SURFACE = "#12131a"
CARD    = "#181a24"
CARD2   = "#212432"
HOVER   = "#2a2e40"
ACCENT  = "#7c3aed"
ACCENT2 = "#8b5cf6"
ACCENT3 = "#c4b5fd"
RED     = "#ef4444"
AMBER   = "#f59e0b"
GREEN   = "#10b981"
TEXT    = "#f3f4f6"
TEXT2   = "#9ca3af"
BORDER  = "#272a3a"
INPUT   = "#101118"

UI_FONT  = "Malgun Gothic"
F_TITLE  = (UI_FONT, 13, "bold")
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

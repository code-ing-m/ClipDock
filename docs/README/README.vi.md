<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**Ứng dụng Windows gọn nhẹ, nhanh chóng để tải video YouTube dưới dạng MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · **🇻🇳 Tiếng Việt** · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ Tính năng nổi bật

| Tính năng | Mô tả |
| :--- | :--- |
| ⚡ **Dán một chạm** | Tải ngay từ khay nhớ tạm bằng nút **`Dán liên kết`** hoặc **`Ctrl+V`** (hỗ trợ nhiều URL) |
| 🎬 **Chuyển đổi Video / Âm thanh** | Xuất sang **MP4, MKV, WEBM** hoặc trích xuất âm thanh **MP3 (192kbps)** |
| 🎞️ **Tùy chọn chất lượng** | Chọn giữa Chất lượng tốt nhất / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **Hàng đợi & Hình thu nhỏ** | Hiển thị hình thu nhỏ, tiến trình trực tiếp, trạng thái và tab lọc `Tất cả / Video / Âm thanh` |
| 🔄 **Thử lại & Xóa** | Thử lại từng mục lỗi, chỉ xóa khỏi danh sách hoặc xóa kèm tệp trên máy |
| 📜 **Nhật ký trực tiếp** | Bảng nhật ký có thể thu gọn/mở rộng ở bên phải |
| 🔔 **Tự động cập nhật** | Tự động thông báo khi khởi động nếu có phiên bản mới |

---

## 📦 Cài đặt

### 1. Trình cài đặt (Khuyên dùng)
1. Tải xuống **`ClipDock_Setup.exe`** mới nhất tại [Releases](https://github.com/code-ing-m/ClipDock/releases).
2. Chạy trình hướng dẫn để hoàn tất cài đặt.

> [!TIP]
> - **Tích hợp sẵn `ffmpeg`**: Ghép video 1080p+, chuyển đổi MP3 và nhúng hình thu nhỏ hoạt động ngay mà không cần cài thêm phần mềm.
> - **Thư mục mặc định**: Thư mục `Videos\ClipDock` được tạo tự động để lưu tệp tải về.

### 2. Bản Portable (Không cần cài đặt)
1. Tải xuống **`ClipDock.zip`** tại [Releases](https://github.com/code-ing-m/ClipDock/releases) và giải nén vào thư mục bất kỳ.
2. Chạy **`ClipDock.exe`**.

---

## ▶ Cách sử dụng

1. Sao chép liên kết **video**, **danh sách phát** hoặc **kênh** YouTube.
2. Nhấn **`Ctrl+V`** trong ứng dụng hoặc nhấp vào nút **`Dán liên kết`** ở phía trên.

> [!NOTE]
> - **Nhập nhiều liên kết**: Để tải nhiều liên kết cùng lúc, nhấp **`Nhập thủ công`** và nhập mỗi URL trên một dòng.
> - **Phát hiện khay nhớ tạm thông minh**: Khi bạn sao chép liên kết và mở cửa sổ ứng dụng, một **biểu ngữ phát hiện liên kết** sẽ tự động xuất hiện ở trên cùng.

---

## ⚠️ Lưu ý

- **Bản quyền**: Vui lòng chỉ sử dụng cho mục đích lưu trữ cá nhân và xem ngoại tuyến.
- **Video giới hạn độ tuổi**: Đối với video yêu cầu đăng nhập, ClipDock tự động thử sử dụng cookie từ trình duyệt **Edge** hoặc **Chrome** đã đăng nhập của bạn.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [Đóng góp (Contributing)](CONTRIBUTING.en.md)

</div>


---

## Ảnh chụp màn hình

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ & Khắc phục sự cố

- Nếu thiếu FFmpeg, hãy dùng ClipDock_Setup.exe hoặc đặt fmpeg.exe cạnh ClipDock.exe. Cập nhật lỗi sẽ tự động khôi phục từ bản sao lưu .bak.


---

## 🛠️ Hướng dẫn cho Nhà phát triển / Chuyên gia (Build & Run from Source)

### 1. Yêu cầu chuẩn bị (Prerequisites)
- **Python 3.11+** (khuyến nghị Windows)
- **Cài đặt thư viện phụ thuộc**:
  ```powershell
  pip install -r requirements.txt
  ```
- **Tùy chọn (xử lý thử thách JS của YouTube)**: `packaging/deno.exe` (hoặc cài `deno` trong `PATH` hệ thống)
- **Tùy chọn (khi build trình cài đặt Windows)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. Chạy & kiểm thử từ mã nguồn
```powershell
# Chạy ứng dụng
python main.py

# Chạy unit test
pytest -v
```

### 3. Tự build (EXE / Installer)
```powershell
# File thực thi đơn (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# Build dạng thư mục (cho Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Build trình cài đặt Windows (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. Cấu trúc thư mục & tệp chính
```text
YT_DN/
├── main.py                  # Điểm vào ứng dụng (khóa đơn phiên bản, khởi chạy)
├── requirements.txt         # Danh sách phụ thuộc chạy, build và test
├── assets/                  # Biểu tượng ứng dụng (icon.png, icon.ico) và tài nguyên
├── src/clipdock/
│   ├── core/                # Nhân tải xuống (yt-dlp), hàng đợi/lịch sử, cấu hình, cập nhật
│   ├── i18n/                # Tài nguyên đa ngôn ngữ / bản dịch
│   └── ui/                  # Giao diện CustomTkinter, khay hệ thống và WebView
├── packaging/
│   ├── ClipDock.spec        # Cấu hình build PyInstaller (onefile / onedir)
│   ├── installer.iss        # Kịch bản trình cài đặt Inno Setup
│   └── build.bat / release.ps1  # Script hỗ trợ build và phát hành cục bộ
├── tests/                   # Unit test pytest (downloader, queue, security, updater, v.v.)
└── .github/workflows/       # GitHub Actions CI (ci.yml) và phát hành tự động (release.yml)
```

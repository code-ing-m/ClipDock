<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**A clean, fast Windows desktop app for downloading YouTube videos in MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · **🇺🇸 English** · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ Key Features

| Feature | Description |
| :--- | :--- |
| ⚡ **One-Click Paste** | Download immediately from your clipboard using **`Paste Link`** or **`Ctrl+V`** (supports multiple URLs) |
| 🎬 **Video / Audio Conversion** | Export to **MP4, MKV, WEBM**, or extract **MP3 (192kbps)** audio |
| 🎞️ **Quality Selection** | Choose between Best quality / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **Download Queue & Thumbnails** | Thumbnails, live progress, status indicators, and `All / Video / Audio` filter tabs |
| 🔄 **Retry & Delete** | Retry failed items individually, remove from list only, or delete including local files |
| 📜 **Live Execution Log** | Collapsible right-hand log panel for clean progress monitoring |
| 🔔 **Auto Update** | Automatically notifies you on launch when a new version is available |

---

## 📦 Installation

### 1. Installer (Recommended)
1. Download the latest **`ClipDock_Setup.exe`** from [Releases](https://github.com/code-ing-m/ClipDock/releases).
2. Run the setup wizard to complete installation.

> [!TIP]
> - **Bundled `ffmpeg`**: 1080p+ video merging, MP3 conversion, and thumbnail embedding work out of the box with no extra setup.
> - **Default Folder**: A download folder is automatically created at `Videos\ClipDock`.

### 2. Portable (No Installation)
1. Download **`ClipDock.zip`** from [Releases](https://github.com/code-ing-m/ClipDock/releases) and extract it to any folder.
2. Run **`ClipDock.exe`**.

---

## ▶ How to Use

1. Copy a YouTube **video**, **playlist**, or **channel** link.
2. Press **`Ctrl+V`** in the app or click the **`Paste Link`** button at the top.

> [!NOTE]
> - **Batch Input**: To download multiple links at once, click **`Manual Input`** and enter each URL on a new line.
> - **Smart Clipboard Banner**: When you copy a link and focus the app window, a **detected clipboard link banner** appears at the top automatically.

---

## ⚠️ Notes

- **Copyright**: Please use only for personal archiving and offline viewing.
- **Age-Restricted Videos**: For videos requiring sign-in, ClipDock automatically attempts to use cookies from your signed-in **Edge** or **Chrome** browser.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [Contributing](CONTRIBUTING.en.md)

</div>


---

## Screenshots

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ & Troubleshooting

- If FFmpeg is missing, use ClipDock_Setup.exe or place fmpeg.exe next to ClipDock.exe. Failed updates automatically roll back using .bak backups.


---

## 🛠️ Developer / Advanced Guide (Build & Run from Source)

### 1. Prerequisites
- **Python 3.11+** (Windows recommended)
- **Install dependencies**:
  ```powershell
  pip install -r requirements.txt
  ```
- **Optional (for YouTube JS challenges)**: `packaging/deno.exe` (or `deno` available in system `PATH`)
- **Optional (for building the Windows Installer)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. Run & Test from Source
```powershell
# Run the application
python main.py

# Run unit tests
pytest -v
```

### 3. Build Yourself (EXE / Installer)
```powershell
# Single executable (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# Directory build (for Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Build Windows Installer (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. Project Structure & Key Files
```text
YT_DN/
├── main.py                  # Application entry point (single-instance lock, app launch)
├── requirements.txt         # Runtime, build, and test dependencies
├── assets/                  # App icons (icon.png, icon.ico) and resources
├── src/clipdock/
│   ├── core/                # Download engine (yt-dlp), queue/history, config, updater
│   ├── i18n/                # Localization / translation resources
│   └── ui/                  # CustomTkinter GUI, system tray, and webview integration
├── packaging/
│   ├── ClipDock.spec        # PyInstaller build spec (onefile / onedir)
│   ├── installer.iss        # Inno Setup installer script
│   └── build.bat / release.ps1  # Local build and release helper scripts
├── tests/                   # pytest unit tests (downloader, queue, security, updater, etc.)
└── .github/workflows/       # GitHub Actions CI (ci.yml) and auto-release (release.yml)
```

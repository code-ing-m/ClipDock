<div align="center">

<img src="assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**The simplest cross-platform desktop app to save YouTube videos as MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-0078D6?style=for-the-badge&logo=github&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](LICENSE)

[🇺🇸 English](docs/README/README.en.md) · [🇰🇷 한국어](docs/README/README.ko.md) · [🇯🇵 日本語](docs/README/README.ja.md) · [🇨🇳 简体中文](docs/README/README.zh-CN.md) · [🇹🇼 繁體中文](docs/README/README.zh-TW.md) · [🇪🇸 Español](docs/README/README.es.md) · [🇫🇷 Français](docs/README/README.fr.md) · [🇩🇪 Deutsch](docs/README/README.de.md) · [🇧🇷 Português](docs/README/README.pt.md) · [🇷🇺 Русский](docs/README/README.ru.md) · [🇻🇳 Tiếng Việt](docs/README/README.vi.md) · [🇮🇩 Bahasa Indonesia](docs/README/README.id.md)

</div>

---

## 📦 Choose your platform

| Linux | Windows | macOS |
| :---: | :---: | :---: |
| <a href="https://github.com/code-ing-m/ClipDock/releases/latest/download/ClipDock_Linux_x86_64.tar.gz"><img src="https://cdn.simpleicons.org/linux/FCC624" width="48" alt="Linux" /></a><br><br>Download the latest<br>version from [**Releases**](https://github.com/code-ing-m/ClipDock/releases/latest/download/ClipDock_Linux_x86_64.tar.gz) | <a href="https://github.com/code-ing-m/ClipDock/releases/latest/download/ClipDock_Setup.exe"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/windows11/windows11-original.svg" width="48" alt="Windows" /></a><br><br>Download the latest<br>version from [**Releases**](https://github.com/code-ing-m/ClipDock/releases/latest/download/ClipDock_Setup.exe) | <a href="https://github.com/code-ing-m/ClipDock/releases/latest/download/ClipDock_macOS_arm64.dmg"><img src="https://cdn.simpleicons.org/apple/999999" width="48" alt="macOS" /></a><br><br>Download the latest<br>version from [**Releases**](https://github.com/code-ing-m/ClipDock/releases/latest/download/ClipDock_macOS_arm64.dmg) |

---

## ✨ Key Features

| Feature | Description |
| :--- | :--- |
| ⚡ **One-Click Paste** | Instantly download clipboard URLs via `Paste Link` or `Ctrl+V` (supports multiple URLs) |
| 🎬 **Video / Audio** | High-quality **MP4, MKV, WEBM** video and **MP3 (192kbps)** audio extraction |
| 🎞️ **Flexible Quality** | Choose Best / `1080p` / `720p` / `480p` / `360p` freely |
| 🖼️ **Queue & Thumbnails** | Thumbnails, live progress, status, and `All / Video / Audio` filter tabs |
| 🔄 **Retry & Delete** | Retry failed items individually, remove from list, or delete including local files |
| 📜 **Live Logs** | Collapsible right-side log panel for clean task monitoring |
| 🔔 **Auto Updates** | Automatic update notifications on launch when a new version is released |

---

## ▶ How to Use

1. Copy a YouTube **video**, **playlist**, or **channel** link.
2. Press **`Ctrl+V`** in the app or click **`Paste Link`** at the top.

> [!NOTE]
> - **Multiple Links**: Click **`Manual Input`** to enter multiple links separated by newlines.
> - **Smart Clipboard Detection**: Focusing the app after copying a link automatically shows a **detected link banner** at the top.

---

## 🖼️ Screenshots

| Main | Downloading | Playlist Download |
| :---: | :---: | :---: |
| ![Main](docs/public/images/main_screenshot.png) | ![Downloading](docs/public/images/downloading_screenshot.png) | ![Playlist Download](docs/public/images/playlist-download_screenshot.png) |

<details>
<summary><b>More screenshots</b></summary>

| Download | Downloaded |
| :---: | :---: |
| ![Download](docs/public/images/download_screenshot.png) | ![Downloaded](docs/public/images/downloaded_screenshot.png) |

| Playlist Downloading | Playlist Downloaded |
| :---: | :---: |
| ![Playlist Downloading](docs/public/images/playlist-downloading_screenshot.png) | ![Playlist Downloaded](docs/public/images/playlist-downloaded_screenshot.png) |

| Settings | Theme / Color Settings | Shortcuts |
| :---: | :---: | :---: |
| ![Settings](docs/public/images/setting_screenshot.png) | ![Color Settings](docs/public/images/setting-color_screenshot.png) | ![Shortcuts](docs/public/images/key_screenshot.png) |

</details>

---

## ❓ FAQ & Troubleshooting

<details>
<summary><b>Q. Downloads fail or stop midway.</b></summary>

1. Check your internet connection and verify the video URL is accessible in a browser.
2. YouTube frequently updates its streaming protocols — make sure **ClipDock** (and `yt-dlp`) is up to date.
3. Check the right-side **Execution Log** panel for detailed error messages.

</details>

<details>
<summary><b>Q. Windows SmartScreen shows a warning when running the installer.</b></summary>

Because the executable is not signed with a commercial EV certificate, Windows SmartScreen may show a warning. Click **More info** → **Run anyway** to proceed.

</details>

---

## 🛠️ Build & Run from Source

1. **Clone the repository**
   ```bash
   git clone https://github.com/code-ing-m/ClipDock.git
   cd ClipDock
   ```
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the app**
   ```bash
   python main.py
   ```
4. **Run tests**
   ```bash
   pytest -v
   ```

---

## ⚠️ Notes

- **Copyright**: Please respect copyright laws and YouTube's Terms of Service. Download only content you have permission to save.
- **Bundled `ffmpeg`**: `ffmpeg` is bundled automatically in packaged releases, so no separate installation is required.

---

## 📄 License

This project is licensed under the terms specified in [LICENSE](LICENSE).

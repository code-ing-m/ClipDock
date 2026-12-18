<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**Aplikasi desktop Windows yang ringkas dan cepat untuk mengunduh video YouTube dalam format MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · **🇮🇩 Bahasa Indonesia**

</div>

---

## ✨ Fitur Utama

| Fitur | Deskripsi |
| :--- | :--- |
| ⚡ **Tempel Sekali Klik** | Unduh langsung dari papan klip menggunakan **`Tempel Tautan`** atau **`Ctrl+V`** (mendukung banyak URL) |
| 🎬 **Konversi Video / Audio** | Ekspor ke **MP4, MKV, WEBM**, atau ekstrak audio **MP3 (192kbps)** |
| 🎞️ **Pilihan Kualitas** | Pilih Kualitas Terbaik / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **Antrean & Thumbnail** | Thumbnail, progres langsung, indikator status, dan tab filter `Semua / Video / Audio` |
| 🔄 **Coba Lagi & Hapus** | Coba ulang item yang gagal, hapus dari daftar saja, atau hapus beserta file lokal |
| 📜 **Log Langsung** | Panel log yang dapat dilipat di sebelah kanan untuk pemantauan yang rapi |
| 🔔 **Pembaruan Otomatis** | Memberi tahu secara otomatis saat aplikasi dibuka jika versi baru tersedia |

---

## 📦 Instalasi

### 1. Installer (Disarankan)
1. Unduh **`ClipDock_Setup.exe`** terbaru dari [Releases](https://github.com/code-ing-m/ClipDock/releases).
2. Jalankan wizard instalasi hingga selesai.

> [!TIP]
> - **`ffmpeg` Terintegrasi**: Penggabungan 1080p+, konversi MP3, dan penyematan thumbnail langsung berfungsi tanpa pengaturan tambahan.
> - **Folder Default**: Folder `Videos\ClipDock` dibuat secara otomatis untuk menyimpan unduhan Anda.

### 2. Portabel (Tanpa Instalasi)
1. Unduh **`ClipDock.zip`** dari [Releases](https://github.com/code-ing-m/ClipDock/releases) dan ekstrak ke folder mana saja.
2. Jalankan **`ClipDock.exe`**.

---

## ▶ Cara Menggunakan

1. Salin tautan **video**, **playlist**, atau **channel** YouTube.
2. Tekan **`Ctrl+V`** di aplikasi atau klik tombol **`Tempel Tautan`** di bagian atas.

> [!NOTE]
> - **Input Banyak Tautan**: Untuk mengunduh beberapa tautan sekaligus, klik **`Input Manual`** dan masukkan satu URL per baris.
> - **Deteksi Papan Klip Cerdas**: Saat Anda menyalin tautan dan memfokuskan jendela aplikasi, **banner tautan terdeteksi** akan muncul secara otomatis di bagian atas.

---

## ⚠️ Catatan

- **Hak Cipta**: Harap gunakan hanya untuk arsip pribadi dan tontonan offline.
- **Video Batasan Usia**: Untuk video yang memerlukan login, ClipDock otomatis mencoba menggunakan cookie dari browser **Edge** atau **Chrome** Anda yang sudah masuk.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [Berkontribusi (Contributing)](CONTRIBUTING.en.md)

</div>


---

## Tangkapan Layar

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ & Pemecahan Masalah

- Jika FFmpeg tidak ditemukan, gunakan ClipDock_Setup.exe atau letakkan fmpeg.exe di folder yang sama dengan ClipDock.exe. Pembaruan yang gagal akan otomatis dikembalikan dari .bak.


---

## 🛠️ Panduan Pengembang / Lanjutan (Build & Run from Source)

### 1. Prasyarat (Prerequisites)
- **Python 3.11+** (disarankan Windows)
- **Instal dependensi**:
  ```powershell
  pip install -r requirements.txt
  ```
- **Opsional (untuk tantangan JS YouTube)**: `packaging/deno.exe` (atau `deno` tersedia di `PATH` sistem)
- **Opsional (untuk membangun installer Windows)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. Menjalankan & Menguji dari Kode Sumber
```powershell
# Jalankan aplikasi
python main.py

# Jalankan unit test
pytest -v
```

### 3. Build Sendiri (EXE / Installer)
```powershell
# File eksekusi tunggal (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# Build direktori (untuk Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Bangun Installer Windows (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. Struktur Proyek & File Utama
```text
YT_DN/
├── main.py                  # Titik masuk aplikasi (kunci instance tunggal, peluncuran)
├── requirements.txt         # Daftar dependensi runtime, build, dan pengujian
├── assets/                  # Ikon aplikasi (icon.png, icon.ico) dan sumber daya
├── src/clipdock/
│   ├── core/                # Mesin unduhan (yt-dlp), antrean/riwayat, konfigurasi, pembaru
│   ├── i18n/                # Sumber daya lokalisasi / terjemahan
│   └── ui/                  # GUI CustomTkinter, baki sistem, dan integrasi WebView
├── packaging/
│   ├── ClipDock.spec        # Spesifikasi build PyInstaller (onefile / onedir)
│   ├── installer.iss        # Skrip installer Inno Setup
│   └── build.bat / release.ps1  # Skrip pembantu build dan rilis lokal
├── tests/                   # Unit test pytest (downloader, queue, keamanan, pembaru, dll.)
└── .github/workflows/       # GitHub Actions CI (ci.yml) dan rilis otomatis (release.yml)
```

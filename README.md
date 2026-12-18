<div align="center">

<img src="assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**YouTube 동영상을 MP4 · MP3 · MKV · WEBM으로 가장 간편하게 저장하는 Windows 데스크탑 앱**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](LICENSE)

[🇰🇷 한국어](docs/README/README.ko.md) · [🇺🇸 English](docs/README/README.en.md) · [🇯🇵 日本語](docs/README/README.ja.md) · [🇨🇳 简体中文](docs/README/README.zh-CN.md) · [🇹🇼 繁體中文](docs/README/README.zh-TW.md) · [🇪🇸 Español](docs/README/README.es.md) · [🇫🇷 Français](docs/README/README.fr.md) · [🇩🇪 Deutsch](docs/README/README.de.md) · [🇧🇷 Português](docs/README/README.pt.md) · [🇷🇺 Русский](docs/README/README.ru.md) · [🇻🇳 Tiếng Việt](docs/README/README.vi.md) · [🇮🇩 Bahasa Indonesia](docs/README/README.id.md)

</div>

---

## ✨ 주요 기능

| 기능 | 설명 |
| :--- | :--- |
| ⚡ **원클릭 붙여넣기** | 상단 `링크 붙여넣기` 버튼 또는 `Ctrl+V`로 클립보드 URL 즉시 다운로드 (다중 URL 지원) |
| 🎬 **영상 / 오디오 변환** | **MP4, MKV, WEBM** 고화질 영상 및 **MP3 (192kbps)** 오디오 추출 |
| 🎞️ **유연한 화질 선택** | 최고 화질 / `1080p` / `720p` / `480p` / `360p` 자유 선택 |
| 🖼️ **다운로드 큐 & 썸네일** | 썸네일, 실시간 진행률, 상태 표시 및 `전체 / 동영상 / 오디오` 필터 탭 |
| 🔄 **실패 재시도 & 삭제** | 실패 항목 개별 `재시도`, 목록에서만 제거 또는 로컬 파일 포함 삭제 |
| 📜 **실시간 실행 로그** | 우측 로그 패널 접기/펼치기 지원으로 깔끔한 작업 모니터링 |
| 🔔 **자동 업데이트** | 새 버전 출시 시 앱 실행과 함께 자동으로 업데이트 알림 제공 |

---

## 📦 설치 방법

### 1. 설치 마법사 사용 (권장)
1. [Releases](https://github.com/code-ing-m/ClipDock/releases)에서 최신 **`ClipDock_Setup.exe`**를 다운로드합니다.
2. 설치 마법사를 실행해 설치를 완료합니다.

> [!TIP]
> - **`ffmpeg` 기본 내장**: 별도 프로그램 설치 없이 바로 1080p+ 고화질 병합, MP3 변환, 썸네일 임베딩이 동작합니다.
> - **자동 저장 폴더**: 기본 저장 경로로 `비디오\ClipDock` 폴더가 자동으로 생성됩니다.

### 2. 무설치 포터블 실행
1. [Releases](https://github.com/code-ing-m/ClipDock/releases)에서 **`ClipDock.zip`**을 다운로드해 원하는 폴더에 압축을 풉니다.
2. **`ClipDock.exe`**를 실행합니다.

---

## ▶ 사용 방법

1. YouTube **영상**, **재생목록**, 또는 **채널** 링크를 복사합니다.
2. 앱에서 **`Ctrl+V`**를 누르거나 상단의 **`링크 붙여넣기`** 버튼을 클릭합니다.

> [!NOTE]
> - **다중 링크 입력**: 여러 링크를 한 번에 받으려면 **`직접 입력`** 버튼을 눌러 줄바꿈으로 구분해 입력할 수 있습니다.
> - **스마트 클립보드 감지**: 링크를 복사한 뒤 앱 창을 선택하면 상단에 **복사된 링크 감지 배너**가 자동으로 표시됩니다.

---

## 🖼️ 스크린샷 (Screenshots)

| 메인 화면 | 다운로드 진행 / 완료 |
| :---: | :---: |
| ![메인 화면](docs/public/images/main_screenshot.png) | ![다운로드 완료](docs/public/images/downloaded_screenshot.png) |

| 재생목록 다운로드 | 설정 & 테마 커스텀 | 단축키 안내 |
| :---: | :---: | :---: |
| ![재생목록](docs/public/images/playlist-downloaded_screenshot.png) | ![설정](docs/public/images/setting-color_screenshot.png) | ![단축키](docs/public/images/key_screenshot.png) |

---

## ❓ FAQ & 문제 해결 (Troubleshooting)

- **Q. FFmpeg를 찾을 수 없다는 오류가 발생합니다.**
  - `ClipDock_Setup.exe` 설치 버전을 사용하거나, 실행 파일(`ClipDock.exe`)과 같은 폴더에 `ffmpeg.exe`를 두면 자동으로 인식합니다.
- **Q. Windows Defender / 백신에서 경고가 뜹니다.**
  - PyInstaller로 패키징된 개인/오픈소스 실행 파일은 코드 서명이 없어 오탐이 발생할 수 있습니다. 릴리스 페이지의 `.sha256` 체크섬 파일로 무결성을 검증한 뒤 실행해 주세요.
- **Q. 자동 업데이트 중 다운로드가 멈추거나 실패합니다.**
  - 다운로드가 진행 중일 때는 안전을 위해 업데이트가 차단되며, 업데이트 실패 시 기존 파일(`.bak`)로 자동 롤백됩니다.

---

## 🛠️ 개발자 / 전문가 가이드 (Build & Run from Source)

### 1. 사전 준비 (Prerequisites)
- **Python 3.11+** (Windows 권장)
- **필수 패키지 설치**:
  ```powershell
  pip install -r requirements.txt
  ```
- **선택 사항 (YouTube JS 챌린지 대응)**: `packaging/deno.exe` (또는 시스템 `PATH`에 `deno` 설치)
- **선택 사항 (Windows 설치 마법사 빌드 시)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. 소스에서 직접 실행 & 테스트
```powershell
# 앱 실행
python main.py

# 단위 테스트 실행
pytest -v
```

### 3. 직접 빌드하기 (EXE / Installer)
```powershell
# 단일 실행 파일 (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# 폴더형 빌드 (Inno Setup용)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Windows 설치 마법사 빌드 (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. 폴더 구조 및 주요 파일
```text
YT_DN/
├── main.py                  # 애플리케이션 진입점 (단일 인스턴스 락, 앱 실행)
├── requirements.txt         # 런타임 및 빌드/테스트 의존성 목록
├── assets/                  # 앱 아이콘(icon.png, icon.ico) 및 리소스
├── src/clipdock/
│   ├── core/                # 다운로드 엔진(yt-dlp), 큐/히스토리, 설정, 업데이터
│   ├── i18n/                # 다국어 번역 리소스
│   └── ui/                  # CustomTkinter 기반 GUI 및 트레이/웹뷰 연동
├── packaging/
│   ├── ClipDock.spec        # PyInstaller 빌드 설정 (onefile / onedir)
│   ├── installer.iss        # Inno Setup 설치 마법사 스크립트
│   └── build.bat / release.ps1  # 로컬 빌드 및 릴리스 보조 스크립트
├── tests/                   # pytest 단위 테스트 (다운로더, 큐, 보안, 업데이터 등)
└── .github/workflows/       # GitHub Actions CI(ci.yml) 및 자동 릴리스(release.yml)
```

---

## ⚠️ 참고사항

- **저작권**: 개인 소장 및 오프라인 감상 목적으로만 사용하세요.
- **연령 제한 영상**: 로그인이 필요한 영상은 **Edge** 또는 **Chrome**에 로그인된 상태에서 자동으로 쿠키를 연동해 다운로드를 시도합니다.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [기여하기 (Contributing)](CONTRIBUTING.md)

</div>

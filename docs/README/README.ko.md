<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**YouTube 동영상을 MP4 · MP3 · MKV · WEBM으로 가장 간편하게 저장하는 Windows 데스크탑 앱**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

**🇰🇷 한국어** · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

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

## ⚠️ 참고사항

- **저작권**: 개인 소장 및 오프라인 감상 목적으로만 사용하세요.
- **연령 제한 영상**: 로그인이 필요한 영상은 **Edge** 또는 **Chrome**에 로그인된 상태에서 자동으로 쿠키를 연동해 다운로드를 시도합니다.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [기여하기 (Contributing)](CONTRIBUTING.ko.md)

</div>


---

## 스크린샷

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ & 문제 해결

- FFmpeg를 찾을 수 없다는 오류가 발생하면 ClipDock_Setup.exe를 사용하거나 ClipDock.exe와 같은 폴더에 fmpeg.exe를 두세요. 업데이트 실패 시 .bak 백업으로 자동 롤백됩니다.

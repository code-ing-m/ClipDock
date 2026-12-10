# YouTube 다운로더

YouTube 동영상을 MP4, MP3, MKV, WEBM 포맷으로 다운로드하는 데스크탑 앱입니다.

---

## 📦 EXE 파일 만들기 (Windows)

### 사전 준비

**1. Python 설치** (3.10 이상 권장)
- https://www.python.org/downloads/
- 설치 시 **"Add Python to PATH"** 반드시 체크!

**2. FFmpeg 설치** (MP3 변환, 영상 병합에 필요)
- https://ffmpeg.org/download.html
- 또는 winget으로 설치:
  ```
  winget install ffmpeg
  ```

---

### 빌드 방법

1. `build.bat` 파일을 **더블클릭**
2. 자동으로 패키지 설치 및 빌드 진행
3. `dist/YouTube다운로더.exe` 생성됨 → 이 파일 하나만 배포/실행!

---

### 수동 빌드 방법 (명령 프롬프트)

```bash
# 패키지 설치
pip install yt-dlp pyinstaller

# EXE 빌드
pyinstaller --onefile --windowed --name "YouTube다운로더" main.py

# 완성 파일 위치
dist/YouTube다운로더.exe
```

---

## ▶ 직접 실행 (EXE 없이)

```bash
pip install yt-dlp
python main.py
```

---

## ✨ 기능

| 기능 | 설명 |
|------|------|
| 영상 다운로드 | MP4, MKV, WEBM |
| 오디오 추출 | MP3 (192kbps) |
| 화질 선택 | 최고화질 / 1080p / 720p / 480p / 360p |
| 영상 정보 확인 | 제목, 채널, 길이 미리 보기 |
| 진행 상황 | 퍼센트, 속도, 남은 시간 표시 |
| 저장 경로 | 자유롭게 설정 가능 |

---

## ⚠️ 참고사항

- **저작권**: 개인 소장 및 오프라인 감상 목적으로만 사용하세요.
- **연령 제한 영상**: 로그인이 필요한 영상은 다운로드되지 않을 수 있습니다.
- **FFmpeg**: MP3 변환 및 고화질 영상 병합에 필수입니다.

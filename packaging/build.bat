@echo off
chcp 65001 > nul
cd /d "%~dp0.."
echo.
echo ========================================
echo  ClipDock - 빌드 스크립트
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [오류] Python이 설치되지 않았습니다.
    echo https://www.python.org/downloads/ 에서 설치 후 다시 실행하세요.
    pause & exit /b 1
)

echo [1/3] 필요한 패키지 설치 중...
pip install --upgrade yt-dlp pyinstaller imageio-ffmpeg --quiet
if errorlevel 1 ( echo [오류] 패키지 설치 실패 ^& pause ^& exit /b 1 )
echo       완료!

echo.
echo [2/3] EXE 빌드 중... (1~3분 소요)
echo.

:: ClipDock.spec 파일을 기반으로 빌드 수행 (onedir 등 설정은 spec에 저장됨)
pyinstaller ^
    --noconfirm ^
    packaging\ClipDock.spec

if errorlevel 1 (
    echo.
    echo [오류] 빌드 실패. 위 오류 메시지를 확인하세요.
    pause & exit /b 1
)

echo.
echo [3/3] 완료!
echo.
echo ========================================
echo  dist\ClipDock 폴더
echo ========================================
echo.
echo 이제 dist 폴더 내부의 ClipDock 폴더를 전체 압축해서
echo 다른 사람에게 전달하여 사용하시면 됩니다! (폴더 내부 exe 실행)
echo.

if exist "dist\ClipDock" (
    explorer "dist\ClipDock"
)
pause

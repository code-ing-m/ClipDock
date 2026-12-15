import sys, os, multiprocessing, threading, subprocess, re, unicodedata
import urllib.request, json, io
from concurrent.futures import ThreadPoolExecutor, as_completed

CURRENT_VERSION = "v1.8.3"

I18N = {
    "ko": {
        "speed_limit_label": "다운로드 속도 제한", "filename_template_label": "파일명 템플릿",
        "paste": " 링크 붙여넣기", "format": "포맷", "quality": "화질",
        "direct_input": "직접 입력", "upgrade": " 업그레이드", "log": " 로그",
        "clip_detected": "복사된 링크 감지: ", "dl_now": "바로 다운로드", "close": "닫기",
        "url_hint": "YouTube URL (여러 개는 줄바꿈으로 구분)", "download": " 다운로드", "clear": "지우기",
        "empty_title": "다운로드 대기열이 비어 있습니다",
        "empty_desc": "Ctrl+V 로 링크를 바로 붙여넣거나 아래 버튼을 눌러 시작하세요.\n단일 영상 · 재생목록 · 채널 · 여러 줄 동시 입력 지원",
        "empty_paste": " 클립보드에서 바로 다운로드", "empty_direct": "직접 URL 입력",
        "tab_all": "전체", "tab_video": "동영상", "tab_audio": "오디오",
        "tab_active": "진행 중", "tab_done": "완료", "tab_err": "실패",
        "pause": " 일시 중지", "cancel": " 취소", "clear_all": "전체 삭제",
        "clear_list_only": "목록만 전체 비우기", "clear_list_and_files": "목록 + 저장된 파일 모두 삭제",
        "tab_shortcuts": "단축키", "shortcuts_title": "키보드 단축키",
        "sc_paste": "클립보드 링크 바로 다운로드", "sc_search": "다운로드 목록 검색",
        "sc_url_bar": "URL 직접 입력 바 열기/닫기", "sc_settings": "설정 창 열기",
        "btn_backup": "백업", "btn_restore": "복원",
        "search": "검색", "retry_failed": "실패 재시도", "clear_done": "완료 정리",
        "log_title": "실행 로그", "save_prefix": "저장: ",
        "settings_title": "ClipDock 설정",
        "tab_general": "일반", "tab_theme": "테마 / 색상", "tab_adv": "고급 설정", "tab_noti": "알림",
        "lang_label": "언어 (Language)",
        "auto_update": "앱 시작 시 새 버전 자동 확인",
        "auto_update_desc": "GitHub Releases에서 최신 버전을 확인합니다.",
        "log_feature": "실행 로그 기능 사용",
        "log_feature_desc": "상단 툴바에 로그 버튼을 표시합니다. (기본값: OFF)",
        "tray_minimize": "창을 닫을 때 시스템 트레이로 최소화",
        "tray_minimize_desc": "X 버튼을 눌러도 앱이 종료되지 않고 백그라운드에서 계속 실행됩니다.",
        "check_update_now": "지금 새 버전 확인",
        "theme_mode": "화면 모드", "dark_mode": "다크 모드", "light_mode": "라이트 모드",
        "accent_color": "메인 테마 색상", "choose_color": "색상 선택...", "reset_color": "기본 색상 초기화",
        "max_workers": "동시 다운로드 스레드 수",
        "prefer_h264": "H.264 코덱 우선 사용 (호환성)",
        "prefer_h264_desc": "MP4 다운로드 시 대부분의 플레이어와 호환되는 코덱을 우선합니다.",
        "subtitles": "자막(SRT) 함께 다운로드",
        "subtitles_desc": "한국어/영어 자막이 있는 경우 SRT 파일로 함께 저장합니다.",
        "embed_thumb": "영상/오디오 파일에 썸네일 포함",
        "embed_thumb_desc": "Windows 탐색기 등에서 유튜브 썸네일이 파일 커버로 표시됩니다.",
        "playlist_sub": "재생목록/채널 하위 폴더 생성",
        "playlist_sub_desc": "여러 영상을 받을 때 저장 경로 아래에 정리합니다.",
        "notify_done": "다운로드 완료 시 알림창 표시",
        "notify_done_desc": "모든 대기열 작업이 끝나면 완료 알림을 띄웁니다.",
        "sound_done": "완료 시 알림음 재생",
        "sound_done_desc": "Windows 기본 알림음을 함께 재생합니다.",
        "tab_account": "YouTube 계정",
        "yt_link_title": "YouTube 계정 연동",
        "yt_link_desc": "로그인된 브라우저 쿠키를 사용해 구독 피드·나중에 볼 영상·좋아요 목록에 접근합니다.",
        "yt_unlinked": "연동되지 않음",
        "yt_linked_as": "연동됨",
        "yt_link_btn": "연동하기",
        "yt_unlink_btn": "연동 해제",
        "yt_browser_lbl": "브라우저 / 쿠키",
        "yt_pick_cookie": "cookies.txt 선택",
        "yt_lib_btn": "내 라이브러리",
        "yt_lib_title": "내 YouTube 라이브러리 한꺼번에 받기",
        "yt_target_sub": "구독 피드",
        "yt_target_wl": "나중에 볼 영상",
        "yt_target_ll": "좋아요 한 영상",
        "yt_auto_sync": "새 영상 백그라운드 자동 다운로드",
        "yt_auto_sync_desc": "연동된 목록을 주기적으로 확인해 새로 올라온 영상만 자동으로 받습니다.",
        "yt_sync_target": "감시 대상 목록",
        "yt_sync_interval": "확인 주기",
        "yt_dl_now": "선택한 목록 지금 받기",
        "status_loading": "모듈을 로딩 중입니다...",
        "status_ready": "준비 완료",
        "status_checking_update": "새 버전 확인 중...",
        "status_latest": "최신 버전입니다.",
        "status_update_fail": "업데이트 확인 실패",
        "status_updating": "업데이트 다운로드 중...",
        "status_update_err": "업데이트 실패",
        "status_theme_changed": "테마가 변경되었습니다.",
        "status_url_copied": "URL이 클립보드에 복사되었습니다.",
        "status_no_retry": "재시도할 실패 항목이 없습니다.",
        "status_no_done": "정리할 완료 항목이 없습니다.",
        "status_cleared_done": "완료 항목 {n}개를 목록에서 정리했습니다.",
        "status_fetching_list": "재생목록/채널 목록을 불러오는 중...",
        "status_no_videos": "영상을 찾지 못했습니다.",
        "status_cancelled": "취소됨",
        "status_downloading": "다운로드 중 ({done}/{total})",
        "status_building_list": "목록 구성 중 ({done}/{total})",
        "status_resumed": "다운로드 재개됨",
        "status_paused": "일시 중지됨",
        "status_cancelling": "취소 중...",
        "status_upgrading": "라이브러리 업그레이드 중...",
        "status_upgrade_fail": "업그레이드 실패",
        "status_downloading_workers": "다운로드 중 ({n}개, 동시 {w}스레드)",
        "status_all_done": "작업 완료",
        "status_error": "오류 발생",
        "err_title": "오류",
        "info_title": "안내",
        "done_title": "완료",
        "warn_busy_title": "작업 중",
        "warn_busy_dl": "현재 다운로드가 진행 중입니다.",
        "warn_busy_upgrade": "다운로드 중에는 업그레이드할 수 없습니다.",
        "exe_upgrade_info": "EXE 실행 환경에서는 앱 업데이트를 통해 라이브러리가 함께 갱신됩니다.",
        "upgrade_done_ver": "업그레이드 완료! (yt-dlp {ver})",
        "upgrade_done": "업그레이드 완료!",
        "upgrade_fail_msg": "업그레이드 실패:\n{m}",
        "update_notice_title": "업데이트 알림",
        "update_notice_msg": "새 버전({v})이 있습니다! (현재: {cur})\nGitHub Releases에서 다운로드할 수 있습니다.",
        "update_check_title": "업데이트 확인",
        "update_latest_msg": "현재 최신 버전({cur})을 사용 중입니다.",
        "update_check_fail_msg": "버전 정보를 불러오지 못했습니다:\n{e}",
        "update_ask_msg": "새로운 버전({v})이 있습니다.\n지금 업데이트 하시겠습니까?",
        "update_win_title": "ClipDock 업데이트",
        "update_downloading_msg": "새 버전을 다운로드하고 있습니다...",
        "clip_invalid_title": "클립보드",
        "clip_invalid_msg": "클립보드에 유효한 URL이 없습니다.\nURL을 복사한 뒤 다시 눌러주세요.",
        "url_required_title": "URL 필요",
        "url_required_msg": "YouTube URL을 먼저 입력해주세요.",
        "path_error_title": "경로 오류",
        "path_error_msg": "저장 경로가 올바르지 않습니다.",
        "playlist_detected_title": "재생목록/채널 감지",
        "playlist_detected_msg": "총 {n}개의 영상이 발견되었습니다.\n모두 다운로드할까요?",
        "meta_done": "완료",
        "meta_waiting": "대기 중",
        "meta_resumed": "재개됨",
        "meta_paused": "일시 중지됨",
        "meta_cancelling": "취소 중...",
        "meta_cancelled": "취소됨",
        "meta_retrying": "재시도 중...",
        "meta_converting": "변환 중...",
        "meta_merging": "병합 중...",
        "meta_extracting_audio": "오디오 추출 중...",
        "meta_embedding_thumb": "썸네일 적용 중...",
        "meta_converting_sub": "자막 변환 중...",
        "meta_failed": "실패",
        "btn_folder": " 폴더",
        "btn_retry": "재시도",
        "btn_pause": "일시중지",
        "btn_resume": "재개",
        "btn_resume_space": " 재개",
        "menu_play": "영상 재생",
        "menu_reveal": "폴더에서 파일 선택",
        "menu_copy_url": "URL 복사",
        "menu_retry": "다시 시도",
        "menu_remove_only": "목록에서 제거",
        "menu_remove_files": "목록 및 파일 삭제",
        "menu_clear_only": "목록만 전체 비우기",
        "menu_clear_files": "목록 + 저장된 파일 모두 삭제",
        "menu_del_only": "목록에서만 지우기",
        "menu_del_files": "목록 + 파일도 함께 삭제",
        "theme_label": "화면 테마",
        "theme_dark_short": "다크",
        "theme_light_short": "화이트",
        "btn_reset": "초기화",
        "color_picker_title": "메인 테마 색상 선택",
        "btn_choose_color": "색상 선택",
        "cur_ver_prefix": "현재 버전: ",
        "max_workers_desc": "동시 다운로드 수 (멀티 스레드)",
        "audio_only": "오디오만",
        "toast_play": "다운로드 항목 재생",
        "toast_done_title": "ClipDock 다운로드 완료",
        "toast_done_msg": "총 {n}개 항목의 다운로드가 완료되었습니다.",
        "tray_open": "ClipDock 열기",
        "tray_quit": "종료",
    },
    "en": {
        "speed_limit_label": "Download speed limit", "filename_template_label": "Filename template",
        "paste": " Paste Link", "format": "Format", "quality": "Quality",
        "direct_input": "Enter URL", "upgrade": " Upgrade", "log": " Log",
        "clip_detected": "Link detected: ", "dl_now": "Download Now", "close": "Close",
        "url_hint": "YouTube URLs (one per line for multiple)", "download": " Download", "clear": "Clear",
        "empty_title": "Download queue is empty",
        "empty_desc": "Press Ctrl+V to paste a link or click a button below.\nSupports single videos, playlists, channels, and multiple lines",
        "empty_paste": " Download from Clipboard", "empty_direct": "Enter URL Manually",
        "tab_all": "All", "tab_video": "Video", "tab_audio": "Audio",
        "tab_active": "Active", "tab_done": "Done", "tab_err": "Failed",
        "pause": " Pause", "cancel": " Cancel", "clear_all": "Clear All",
        "clear_list_only": "Clear list only", "clear_list_and_files": "Clear list + delete saved files",
        "tab_shortcuts": "Shortcuts", "shortcuts_title": "Keyboard Shortcuts",
        "sc_paste": "Paste & download clipboard link", "sc_search": "Search download list",
        "sc_url_bar": "Toggle direct URL bar", "sc_settings": "Open settings",
        "btn_backup": "Backup", "btn_restore": "Restore",
        "search": "Search", "retry_failed": "Retry Failed", "clear_done": "Clear Done",
        "log_title": "Execution Log", "save_prefix": "Save: ",
        "settings_title": "ClipDock Settings",
        "tab_general": "General", "tab_theme": "Theme / Color", "tab_adv": "Advanced", "tab_noti": "Notifications",
        "lang_label": "Language (언어)",
        "auto_update": "Check for updates on startup",
        "auto_update_desc": "Checks GitHub Releases for the latest version.",
        "log_feature": "Show Execution Log button",
        "log_feature_desc": "Displays the Log button in the top toolbar. (Default: OFF)",
        "tray_minimize": "Minimize to system tray on close",
        "tray_minimize_desc": "Keeps running in the background when clicking the X button.",
        "check_update_now": "Check for Updates Now",
        "theme_mode": "Appearance", "dark_mode": "Dark Mode", "light_mode": "Light Mode",
        "accent_color": "Accent Color", "choose_color": "Choose Color...", "reset_color": "Reset Default",
        "max_workers": "Concurrent Downloads",
        "prefer_h264": "Prefer H.264 codec (Compatibility)",
        "prefer_h264_desc": "Prioritizes H.264 for wider player compatibility on MP4.",
        "subtitles": "Download Subtitles (SRT)",
        "subtitles_desc": "Saves Korean/English subtitles as SRT files if available.",
        "embed_thumb": "Embed thumbnail in media file",
        "embed_thumb_desc": "Shows the YouTube thumbnail as file cover in Explorer.",
        "playlist_sub": "Create subfolder for playlists/channels",
        "playlist_sub_desc": "Organizes batch downloads under the save folder.",
        "notify_done": "Show notification on completion",
        "notify_done_desc": "Displays a Windows toast when all downloads finish.",
        "sound_done": "Play notification sound",
        "sound_done_desc": "Plays the default Windows notification sound.",
        "tab_account": "YouTube Account",
        "yt_link_title": "YouTube Account Link",
        "yt_link_desc": "Uses your signed-in browser cookies to access Subscriptions, Watch Later, and Liked videos.",
        "yt_unlinked": "Not linked",
        "yt_linked_as": "Linked",
        "yt_link_btn": "Link Account",
        "yt_unlink_btn": "Unlink",
        "yt_browser_lbl": "Browser / Cookie",
        "yt_pick_cookie": "Select cookies.txt",
        "yt_lib_btn": "My Library",
        "yt_lib_title": "Batch Download My YouTube Library",
        "yt_target_sub": "Subscriptions",
        "yt_target_wl": "Watch Later",
        "yt_target_ll": "Liked Videos",
        "yt_auto_sync": "Background Auto-Download New Videos",
        "yt_auto_sync_desc": "Periodically checks the selected list and downloads only new videos.",
        "yt_sync_target": "Target List",
        "yt_sync_interval": "Check Interval",
        "yt_dl_now": "Download Selected List Now",
        "status_loading": "Loading modules...",
        "status_ready": "Ready",
        "status_checking_update": "Checking for updates...",
        "status_latest": "Up to date.",
        "status_update_fail": "Update check failed",
        "status_updating": "Downloading update...",
        "status_update_err": "Update failed",
        "status_theme_changed": "Theme updated.",
        "status_url_copied": "URL copied to clipboard.",
        "status_no_retry": "No failed items to retry.",
        "status_no_done": "No completed items to clear.",
        "status_cleared_done": "Cleared {n} completed items.",
        "status_fetching_list": "Fetching playlist/channel list...",
        "status_no_videos": "No videos found.",
        "status_cancelled": "Cancelled",
        "status_downloading": "Downloading ({done}/{total})",
        "status_building_list": "Building list ({done}/{total})",
        "status_resumed": "Download resumed",
        "status_paused": "Paused",
        "status_cancelling": "Cancelling...",
        "status_upgrading": "Upgrading libraries...",
        "status_upgrade_fail": "Upgrade failed",
        "status_downloading_workers": "Downloading ({n} items, {w} threads)",
        "status_all_done": "All done",
        "status_error": "Error occurred",
        "err_title": "Error",
        "info_title": "Info",
        "done_title": "Done",
        "warn_busy_title": "Busy",
        "warn_busy_dl": "A download is currently in progress.",
        "warn_busy_upgrade": "Cannot upgrade while downloading.",
        "exe_upgrade_info": "In the EXE build, libraries are updated together with app updates.",
        "upgrade_done_ver": "Upgrade complete! (yt-dlp {ver})",
        "upgrade_done": "Upgrade complete!",
        "upgrade_fail_msg": "Upgrade failed:\n{m}",
        "update_notice_title": "Update Available",
        "update_notice_msg": "A new version ({v}) is available! (Current: {cur})\nYou can download it from GitHub Releases.",
        "update_check_title": "Check for Updates",
        "update_latest_msg": "You are using the latest version ({cur}).",
        "update_check_fail_msg": "Failed to fetch version info:\n{e}",
        "update_ask_msg": "A new version ({v}) is available.\nUpdate now?",
        "update_win_title": "ClipDock Update",
        "update_downloading_msg": "Downloading new version...",
        "clip_invalid_title": "Clipboard",
        "clip_invalid_msg": "No valid URL in clipboard.\nPlease copy a URL and try again.",
        "url_required_title": "URL Required",
        "url_required_msg": "Please enter a YouTube URL first.",
        "path_error_title": "Path Error",
        "path_error_msg": "The save path is invalid.",
        "playlist_detected_title": "Playlist/Channel Detected",
        "playlist_detected_msg": "Found {n} videos.\nDownload all of them?",
        "meta_done": "Done",
        "meta_waiting": "Waiting",
        "meta_resumed": "Resumed",
        "meta_paused": "Paused",
        "meta_cancelling": "Cancelling...",
        "meta_cancelled": "Cancelled",
        "meta_retrying": "Retrying...",
        "meta_converting": "Converting...",
        "meta_merging": "Merging...",
        "meta_extracting_audio": "Extracting audio...",
        "meta_embedding_thumb": "Embedding thumbnail...",
        "meta_converting_sub": "Converting subtitles...",
        "meta_failed": "Failed",
        "btn_folder": " Folder",
        "btn_retry": "Retry",
        "btn_pause": "Pause",
        "btn_resume": "Resume",
        "btn_resume_space": " Resume",
        "menu_play": "Play Video",
        "menu_reveal": "Show in Folder",
        "menu_copy_url": "Copy URL",
        "menu_retry": "Retry",
        "menu_remove_only": "Remove from List",
        "menu_remove_files": "Remove & Delete Files",
        "menu_clear_only": "Clear List Only",
        "menu_clear_files": "Clear List + Delete All Files",
        "menu_del_only": "Remove from List Only",
        "menu_del_files": "Remove + Delete Files",
        "theme_label": "Theme",
        "theme_dark_short": "Dark",
        "theme_light_short": "Light",
        "btn_reset": "Reset",
        "color_picker_title": "Choose Accent Color",
        "btn_choose_color": "Choose Color",
        "cur_ver_prefix": "Current version: ",
        "max_workers_desc": "Concurrent Downloads (Threads)",
        "audio_only": "Audio Only",
        "toast_play": "Play Downloaded Item",
        "toast_done_title": "ClipDock Download Complete",
        "toast_done_msg": "Finished downloading {n} item(s).",
        "tray_open": "Open ClipDock",
        "tray_quit": "Quit",
    },
    "ja": {
        "speed_limit_label": "ダウンロード速度制限", "filename_template_label": "ファイル名テンプレート",
        "paste": " リンクを貼り付け", "format": "形式", "quality": "画質",
        "direct_input": "URL入力", "upgrade": " アップグレード", "log": " ログ",
        "clip_detected": "リンクを検出: ", "dl_now": "今すぐダウンロード", "close": "閉じる",
        "url_hint": "YouTube URL（複数は改行で区切る）", "download": " ダウンロード", "clear": "クリア",
        "empty_title": "ダウンロードキューは空です",
        "empty_desc": "Ctrl+V でリンクを貼り付けるか、下のボタンをクリックしてください。\n単一動画・再生リスト・チャンネル・複数行に対応",
        "empty_paste": " クリップボードからダウンロード", "empty_direct": "URLを手動で入力",
        "tab_all": "すべて", "tab_video": "動画", "tab_audio": "音声",
        "tab_active": "進行中", "tab_done": "完了", "tab_err": "失敗",
        "pause": " 一時停止", "cancel": " キャンセル", "clear_all": "すべて削除",
        "clear_list_only": "リストのみ空にする", "clear_list_and_files": "リスト＋保存ファイルをすべて削除",
        "tab_shortcuts": "ショートカット", "shortcuts_title": "キーボードショートカット",
        "sc_paste": "クリップボードのリンクをすぐダウンロード", "sc_search": "ダウンロード一覧を検索",
        "sc_url_bar": "URL直接入力バーを開閉", "sc_settings": "設定を開く",
        "btn_backup": "バックアップ", "btn_restore": "復元",
        "search": "検索", "retry_failed": "失敗を再試行", "clear_done": "完了を整理",
        "log_title": "実行ログ", "save_prefix": "保存先: ",
        "settings_title": "ClipDock 設定",
        "tab_general": "一般", "tab_theme": "テーマ / 色", "tab_adv": "詳細設定", "tab_noti": "通知",
        "lang_label": "言語 (Language)",
        "auto_update": "起動時に新しいバージョンを自動確認",
        "auto_update_desc": "GitHub Releases で最新バージョンを確認します。",
        "log_feature": "実行ログボタンを表示",
        "log_feature_desc": "上部ツールバーにログボタンを表示します。（デフォルト: OFF）",
        "tray_minimize": "閉じる時にシステムトレイへ最小化",
        "tray_minimize_desc": "X ボタンを押しても終了せずバックグラウンドで実行を続けます。",
        "check_update_now": "今すぐアップデートを確認",
        "theme_mode": "外観モード", "dark_mode": "ダークモード", "light_mode": "ライトモード",
        "accent_color": "メインテーマ色", "choose_color": "色を選択...", "reset_color": "デフォルトに戻す",
        "max_workers": "同時ダウンロード数",
        "prefer_h264": "H.264 コーデックを優先（互換性）",
        "prefer_h264_desc": "MP4 ダウンロード時に多くのプレーヤーと互換性のあるコーデックを優先します。",
        "subtitles": "字幕 (SRT) を一緒にダウンロード",
        "subtitles_desc": "韓国語・英語の字幕がある場合は SRT ファイルとして保存します。",
        "embed_thumb": "動画/音声ファイルにサムネイルを埋め込む",
        "embed_thumb_desc": "エクスプローラーなどで YouTube サムネイルがカバーとして表示されます。",
        "playlist_sub": "再生リスト/チャンネル用サブフォルダを作成",
        "playlist_sub_desc": "複数動画を保存する際、保存先フォルダの下に整理します。",
        "notify_done": "ダウンロード完了時に通知を表示",
        "notify_done_desc": "すべてのキューが完了すると通知を表示します。",
        "sound_done": "完了時に通知音を再生",
        "sound_done_desc": "Windows の標準通知音を再生します。",
        "tab_account": "YouTube アカウント",
        "yt_link_title": "YouTube アカウント連携",
        "yt_link_desc": "ログイン済みブラウザの Cookie を使って登録チャンネル・後で見る・高評価にアクセスします。",
        "yt_unlinked": "未連携",
        "yt_linked_as": "連携済み",
        "yt_link_btn": "連携する",
        "yt_unlink_btn": "連携解除",
        "yt_browser_lbl": "ブラウザ / Cookie",
        "yt_pick_cookie": "cookies.txt を選択",
        "yt_lib_btn": "マイライブラリ",
        "yt_lib_title": "YouTube ライブラリを一括ダウンロード",
        "yt_target_sub": "登録チャンネル",
        "yt_target_wl": "後で見る",
        "yt_target_ll": "高く評価した動画",
        "yt_auto_sync": "新着動画をバックグラウンドで自動ダウンロード",
        "yt_auto_sync_desc": "選択したリストを定期的に確認し、新着動画のみを自動で保存します。",
        "yt_sync_target": "監視対象リスト",
        "yt_sync_interval": "確認間隔",
        "yt_dl_now": "選択したリストを今すぐ取得",
        "best_quality": "最高画質",
        "status_loading": "モジュールを読み込み中...",
        "status_ready": "準備完了",
        "status_checking_update": "新しいバージョンを確認中...",
        "status_latest": "最新バージョンです。",
        "status_update_fail": "更新確認に失敗しました",
        "status_updating": "アップデートをダウンロード中...",
        "status_update_err": "アップデート失敗",
        "status_theme_changed": "テーマを変更しました。",
        "status_url_copied": "URLをクリップボードにコピーしました。",
        "status_no_retry": "再試行する失敗項目がありません。",
        "status_no_done": "整理する完了項目がありません。",
        "status_cleared_done": "完了項目 {n} 件をリストから整理しました。",
        "status_fetching_list": "再生リスト/チャンネルを取得中...",
        "status_no_videos": "動画が見つかりませんでした。",
        "status_cancelled": "キャンセル",
        "status_downloading": "ダウンロード中 ({done}/{total})",
        "status_building_list": "リスト作成中 ({done}/{total})",
        "status_resumed": "ダウンロード再開",
        "status_paused": "一時停止中",
        "status_cancelling": "キャンセル中...",
        "status_upgrading": "ライブラリを更新中...",
        "status_upgrade_fail": "更新失敗",
        "status_downloading_workers": "ダウンロード中 ({n}件, 同時{w}スレッド)",
        "status_all_done": "作業完了",
        "status_error": "エラー発生",
        "err_title": "エラー",
        "info_title": "案内",
        "done_title": "完了",
        "warn_busy_title": "作業中",
        "warn_busy_dl": "現在ダウンロードが進行中です。",
        "warn_busy_upgrade": "ダウンロード中は更新できません。",
        "exe_upgrade_info": "EXE版ではアプリのアップデート時にライブラリも一緒に更新されます。",
        "upgrade_done_ver": "更新完了! (yt-dlp {ver})",
        "upgrade_done": "更新完了!",
        "upgrade_fail_msg": "更新失敗:\n{m}",
        "update_notice_title": "アップデート通知",
        "update_notice_msg": "新しいバージョン({v})があります! (現在: {cur})\nGitHub Releases からダウンロードできます。",
        "update_check_title": "アップデート確認",
        "update_latest_msg": "現在最新バージョン({cur})を使用しています。",
        "update_check_fail_msg": "バージョン情報を取得できませんでした:\n{e}",
        "update_ask_msg": "新しいバージョン({v})があります。\n今すぐアップデートしますか？",
        "update_win_title": "ClipDock アップデート",
        "update_downloading_msg": "新しいバージョンをダウンロードしています...",
        "clip_invalid_title": "クリップボード",
        "clip_invalid_msg": "クリップボードに有効なURLがありません。\nURLをコピーしてからもう一度押してください。",
        "url_required_title": "URLが必要",
        "url_required_msg": "先にYouTube URLを入力してください。",
        "path_error_title": "パスエラー",
        "path_error_msg": "保存先パスが正しくありません。",
        "playlist_detected_title": "再生リスト/チャンネル検出",
        "playlist_detected_msg": "合計 {n} 本の動画が見つかりました。\nすべてダウンロードしますか？",
        "meta_done": "完了",
        "meta_waiting": "待機中",
        "meta_resumed": "再開",
        "meta_paused": "一時停止",
        "meta_cancelling": "キャンセル中...",
        "meta_cancelled": "キャンセル",
        "meta_retrying": "再試行中...",
        "meta_converting": "変換中...",
        "meta_merging": "結合中...",
        "meta_extracting_audio": "音声抽出中...",
        "meta_embedding_thumb": "サムネイル適用中...",
        "meta_converting_sub": "字幕変換中...",
        "meta_failed": "失敗",
        "btn_folder": " フォルダ",
        "btn_retry": "再試行",
        "btn_pause": "一時停止",
        "btn_resume": "再開",
        "btn_resume_space": " 再開",
        "menu_play": "動画を再生",
        "menu_reveal": "フォルダでファイルを選択",
        "menu_copy_url": "URLをコピー",
        "menu_retry": "再試行",
        "menu_remove_only": "リストから削除",
        "menu_remove_files": "リストとファイルを削除",
        "menu_clear_only": "リストのみ空にする",
        "menu_clear_files": "リスト＋保存ファイルもすべて削除",
        "menu_del_only": "リストからのみ削除",
        "menu_del_files": "リスト＋ファイルも削除",
        "theme_label": "画面テーマ",
        "theme_dark_short": "ダーク",
        "theme_light_short": "ライト",
        "btn_reset": "リセット",
        "color_picker_title": "メインテーマ色を選択",
        "btn_choose_color": "色を選択",
        "cur_ver_prefix": "現在のバージョン: ",
        "max_workers_desc": "同時ダウンロード数 (マルチスレッド)",
        "audio_only": "音声のみ",
        "toast_play": "ダウンロード項目を再生",
        "toast_done_title": "ClipDock ダウンロード完了",
        "toast_done_msg": "合計 {n} 件のダウンロードが完了しました。",
        "tray_open": "ClipDock を開く",
        "tray_quit": "終了",
    },
    "zh-CN": {
        "speed_limit_label": "下载速度限制", "filename_template_label": "文件名模板",
        "paste": " 粘贴链接", "format": "格式", "quality": "画质",
        "direct_input": "输入链接", "upgrade": " 升级", "log": " 日志",
        "clip_detected": "检测到链接: ", "dl_now": "立即下载", "close": "关闭",
        "url_hint": "YouTube 链接（多个链接请换行分隔）", "download": " 下载", "clear": "清空",
        "empty_title": "下载队列为空",
        "empty_desc": "按 Ctrl+V 粘贴链接或点击下方按钮开始。\n支持单个视频、播放列表、频道及多行输入",
        "empty_paste": " 从剪贴板下载", "empty_direct": "手动输入链接",
        "tab_all": "全部", "tab_video": "视频", "tab_audio": "音频",
        "tab_active": "进行中", "tab_done": "已完成", "tab_err": "失败",
        "pause": " 暂停", "cancel": " 取消", "clear_all": "全部删除",
        "clear_list_only": "仅清空列表", "clear_list_and_files": "清空列表 + 删除已保存文件",
        "tab_shortcuts": "快捷键", "shortcuts_title": "键盘快捷键",
        "sc_paste": "立即下载剪贴板链接", "sc_search": "搜索下载列表",
        "sc_url_bar": "打开/关闭 URL 输入栏", "sc_settings": "打开设置",
        "btn_backup": "备份", "btn_restore": "恢复",
        "search": "搜索", "retry_failed": "重试失败项", "clear_done": "清理已完成",
        "log_title": "运行日志", "save_prefix": "保存至: ",
        "settings_title": "ClipDock 设置",
        "tab_general": "常规", "tab_theme": "主题 / 颜色", "tab_adv": "高级设置", "tab_noti": "通知",
        "lang_label": "语言 (Language)",
        "auto_update": "启动时自动检查更新",
        "auto_update_desc": "从 GitHub Releases 检查最新版本。",
        "log_feature": "显示运行日志按钮",
        "log_feature_desc": "在顶部工具栏显示日志按钮。（默认: 关闭）",
        "tray_minimize": "关闭窗口时最小化到系统托盘",
        "tray_minimize_desc": "点击 X 按钮时不退出程序，而是在后台继续运行。",
        "check_update_now": "立即检查更新",
        "theme_mode": "外观模式", "dark_mode": "深色模式", "light_mode": "浅色模式",
        "accent_color": "主题强调色", "choose_color": "选择颜色...", "reset_color": "恢复默认",
        "max_workers": "同时下载线程数",
        "prefer_h264": "优先使用 H.264 编码（兼容性）",
        "prefer_h264_desc": "下载 MP4 时优先选择兼容性更广的编码。",
        "subtitles": "同时下载字幕 (SRT)",
        "subtitles_desc": "如有韩语/英语字幕，将保存为 SRT 文件。",
        "embed_thumb": "在媒体文件中嵌入封面缩略图",
        "embed_thumb_desc": "在资源管理器中显示 YouTube 缩略图作为文件封面。",
        "playlist_sub": "为播放列表/频道创建子文件夹",
        "playlist_sub_desc": "批量下载时在保存路径下自动分类整理。",
        "notify_done": "下载完成时显示通知",
        "notify_done_desc": "所有队列任务完成后显示 Windows 通知。",
        "sound_done": "完成时播放提示音",
        "sound_done_desc": "同时播放 Windows 默认提示音。",
        "tab_account": "YouTube 账号",
        "yt_link_title": "YouTube 账号关联",
        "yt_link_desc": "使用已登录浏览器的 Cookie 访问订阅内容、稍后观看和点赞视频。",
        "yt_unlinked": "未关联",
        "yt_linked_as": "已关联",
        "yt_link_btn": "关联账号",
        "yt_unlink_btn": "取消关联",
        "yt_browser_lbl": "浏览器 / Cookie",
        "yt_pick_cookie": "选择 cookies.txt",
        "yt_lib_btn": "我的媒体库",
        "yt_lib_title": "批量下载我的 YouTube 媒体库",
        "yt_target_sub": "订阅内容",
        "yt_target_wl": "稍后观看",
        "yt_target_ll": "赞过的视频",
        "yt_auto_sync": "后台自动下载新视频",
        "yt_auto_sync_desc": "定期检查所选列表并仅自动下载新发布的视频。",
        "yt_sync_target": "监控列表",
        "yt_sync_interval": "检查间隔",
        "yt_dl_now": "立即下载所选列表",
        "best_quality": "最高画质",
        "status_loading": "正在加载模块...",
        "status_ready": "准备就绪",
        "status_checking_update": "正在检查新版本...",
        "status_latest": "已是最新版本。",
        "status_update_fail": "检查更新失败",
        "status_updating": "正在下载更新...",
        "status_update_err": "更新失败",
        "status_theme_changed": "主题已更改。",
        "status_url_copied": "URL 已复制到剪贴板。",
        "status_no_retry": "没有可重试的失败项。",
        "status_no_done": "没有可清理的已完成项。",
        "status_cleared_done": "已从列表中清理 {n} 个已完成项。",
        "status_fetching_list": "正在获取播放列表/频道...",
        "status_no_videos": "未找到视频。",
        "status_cancelled": "已取消",
        "status_downloading": "下载中 ({done}/{total})",
        "status_building_list": "正在构建列表 ({done}/{total})",
        "status_resumed": "下载已恢复",
        "status_paused": "已暂停",
        "status_cancelling": "正在取消...",
        "status_upgrading": "正在升级组件...",
        "status_upgrade_fail": "升级失败",
        "status_downloading_workers": "下载中 ({n}个, {w}线程)",
        "status_all_done": "全部完成",
        "status_error": "发生错误",
        "err_title": "错误",
        "info_title": "提示",
        "done_title": "完成",
        "warn_busy_title": "忙碌",
        "warn_busy_dl": "当前正在进行下载。",
        "warn_busy_upgrade": "下载期间无法升级。",
        "exe_upgrade_info": "在 EXE 版本中，组件会随应用更新一同更新。",
        "upgrade_done_ver": "升级完成! (yt-dlp {ver})",
        "upgrade_done": "升级完成!",
        "upgrade_fail_msg": "升级失败:\n{m}",
        "update_notice_title": "更新提醒",
        "update_notice_msg": "发现新版本 ({v})! (当前: {cur})\n可前往 GitHub Releases 下载。",
        "update_check_title": "检查更新",
        "update_latest_msg": "当前已是最新版本 ({cur})。",
        "update_check_fail_msg": "无法获取版本信息:\n{e}",
        "update_ask_msg": "发现新版本 ({v})。\n是否立即更新？",
        "update_win_title": "ClipDock 更新",
        "update_downloading_msg": "正在下载新版本...",
        "clip_invalid_title": "剪贴板",
        "clip_invalid_msg": "剪贴板中没有有效的 URL。\n请复制 URL 后重试。",
        "url_required_title": "需要 URL",
        "url_required_msg": "请先输入 YouTube URL。",
        "path_error_title": "路径错误",
        "path_error_msg": "保存路径无效。",
        "playlist_detected_title": "检测到播放列表/频道",
        "playlist_detected_msg": "共发现 {n} 个视频。\n是否全部下载？",
        "meta_done": "已完成",
        "meta_waiting": "等待中",
        "meta_resumed": "已恢复",
        "meta_paused": "已暂停",
        "meta_cancelling": "正在取消...",
        "meta_cancelled": "已取消",
        "meta_retrying": "重试中...",
        "meta_converting": "转换中...",
        "meta_merging": "合并中...",
        "meta_extracting_audio": "提取音频中...",
        "meta_embedding_thumb": "嵌入封面中...",
        "meta_converting_sub": "转换字幕中...",
        "meta_failed": "失败",
        "btn_folder": " 文件夹",
        "btn_retry": "重试",
        "btn_pause": "暂停",
        "btn_resume": "继续",
        "btn_resume_space": " 继续",
        "menu_play": "播放视频",
        "menu_reveal": "在文件夹中显示",
        "menu_copy_url": "复制 URL",
        "menu_retry": "重试",
        "menu_remove_only": "从列表中移除",
        "menu_remove_files": "移除并删除文件",
        "menu_clear_only": "仅清空列表",
        "menu_clear_files": "清空列表并删除所有文件",
        "menu_del_only": "仅从列表移除",
        "menu_del_files": "移除并同时删除文件",
        "theme_label": "界面主题",
        "theme_dark_short": "深色",
        "theme_light_short": "浅色",
        "btn_reset": "重置",
        "color_picker_title": "选择主题强调色",
        "btn_choose_color": "选择颜色",
        "cur_ver_prefix": "当前版本: ",
        "max_workers_desc": "同时下载数 (多线程)",
        "audio_only": "仅音频",
        "toast_play": "播放下载项",
        "toast_done_title": "ClipDock 下载完成",
        "toast_done_msg": "已完成 {n} 个项目的下载。",
        "tray_open": "打开 ClipDock",
        "tray_quit": "退出",
    },
    "zh-TW": {
        "speed_limit_label": "下載速度限制", "filename_template_label": "檔案名稱範本",
        "paste": " 貼上連結", "format": "格式", "quality": "畫質",
        "direct_input": "輸入連結", "upgrade": " 升級", "log": " 日誌",
        "clip_detected": "偵測到連結: ", "dl_now": "立即下載", "close": "關閉",
        "url_hint": "YouTube 連結（多個連結請換行分隔）", "download": " 下載", "clear": "清除",
        "empty_title": "下載佇列為空",
        "empty_desc": "按 Ctrl+V 貼上連結或點擊下方按鈕開始。\n支援單一影片、播放清單、頻道及多行輸入",
        "empty_paste": " 從剪貼簿下載", "empty_direct": "手動輸入連結",
        "tab_all": "全部", "tab_video": "影片", "tab_audio": "音訊",
        "tab_active": "進行中", "tab_done": "已完成", "tab_err": "失敗",
        "pause": " 暫停", "cancel": " 取消", "clear_all": "全部刪除",
        "search": "搜尋", "retry_failed": "重試失敗項目", "clear_done": "清理已完成",
        "log_title": "執行日誌", "save_prefix": "儲存至: ",
        "settings_title": "ClipDock 設定",
        "tab_general": "一般", "tab_theme": "主題 / 顏色", "tab_adv": "進階設定", "tab_noti": "通知",
        "lang_label": "語言 (Language)",
        "auto_update": "啟動時自動檢查更新",
        "auto_update_desc": "從 GitHub Releases 檢查最新版本。",
        "log_feature": "顯示執行日誌按鈕",
        "log_feature_desc": "在頂部工具列顯示日誌按鈕。（預設: 關閉）",
        "tray_minimize": "關閉視窗時最小化至系統匣",
        "tray_minimize_desc": "點擊 X 按鈕時不結束程式，而在背景繼續執行。",
        "check_update_now": "立即檢查更新",
        "theme_mode": "外觀模式", "dark_mode": "深色模式", "light_mode": "淺色模式",
        "accent_color": "主題強調色", "choose_color": "選擇顏色...", "reset_color": "恢復預設",
        "max_workers": "同時下載執行緒數",
        "prefer_h264": "優先使用 H.264 編碼（相容性）",
        "prefer_h264_desc": "下載 MP4 時優先選擇相容性更廣的編碼。",
        "subtitles": "同時下載字幕 (SRT)",
        "subtitles_desc": "若有韓語/英語字幕，將儲存為 SRT 檔案。",
        "embed_thumb": "在媒體檔案中嵌入縮圖",
        "embed_thumb_desc": "在檔案總管中顯示 YouTube 縮圖作為檔案封面。",
        "playlist_sub": "為播放清單/頻道建立子資料夾",
        "playlist_sub_desc": "批次下載時在儲存路徑下自動分類整理。",
        "notify_done": "下載完成時顯示通知",
        "notify_done_desc": "所有佇列工作完成後顯示 Windows 通知。",
        "sound_done": "完成時播放提示音",
        "sound_done_desc": "同時播放 Windows 預設提示音。",
        "tab_account": "YouTube 帳號",
        "yt_link_title": "YouTube 帳號連結",
        "yt_link_desc": "使用已登入瀏覽器的 Cookie 存取訂閱內容、稍後觀看和喜歡的影片。",
        "yt_unlinked": "未連結",
        "yt_linked_as": "已連結",
        "yt_link_btn": "連結帳號",
        "yt_unlink_btn": "取消連結",
        "yt_browser_lbl": "瀏覽器 / Cookie",
        "yt_pick_cookie": "選擇 cookies.txt",
        "yt_lib_btn": "我的媒體庫",
        "yt_lib_title": "批次下載我的 YouTube 媒體庫",
        "yt_target_sub": "訂閱內容",
        "yt_target_wl": "稍後觀看",
        "yt_target_ll": "喜歡的影片",
        "yt_auto_sync": "背景自動下載新影片",
        "yt_auto_sync_desc": "定期檢查所選清單並僅自動下載新發布的影片。",
        "yt_sync_target": "監控清單",
        "yt_sync_interval": "檢查間隔",
        "yt_dl_now": "立即下載所選清單",
        "best_quality": "最高畫質",
        "status_loading": "正在載入模組...",
        "status_ready": "準備就緒",
        "status_checking_update": "正在檢查新版本...",
        "status_latest": "已是最新版本。",
        "status_update_fail": "檢查更新失敗",
        "status_updating": "正在下載更新...",
        "status_update_err": "更新失敗",
        "status_theme_changed": "主題已變更。",
        "status_url_copied": "URL 已複製到剪貼簿。",
        "status_no_retry": "沒有可重試的失敗項目。",
        "status_no_done": "沒有可清理的已完成項目。",
        "status_cleared_done": "已從清單中清理 {n} 個已完成項目。",
        "status_fetching_list": "正在取得播放清單/頻道...",
        "status_no_videos": "找不到影片。",
        "status_cancelled": "已取消",
        "status_downloading": "下載中 ({done}/{total})",
        "status_building_list": "正在建立清單 ({done}/{total})",
        "status_resumed": "下載已恢復",
        "status_paused": "已暫停",
        "status_cancelling": "正在取消...",
        "status_upgrading": "正在升級元件...",
        "status_upgrade_fail": "升級失敗",
        "status_downloading_workers": "下載中 ({n}個, {w}執行緒)",
        "status_all_done": "全部完成",
        "status_error": "發生錯誤",
        "err_title": "錯誤",
        "info_title": "提示",
        "done_title": "完成",
        "warn_busy_title": "忙碌中",
        "warn_busy_dl": "目前正在進行下載。",
        "warn_busy_upgrade": "下載期間無法升級。",
        "exe_upgrade_info": "在 EXE 版本中，元件會隨應用程式更新一同更新。",
        "upgrade_done_ver": "升級完成! (yt-dlp {ver})",
        "upgrade_done": "升級完成!",
        "upgrade_fail_msg": "升級失敗:\n{m}",
        "update_notice_title": "更新提醒",
        "update_notice_msg": "發現新版本 ({v})! (目前: {cur})\n可前往 GitHub Releases 下載。",
        "update_check_title": "檢查更新",
        "update_latest_msg": "目前已是最新版本 ({cur})。",
        "update_check_fail_msg": "無法取得版本資訊:\n{e}",
        "update_ask_msg": "發現新版本 ({v})。\n是否立即更新？",
        "update_win_title": "ClipDock 更新",
        "update_downloading_msg": "正在下載新版本...",
        "clip_invalid_title": "剪貼簿",
        "clip_invalid_msg": "剪貼簿中沒有有效的 URL。\n請複製 URL 後重試。",
        "url_required_title": "需要 URL",
        "url_required_msg": "請先輸入 YouTube URL。",
        "path_error_title": "路徑錯誤",
        "path_error_msg": "儲存路徑無效。",
        "playlist_detected_title": "偵測到播放清單/頻道",
        "playlist_detected_msg": "共發現 {n} 部影片。\n是否全部下載？",
        "meta_done": "已完成",
        "meta_waiting": "等待中",
        "meta_resumed": "已恢復",
        "meta_paused": "已暫停",
        "meta_cancelling": "正在取消...",
        "meta_cancelled": "已取消",
        "meta_retrying": "重試中...",
        "meta_converting": "轉換中...",
        "meta_merging": "合併中...",
        "meta_extracting_audio": "擷取音訊中...",
        "meta_embedding_thumb": "嵌入縮圖中...",
        "meta_converting_sub": "轉換字幕中...",
        "meta_failed": "失敗",
        "btn_folder": " 資料夾",
        "btn_retry": "重試",
        "btn_pause": "暫停",
        "btn_resume": "繼續",
        "btn_resume_space": " 繼續",
        "menu_play": "播放影片",
        "menu_reveal": "在資料夾中顯示",
        "menu_copy_url": "複製 URL",
        "menu_retry": "重試",
        "menu_remove_only": "從清單移除",
        "menu_remove_files": "移除並刪除檔案",
        "menu_clear_only": "僅清空清單",
        "menu_clear_files": "清空清單並刪除所有檔案",
        "menu_del_only": "僅從清單移除",
        "menu_del_files": "移除並同時刪除檔案",
        "theme_label": "介面主題",
        "theme_dark_short": "深色",
        "theme_light_short": "淺色",
        "btn_reset": "重設",
        "color_picker_title": "選擇主題強調色",
        "btn_choose_color": "選擇顏色",
        "cur_ver_prefix": "目前版本: ",
        "max_workers_desc": "同時下載數 (多執行緒)",
        "audio_only": "僅音訊",
        "toast_play": "播放下載項目",
        "toast_done_title": "ClipDock 下載完成",
        "toast_done_msg": "已完成 {n} 個項目的下載。",
        "tray_open": "開啟 ClipDock",
        "tray_quit": "結束",
    },
    "es": {
        "speed_limit_label": "Límite de velocidad", "filename_template_label": "Plantilla de nombre",
        "paste": " Pegar enlace", "format": "Formato", "quality": "Calidad",
        "direct_input": "Ingresar URL", "upgrade": " Actualizar", "log": " Registro",
        "clip_detected": "Enlace detectado: ", "dl_now": "Descargar ahora", "close": "Cerrar",
        "url_hint": "URLs de YouTube (una por línea)", "download": " Descargar", "clear": "Limpiar",
        "empty_title": "La cola de descargas está vacía",
        "empty_desc": "Presiona Ctrl+V para pegar un enlace o haz clic abajo.\nSoporta videos, listas de reproducción, canales y varias líneas",
        "empty_paste": " Descargar desde portapapeles", "empty_direct": "Ingresar URL manualmente",
        "tab_all": "Todo", "tab_video": "Video", "tab_audio": "Audio",
        "tab_active": "Activo", "tab_done": "Completado", "tab_err": "Fallido",
        "pause": " Pausar", "cancel": " Cancelar", "clear_all": "Borrar todo",
        "search": "Buscar", "retry_failed": "Reintentar fallidos", "clear_done": "Limpiar completados",
        "log_title": "Registro de ejecución", "save_prefix": "Guardar: ",
        "settings_title": "Configuración de ClipDock",
        "tab_general": "General", "tab_theme": "Tema / Color", "tab_adv": "Avanzado", "tab_noti": "Notificaciones",
        "lang_label": "Idioma (Language)",
        "auto_update": "Buscar actualizaciones al iniciar",
        "auto_update_desc": "Comprueba la última versión en GitHub Releases.",
        "log_feature": "Mostrar botón de registro",
        "log_feature_desc": "Muestra el botón de registro en la barra superior. (Por defecto: OFF)",
        "tray_minimize": "Minimizar a la bandeja al cerrar",
        "tray_minimize_desc": "Sigue ejecutándose en segundo plano al pulsar el botón X.",
        "check_update_now": "Buscar actualizaciones ahora",
        "theme_mode": "Apariencia", "dark_mode": "Modo oscuro", "light_mode": "Modo claro",
        "accent_color": "Color de acento", "choose_color": "Elegir color...", "reset_color": "Restablecer",
        "max_workers": "Descargas simultáneas",
        "prefer_h264": "Preferir códec H.264 (Compatibilidad)",
        "prefer_h264_desc": "Prioriza H.264 para mayor compatibilidad en MP4.",
        "subtitles": "Descargar subtítulos (SRT)",
        "subtitles_desc": "Guarda subtítulos en coreano/inglés como SRT si están disponibles.",
        "embed_thumb": "Incrustar miniatura en el archivo",
        "embed_thumb_desc": "Muestra la miniatura de YouTube como portada en el Explorador.",
        "playlist_sub": "Crear subcarpeta para listas/canales",
        "playlist_sub_desc": "Organiza las descargas por lotes dentro de la carpeta de destino.",
        "notify_done": "Mostrar notificación al finalizar",
        "notify_done_desc": "Muestra una notificación de Windows cuando terminan todas las descargas.",
        "sound_done": "Reproducir sonido de notificación",
        "sound_done_desc": "Reproduce el sonido predeterminado de Windows.",
        "tab_account": "Cuenta de YouTube",
        "yt_link_title": "Vincular cuenta de YouTube",
        "yt_link_desc": "Usa las cookies de tu navegador para acceder a Suscripciones, Ver más tarde y Me gusta.",
        "yt_unlinked": "No vinculado",
        "yt_linked_as": "Vinculado",
        "yt_link_btn": "Vincular cuenta",
        "yt_unlink_btn": "Desvincular",
        "yt_browser_lbl": "Navegador / Cookie",
        "yt_pick_cookie": "Seleccionar cookies.txt",
        "yt_lib_btn": "Mi biblioteca",
        "yt_lib_title": "Descargar mi biblioteca de YouTube",
        "yt_target_sub": "Suscripciones",
        "yt_target_wl": "Ver más tarde",
        "yt_target_ll": "Videos que me gustan",
        "yt_auto_sync": "Descarga automática en segundo plano",
        "yt_auto_sync_desc": "Revisa periódicamente la lista y descarga solo los videos nuevos.",
        "yt_sync_target": "Lista objetivo",
        "yt_sync_interval": "Intervalo",
        "yt_dl_now": "Descargar lista ahora",
        "best_quality": "Mejor",
        "status_loading": "Cargando módulos...",
        "status_ready": "Listo",
        "status_checking_update": "Buscando actualizaciones...",
        "status_latest": "Actualizado.",
        "status_update_fail": "Error al buscar actualizaciones",
        "status_updating": "Descargando actualización...",
        "status_update_err": "Error al actualizar",
        "status_theme_changed": "Tema actualizado.",
        "status_url_copied": "URL copiada al portapapeles.",
        "status_no_retry": "No hay elementos fallidos para reintentar.",
        "status_no_done": "No hay elementos completados para limpiar.",
        "status_cleared_done": "Se limpiaron {n} elementos completados.",
        "status_fetching_list": "Obteniendo lista de reproducción/canal...",
        "status_no_videos": "No se encontraron videos.",
        "status_cancelled": "Cancelado",
        "status_downloading": "Descargando ({done}/{total})",
        "status_building_list": "Creando lista ({done}/{total})",
        "status_resumed": "Descarga reanudada",
        "status_paused": "En pausa",
        "status_cancelling": "Cancelando...",
        "status_upgrading": "Actualizando librerías...",
        "status_upgrade_fail": "Error al actualizar",
        "status_downloading_workers": "Descargando ({n} elementos, {w} hilos)",
        "status_all_done": "Completado",
        "status_error": "Ocurrió un error",
        "err_title": "Error",
        "info_title": "Información",
        "done_title": "Completado",
        "warn_busy_title": "Ocupado",
        "warn_busy_dl": "Hay una descarga en curso.",
        "warn_busy_upgrade": "No se puede actualizar durante una descarga.",
        "exe_upgrade_info": "En la versión EXE, las librerías se actualizan junto con la aplicación.",
        "upgrade_done_ver": "¡Actualización completa! (yt-dlp {ver})",
        "upgrade_done": "¡Actualización completa!",
        "upgrade_fail_msg": "Error al actualizar:\n{m}",
        "update_notice_title": "Actualización disponible",
        "update_notice_msg": "¡Hay una nueva versión ({v})! (Actual: {cur})\nPuedes descargarla desde GitHub Releases.",
        "update_check_title": "Buscar actualizaciones",
        "update_latest_msg": "Estás usando la última versión ({cur}).",
        "update_check_fail_msg": "No se pudo obtener la información de versión:\n{e}",
        "update_ask_msg": "Hay una nueva versión ({v}).\n¿Actualizar ahora?",
        "update_win_title": "Actualización de ClipDock",
        "update_downloading_msg": "Descargando nueva versión...",
        "clip_invalid_title": "Portapapeles",
        "clip_invalid_msg": "No hay una URL válida en el portapapeles.\nCopia una URL e inténtalo de nuevo.",
        "url_required_title": "URL requerida",
        "url_required_msg": "Por favor, ingresa una URL de YouTube primero.",
        "path_error_title": "Error de ruta",
        "path_error_msg": "La ruta de guardado no es válida.",
        "playlist_detected_title": "Lista/Canal detectado",
        "playlist_detected_msg": "Se encontraron {n} videos.\n¿Descargarlos todos?",
        "meta_done": "Completado",
        "meta_waiting": "En espera",
        "meta_resumed": "Reanudado",
        "meta_paused": "Pausado",
        "meta_cancelling": "Cancelando...",
        "meta_cancelled": "Cancelado",
        "meta_retrying": "Reintentando...",
        "meta_converting": "Convirtiendo...",
        "meta_merging": "Combinando...",
        "meta_extracting_audio": "Extrayendo audio...",
        "meta_embedding_thumb": "Incrustando miniatura...",
        "meta_converting_sub": "Convirtiendo subtítulos...",
        "meta_failed": "Fallido",
        "btn_folder": " Carpeta",
        "btn_retry": "Reintentar",
        "btn_pause": "Pausar",
        "btn_resume": "Reanudar",
        "btn_resume_space": " Reanudar",
        "menu_play": "Reproducir video",
        "menu_reveal": "Mostrar en carpeta",
        "menu_copy_url": "Copiar URL",
        "menu_retry": "Reintentar",
        "menu_remove_only": "Quitar de la lista",
        "menu_remove_files": "Quitar y eliminar archivos",
        "menu_clear_only": "Vaciar solo la lista",
        "menu_clear_files": "Vaciar lista + eliminar todos los archivos",
        "menu_del_only": "Quitar solo de la lista",
        "menu_del_files": "Quitar + eliminar archivos",
        "theme_label": "Tema",
        "theme_dark_short": "Oscuro",
        "theme_light_short": "Claro",
        "btn_reset": "Restablecer",
        "color_picker_title": "Elegir color principal",
        "btn_choose_color": "Elegir color",
        "cur_ver_prefix": "Versión actual: ",
        "max_workers_desc": "Descargas simultáneas (Hilos)",
        "audio_only": "Solo audio",
        "toast_play": "Reproducir elemento",
        "toast_done_title": "Descarga de ClipDock completada",
        "toast_done_msg": "Se completó la descarga de {n} elemento(s).",
        "tray_open": "Abrir ClipDock",
        "tray_quit": "Salir",
    },
    "fr": {
        "speed_limit_label": "Limite de vitesse", "filename_template_label": "Modèle de nom",
        "paste": " Coller le lien", "format": "Format", "quality": "Qualité",
        "direct_input": "Saisir URL", "upgrade": " Mise à jour", "log": " Journal",
        "clip_detected": "Lien détecté : ", "dl_now": "Télécharger", "close": "Fermer",
        "url_hint": "URLs YouTube (une par ligne)", "download": " Télécharger", "clear": "Effacer",
        "empty_title": "La file de téléchargement est vide",
        "empty_desc": "Appuyez sur Ctrl+V pour coller un lien ou cliquez ci-dessous.\nPrend en charge vidéos, playlists, chaînes et plusieurs lignes",
        "empty_paste": " Télécharger depuis le presse-papiers", "empty_direct": "Saisir l'URL manuellement",
        "tab_all": "Tout", "tab_video": "Vidéo", "tab_audio": "Audio",
        "tab_active": "En cours", "tab_done": "Terminé", "tab_err": "Échoué",
        "pause": " Pause", "cancel": " Annuler", "clear_all": "Tout effacer",
        "search": "Rechercher", "retry_failed": "Réessayer", "clear_done": "Nettoyer terminés",
        "log_title": "Journal d'exécution", "save_prefix": "Enregistrer : ",
        "settings_title": "Paramètres ClipDock",
        "tab_general": "Général", "tab_theme": "Thème / Couleur", "tab_adv": "Avancé", "tab_noti": "Notifications",
        "lang_label": "Langue (Language)",
        "auto_update": "Vérifier les mises à jour au démarrage",
        "auto_update_desc": "Vérifie la dernière version sur GitHub Releases.",
        "log_feature": "Afficher le bouton Journal",
        "log_feature_desc": "Affiche le bouton Journal dans la barre d'outils. (Défaut : OFF)",
        "tray_minimize": "Réduire dans la barre d'état à la fermeture",
        "tray_minimize_desc": "Continue de fonctionner en arrière-plan lors du clic sur X.",
        "check_update_now": "Vérifier les mises à jour",
        "theme_mode": "Apparence", "dark_mode": "Mode sombre", "light_mode": "Mode clair",
        "accent_color": "Couleur d'accentuation", "choose_color": "Choisir...", "reset_color": "Réinitialiser",
        "max_workers": "Téléchargements simultanés",
        "prefer_h264": "Préférer le codec H.264 (Compatibilité)",
        "prefer_h264_desc": "Privilégie H.264 pour une meilleure compatibilité MP4.",
        "subtitles": "Télécharger les sous-titres (SRT)",
        "subtitles_desc": "Enregistre les sous-titres coréens/anglais en SRT si disponibles.",
        "embed_thumb": "Intégrer la miniature au fichier",
        "embed_thumb_desc": "Affiche la miniature YouTube comme pochette dans l'Explorateur.",
        "playlist_sub": "Créer un sous-dossier pour playlists/chaînes",
        "playlist_sub_desc": "Organise les téléchargements groupés dans le dossier de destination.",
        "notify_done": "Afficher une notification à la fin",
        "notify_done_desc": "Affiche une notification Windows lorsque tout est terminé.",
        "sound_done": "Jouer un son de notification",
        "sound_done_desc": "Joue le son de notification Windows par défaut.",
        "tab_account": "Compte YouTube",
        "yt_link_title": "Lier le compte YouTube",
        "yt_link_desc": "Utilise les cookies de votre navigateur pour accéder aux Abonnements, À regarder plus tard et Vidéos aimées.",
        "yt_unlinked": "Non lié",
        "yt_linked_as": "Lié",
        "yt_link_btn": "Lier le compte",
        "yt_unlink_btn": "Dissocier",
        "yt_browser_lbl": "Navigateur / Cookie",
        "yt_pick_cookie": "Choisir cookies.txt",
        "yt_lib_btn": "Ma bibliothèque",
        "yt_lib_title": "Télécharger ma bibliothèque YouTube",
        "yt_target_sub": "Abonnements",
        "yt_target_wl": "À regarder plus tard",
        "yt_target_ll": "Vidéos aimées",
        "yt_auto_sync": "Téléchargement auto en arrière-plan",
        "yt_auto_sync_desc": "Vérifie périodiquement la liste et télécharge uniquement les nouvelles vidéos.",
        "yt_sync_target": "Liste cible",
        "yt_sync_interval": "Intervalle",
        "yt_dl_now": "Télécharger la liste",
        "best_quality": "Meilleure",
        "status_loading": "Chargement des modules...",
        "status_ready": "Prêt",
        "status_checking_update": "Recherche de mises à jour...",
        "status_latest": "À jour.",
        "status_update_fail": "Échec de la vérification",
        "status_updating": "Téléchargement de la mise à jour...",
        "status_update_err": "Échec de la mise à jour",
        "status_theme_changed": "Thème modifié.",
        "status_url_copied": "URL copiée dans le presse-papiers.",
        "status_no_retry": "Aucun élément en échec à réessayer.",
        "status_no_done": "Aucun élément terminé à nettoyer.",
        "status_cleared_done": "{n} élément(s) terminé(s) nettoyé(s).",
        "status_fetching_list": "Récupération de la playlist/chaîne...",
        "status_no_videos": "Aucune vidéo trouvée.",
        "status_cancelled": "Annulé",
        "status_downloading": "Téléchargement ({done}/{total})",
        "status_building_list": "Création de la liste ({done}/{total})",
        "status_resumed": "Téléchargement repris",
        "status_paused": "En pause",
        "status_cancelling": "Annulation...",
        "status_upgrading": "Mise à jour des bibliothèques...",
        "status_upgrade_fail": "Échec de la mise à jour",
        "status_downloading_workers": "Téléchargement ({n} éléments, {w} fils)",
        "status_all_done": "Terminé",
        "status_error": "Erreur survenue",
        "err_title": "Erreur",
        "info_title": "Info",
        "done_title": "Terminé",
        "warn_busy_title": "Occupé",
        "warn_busy_dl": "Un téléchargement est en cours.",
        "warn_busy_upgrade": "Impossible de mettre à jour pendant un téléchargement.",
        "exe_upgrade_info": "Dans la version EXE, les bibliothèques sont mises à jour avec l'application.",
        "upgrade_done_ver": "Mise à jour terminée ! (yt-dlp {ver})",
        "upgrade_done": "Mise à jour terminée !",
        "upgrade_fail_msg": "Échec de la mise à jour :\n{m}",
        "update_notice_title": "Mise à jour disponible",
        "update_notice_msg": "Une nouvelle version ({v}) est disponible ! (Actuelle : {cur})\nTéléchargeable sur GitHub Releases.",
        "update_check_title": "Vérifier les mises à jour",
        "update_latest_msg": "Vous utilisez la dernière version ({cur}).",
        "update_check_fail_msg": "Impossible de récupérer les infos de version :\n{e}",
        "update_ask_msg": "Une nouvelle version ({v}) est disponible.\nMettre à jour maintenant ?",
        "update_win_title": "Mise à jour ClipDock",
        "update_downloading_msg": "Téléchargement de la nouvelle version...",
        "clip_invalid_title": "Presse-papiers",
        "clip_invalid_msg": "Aucune URL valide dans le presse-papiers.\nCopiez une URL et réessayez.",
        "url_required_title": "URL requise",
        "url_required_msg": "Veuillez d'abord saisir une URL YouTube.",
        "path_error_title": "Erreur de chemin",
        "path_error_msg": "Le chemin d'enregistrement est invalide.",
        "playlist_detected_title": "Playlist/Chaîne détectée",
        "playlist_detected_msg": "{n} vidéos trouvées.\nTout télécharger ?",
        "meta_done": "Terminé",
        "meta_waiting": "En attente",
        "meta_resumed": "Repris",
        "meta_paused": "En pause",
        "meta_cancelling": "Annulation...",
        "meta_cancelled": "Annulé",
        "meta_retrying": "Nouvelle tentative...",
        "meta_converting": "Conversion...",
        "meta_merging": "Fusion...",
        "meta_extracting_audio": "Extraction audio...",
        "meta_embedding_thumb": "Intégration miniature...",
        "meta_converting_sub": "Conversion sous-titres...",
        "meta_failed": "Échoué",
        "btn_folder": " Dossier",
        "btn_retry": "Réessayer",
        "btn_pause": "Pause",
        "btn_resume": "Reprendre",
        "btn_resume_space": " Reprendre",
        "menu_play": "Lire la vidéo",
        "menu_reveal": "Afficher dans le dossier",
        "menu_copy_url": "Copier l'URL",
        "menu_retry": "Réessayer",
        "menu_remove_only": "Retirer de la liste",
        "menu_remove_files": "Retirer et supprimer les fichiers",
        "menu_clear_only": "Vider la liste uniquement",
        "menu_clear_files": "Vider la liste + supprimer tous les fichiers",
        "menu_del_only": "Retirer de la liste uniquement",
        "menu_del_files": "Retirer + supprimer les fichiers",
        "theme_label": "Thème",
        "theme_dark_short": "Sombre",
        "theme_light_short": "Clair",
        "btn_reset": "Réinitialiser",
        "color_picker_title": "Choisir la couleur principale",
        "btn_choose_color": "Choisir",
        "cur_ver_prefix": "Version actuelle : ",
        "max_workers_desc": "Téléchargements simultanés (Fils)",
        "audio_only": "Audio seul",
        "toast_play": "Lire l'élément",
        "toast_done_title": "Téléchargement ClipDock terminé",
        "toast_done_msg": "Téléchargement de {n} élément(s) terminé.",
        "tray_open": "Ouvrir ClipDock",
        "tray_quit": "Quitter",
    },
    "de": {
        "speed_limit_label": "Geschwindigkeitslimit", "filename_template_label": "Dateinamensvorlage",
        "paste": " Link einfügen", "format": "Format", "quality": "Qualität",
        "direct_input": "URL eingeben", "upgrade": " Aktualisieren", "log": " Protokoll",
        "clip_detected": "Link erkannt: ", "dl_now": "Jetzt laden", "close": "Schließen",
        "url_hint": "YouTube-URLs (eine pro Zeile)", "download": " Herunterladen", "clear": "Leeren",
        "empty_title": "Download-Warteschlange ist leer",
        "empty_desc": "Drücke Strg+V zum Einfügen oder klicke unten.\nUnterstützt Videos, Playlists, Kanäle und mehrere Zeilen",
        "empty_paste": " Aus Zwischenablage laden", "empty_direct": "URL manuell eingeben",
        "tab_all": "Alle", "tab_video": "Video", "tab_audio": "Audio",
        "tab_active": "Aktiv", "tab_done": "Fertig", "tab_err": "Fehler",
        "pause": " Pause", "cancel": " Abbrechen", "clear_all": "Alle löschen",
        "search": "Suchen", "retry_failed": "Wiederholen", "clear_done": "Fertige entfernen",
        "log_title": "Ausführungsprotokoll", "save_prefix": "Speichern: ",
        "settings_title": "ClipDock Einstellungen",
        "tab_general": "Allgemein", "tab_theme": "Design / Farbe", "tab_adv": "Erweitert", "tab_noti": "Benachrichtigungen",
        "lang_label": "Sprache (Language)",
        "auto_update": "Beim Start nach Updates suchen",
        "auto_update_desc": "Prüft GitHub Releases auf die neueste Version.",
        "log_feature": "Protokoll-Schaltfläche anzeigen",
        "log_feature_desc": "Zeigt die Protokoll-Schaltfläche in der Symbolleiste. (Standard: AUS)",
        "tray_minimize": "Beim Schließen in den Infobereich minimieren",
        "tray_minimize_desc": "Läuft beim Klicken auf X im Hintergrund weiter.",
        "check_update_now": "Jetzt nach Updates suchen",
        "theme_mode": "Erscheinungsbild", "dark_mode": "Dunkelmodus", "light_mode": "Hellmodus",
        "accent_color": "Akzentfarbe", "choose_color": "Farbe wählen...", "reset_color": "Zurücksetzen",
        "max_workers": "Gleichzeitige Downloads",
        "prefer_h264": "H.264-Codec bevorzugen (Kompatibilität)",
        "prefer_h264_desc": "Bevorzugt H.264 für bessere MP4-Kompatibilität.",
        "subtitles": "Untertitel herunterladen (SRT)",
        "subtitles_desc": "Speichert koreanische/englische Untertitel als SRT-Datei.",
        "embed_thumb": "Vorschaubild in Datei einbetten",
        "embed_thumb_desc": "Zeigt das YouTube-Thumbnail als Cover im Explorer.",
        "playlist_sub": "Unterordner für Playlists/Kanäle erstellen",
        "playlist_sub_desc": "Organisiert Stapel-Downloads im Zielordner.",
        "notify_done": "Benachrichtigung bei Abschluss",
        "notify_done_desc": "Zeigt eine Windows-Benachrichtigung nach Abschluss aller Downloads.",
        "sound_done": "Benachrichtigungston abspielen",
        "sound_done_desc": "Spielt den Standard-Windows-Ton ab.",
        "tab_account": "YouTube-Konto",
        "yt_link_title": "YouTube-Konto verknüpfen",
        "yt_link_desc": "Nutzt Browser-Cookies für Abos, Später ansehen und Videos mit „Mag ich“.",
        "yt_unlinked": "Nicht verknüpft",
        "yt_linked_as": "Verknüpft",
        "yt_link_btn": "Konto verknüpfen",
        "yt_unlink_btn": "Trennen",
        "yt_browser_lbl": "Browser / Cookie",
        "yt_pick_cookie": "cookies.txt wählen",
        "yt_lib_btn": "Meine Mediathek",
        "yt_lib_title": "YouTube-Mediathek herunterladen",
        "yt_target_sub": "Abos",
        "yt_target_wl": "Später ansehen",
        "yt_target_ll": "Videos mit „Mag ich“",
        "yt_auto_sync": "Neue Videos automatisch herunterladen",
        "yt_auto_sync_desc": "Prüft regelmäßig die Liste und lädt nur neue Videos herunter.",
        "yt_sync_target": "Zielliste",
        "yt_sync_interval": "Prüfintervall",
        "yt_dl_now": "Ausgewählte Liste jetzt laden",
        "best_quality": "Beste",
        "status_loading": "Module werden geladen...",
        "status_ready": "Bereit",
        "status_checking_update": "Suche nach Updates...",
        "status_latest": "Aktuell.",
        "status_update_fail": "Update-Prüfung fehlgeschlagen",
        "status_updating": "Update wird heruntergeladen...",
        "status_update_err": "Update fehlgeschlagen",
        "status_theme_changed": "Design geändert.",
        "status_url_copied": "URL in Zwischenablage kopiert.",
        "status_no_retry": "Keine fehlgeschlagenen Elemente.",
        "status_no_done": "Keine fertigen Elemente zum Bereinigen.",
        "status_cleared_done": "{n} fertige Elemente entfernt.",
        "status_fetching_list": "Playlist/Kanal wird abgerufen...",
        "status_no_videos": "Keine Videos gefunden.",
        "status_cancelled": "Abgebrochen",
        "status_downloading": "Herunterladen ({done}/{total})",
        "status_building_list": "Liste wird erstellt ({done}/{total})",
        "status_resumed": "Download fortgesetzt",
        "status_paused": "Pausiert",
        "status_cancelling": "Wird abgebrochen...",
        "status_upgrading": "Bibliotheken werden aktualisiert...",
        "status_upgrade_fail": "Aktualisierung fehlgeschlagen",
        "status_downloading_workers": "Herunterladen ({n} Elemente, {w} Threads)",
        "status_all_done": "Fertig",
        "status_error": "Fehler aufgetreten",
        "err_title": "Fehler",
        "info_title": "Info",
        "done_title": "Fertig",
        "warn_busy_title": "Beschäftigt",
        "warn_busy_dl": "Ein Download läuft bereits.",
        "warn_busy_upgrade": "Während des Downloads nicht möglich.",
        "exe_upgrade_info": "In der EXE-Version werden Bibliotheken mit App-Updates aktualisiert.",
        "upgrade_done_ver": "Aktualisierung fertig! (yt-dlp {ver})",
        "upgrade_done": "Aktualisierung fertig!",
        "upgrade_fail_msg": "Aktualisierung fehlgeschlagen:\n{m}",
        "update_notice_title": "Update verfügbar",
        "update_notice_msg": "Neue Version ({v}) verfügbar! (Aktuell: {cur})\nAuf GitHub Releases herunterladbar.",
        "update_check_title": "Nach Updates suchen",
        "update_latest_msg": "Sie verwenden die neueste Version ({cur}).",
        "update_check_fail_msg": "Versionsinfo konnte nicht geladen werden:\n{e}",
        "update_ask_msg": "Neue Version ({v}) verfügbar.\nJetzt aktualisieren?",
        "update_win_title": "ClipDock Update",
        "update_downloading_msg": "Neue Version wird heruntergeladen...",
        "clip_invalid_title": "Zwischenablage",
        "clip_invalid_msg": "Keine gültige URL in der Zwischenablage.\nBitte URL kopieren und erneut versuchen.",
        "url_required_title": "URL erforderlich",
        "url_required_msg": "Bitte zuerst eine YouTube-URL eingeben.",
        "path_error_title": "Pfadfehler",
        "path_error_msg": "Der Speicherpfad ist ungültig.",
        "playlist_detected_title": "Playlist/Kanal erkannt",
        "playlist_detected_msg": "{n} Videos gefunden.\nAlle herunterladen?",
        "meta_done": "Fertig",
        "meta_waiting": "Wartend",
        "meta_resumed": "Fortgesetzt",
        "meta_paused": "Pausiert",
        "meta_cancelling": "Abbruch...",
        "meta_cancelled": "Abgebrochen",
        "meta_retrying": "Wiederholen...",
        "meta_converting": "Konvertieren...",
        "meta_merging": "Zusammenführen...",
        "meta_extracting_audio": "Audio extrahieren...",
        "meta_embedding_thumb": "Vorschaubild einbetten...",
        "meta_converting_sub": "Untertitel konvertieren...",
        "meta_failed": "Fehler",
        "btn_folder": " Ordner",
        "btn_retry": "Wiederholen",
        "btn_pause": "Pause",
        "btn_resume": "Fortsetzen",
        "btn_resume_space": " Fortsetzen",
        "menu_play": "Video abspielen",
        "menu_reveal": "Im Ordner anzeigen",
        "menu_copy_url": "URL kopieren",
        "menu_retry": "Wiederholen",
        "menu_remove_only": "Aus Liste entfernen",
        "menu_remove_files": "Entfernen & Dateien löschen",
        "menu_clear_only": "Nur Liste leeren",
        "menu_clear_files": "Liste leeren + alle Dateien löschen",
        "menu_del_only": "Nur aus Liste entfernen",
        "menu_del_files": "Entfernen + Dateien löschen",
        "theme_label": "Design",
        "theme_dark_short": "Dunkel",
        "theme_light_short": "Hell",
        "btn_reset": "Zurücksetzen",
        "color_picker_title": "Akzentfarbe wählen",
        "btn_choose_color": "Farbe wählen",
        "cur_ver_prefix": "Aktuelle Version: ",
        "max_workers_desc": "Gleichzeitige Downloads (Threads)",
        "audio_only": "Nur Audio",
        "toast_play": "Element abspielen",
        "toast_done_title": "ClipDock Download fertig",
        "toast_done_msg": "{n} Element(e) heruntergeladen.",
        "tray_open": "ClipDock öffnen",
        "tray_quit": "Beenden",
    },
    "pt": {
        "speed_limit_label": "Limite de velocidade", "filename_template_label": "Modelo de nome",
        "paste": " Colar link", "format": "Formato", "quality": "Qualidade",
        "direct_input": "Inserir URL", "upgrade": " Atualizar", "log": " Registro",
        "clip_detected": "Link detectado: ", "dl_now": "Baixar agora", "close": "Fechar",
        "url_hint": "URLs do YouTube (uma por linha)", "download": " Baixar", "clear": "Limpar",
        "empty_title": "A fila de downloads está vazia",
        "empty_desc": "Pressione Ctrl+V para colar um link ou clique abaixo.\nSuporta vídeos, playlists, canais e várias linhas",
        "empty_paste": " Baixar da área de transferência", "empty_direct": "Inserir URL manualmente",
        "tab_all": "Tudo", "tab_video": "Vídeo", "tab_audio": "Áudio",
        "tab_active": "Ativo", "tab_done": "Concluído", "tab_err": "Falhou",
        "pause": " Pausar", "cancel": " Cancelar", "clear_all": "Limpar tudo",
        "search": "Buscar", "retry_failed": "Tentar novamente", "clear_done": "Limpar concluídos",
        "log_title": "Registro de execução", "save_prefix": "Salvar: ",
        "settings_title": "Configurações do ClipDock",
        "tab_general": "Geral", "tab_theme": "Tema / Cor", "tab_adv": "Avançado", "tab_noti": "Notificações",
        "lang_label": "Idioma (Language)",
        "auto_update": "Verificar atualizações ao iniciar",
        "auto_update_desc": "Verifica a versão mais recente no GitHub Releases.",
        "log_feature": "Mostrar botão de registro",
        "log_feature_desc": "Exibe o botão de registro na barra superior. (Padrão: OFF)",
        "tray_minimize": "Minimizar para a bandeja ao fechar",
        "tray_minimize_desc": "Continua em segundo plano ao clicar no botão X.",
        "check_update_now": "Verificar atualizações agora",
        "theme_mode": "Aparência", "dark_mode": "Modo escuro", "light_mode": "Modo claro",
        "accent_color": "Cor de destaque", "choose_color": "Escolher cor...", "reset_color": "Redefinir",
        "max_workers": "Downloads simultâneos",
        "prefer_h264": "Preferir codec H.264 (Compatibilidade)",
        "prefer_h264_desc": "Prioriza H.264 para maior compatibilidade em MP4.",
        "subtitles": "Baixar legendas (SRT)",
        "subtitles_desc": "Salva legendas em coreano/inglês como SRT se disponíveis.",
        "embed_thumb": "Incorporar miniatura no arquivo",
        "embed_thumb_desc": "Mostra a miniatura do YouTube como capa no Explorador.",
        "playlist_sub": "Criar subpasta para playlists/canais",
        "playlist_sub_desc": "Organiza downloads em lote dentro da pasta de destino.",
        "notify_done": "Mostrar notificação ao concluir",
        "notify_done_desc": "Exibe uma notificação do Windows quando tudo terminar.",
        "sound_done": "Reproduzir som de notificação",
        "sound_done_desc": "Reproduz o som padrão do Windows.",
        "tab_account": "Conta do YouTube",
        "yt_link_title": "Vincular conta do YouTube",
        "yt_link_desc": "Usa os cookies do navegador para acessar Inscrições, Assistir mais tarde e Vídeos curtidos.",
        "yt_unlinked": "Não vinculado",
        "yt_linked_as": "Vinculado",
        "yt_link_btn": "Vincular conta",
        "yt_unlink_btn": "Desvincular",
        "yt_browser_lbl": "Navegador / Cookie",
        "yt_pick_cookie": "Selecionar cookies.txt",
        "yt_lib_btn": "Minha biblioteca",
        "yt_lib_title": "Baixar minha biblioteca do YouTube",
        "yt_target_sub": "Inscrições",
        "yt_target_wl": "Assistir mais tarde",
        "yt_target_ll": "Vídeos marcados com Gostei",
        "yt_auto_sync": "Download automático em segundo plano",
        "yt_auto_sync_desc": "Verifica periodicamente a lista e baixa apenas novos vídeos.",
        "yt_sync_target": "Lista alvo",
        "yt_sync_interval": "Intervalo",
        "yt_dl_now": "Baixar lista agora",
        "best_quality": "Melhor",
        "status_loading": "Carregando módulos...",
        "status_ready": "Pronto",
        "status_checking_update": "Verificando atualizações...",
        "status_latest": "Atualizado.",
        "status_update_fail": "Falha ao verificar atualizações",
        "status_updating": "Baixando atualização...",
        "status_update_err": "Falha na atualização",
        "status_theme_changed": "Tema alterado.",
        "status_url_copied": "URL copiada para a área de transferência.",
        "status_no_retry": "Nenhum item com falha para tentar novamente.",
        "status_no_done": "Nenhum item concluído para limpar.",
        "status_cleared_done": "{n} item(ns) concluído(s) limpo(s).",
        "status_fetching_list": "Obtendo playlist/canal...",
        "status_no_videos": "Nenhum vídeo encontrado.",
        "status_cancelled": "Cancelado",
        "status_downloading": "Baixando ({done}/{total})",
        "status_building_list": "Montando lista ({done}/{total})",
        "status_resumed": "Download retomado",
        "status_paused": "Pausado",
        "status_cancelling": "Cancelando...",
        "status_upgrading": "Atualizando bibliotecas...",
        "status_upgrade_fail": "Falha ao atualizar",
        "status_downloading_workers": "Baixando ({n} itens, {w} threads)",
        "status_all_done": "Concluído",
        "status_error": "Ocorreu um erro",
        "err_title": "Erro",
        "info_title": "Info",
        "done_title": "Concluído",
        "warn_busy_title": "Ocupado",
        "warn_busy_dl": "Um download está em andamento.",
        "warn_busy_upgrade": "Não é possível atualizar durante o download.",
        "exe_upgrade_info": "Na versão EXE, as bibliotecas são atualizadas junto com o app.",
        "upgrade_done_ver": "Atualização concluída! (yt-dlp {ver})",
        "upgrade_done": "Atualização concluída!",
        "upgrade_fail_msg": "Falha na atualização:\n{m}",
        "update_notice_title": "Atualização disponível",
        "update_notice_msg": "Nova versão ({v}) disponível! (Atual: {cur})\nBaixe no GitHub Releases.",
        "update_check_title": "Verificar atualizações",
        "update_latest_msg": "Você está usando a versão mais recente ({cur}).",
        "update_check_fail_msg": "Falha ao obter informações da versão:\n{e}",
        "update_ask_msg": "Nova versão ({v}) disponível.\nAtualizar agora?",
        "update_win_title": "Atualização do ClipDock",
        "update_downloading_msg": "Baixando nova versão...",
        "clip_invalid_title": "Área de transferência",
        "clip_invalid_msg": "Nenhuma URL válida na área de transferência.\nCopie uma URL e tente novamente.",
        "url_required_title": "URL necessária",
        "url_required_msg": "Insira uma URL do YouTube primeiro.",
        "path_error_title": "Erro de caminho",
        "path_error_msg": "O caminho de salvamento é inválido.",
        "playlist_detected_title": "Playlist/Canal detectado",
        "playlist_detected_msg": "{n} vídeos encontrados.\nBaixar todos?",
        "meta_done": "Concluído",
        "meta_waiting": "Aguardando",
        "meta_resumed": "Retomado",
        "meta_paused": "Pausado",
        "meta_cancelling": "Cancelando...",
        "meta_cancelled": "Cancelado",
        "meta_retrying": "Tentando novamente...",
        "meta_converting": "Convertendo...",
        "meta_merging": "Mesclando...",
        "meta_extracting_audio": "Extraindo áudio...",
        "meta_embedding_thumb": "Incorporando miniatura...",
        "meta_converting_sub": "Convertendo legendas...",
        "meta_failed": "Falhou",
        "btn_folder": " Pasta",
        "btn_retry": "Tentar novamente",
        "btn_pause": "Pausar",
        "btn_resume": "Retomar",
        "btn_resume_space": " Retomar",
        "menu_play": "Reproduzir vídeo",
        "menu_reveal": "Mostrar na pasta",
        "menu_copy_url": "Copiar URL",
        "menu_retry": "Tentar novamente",
        "menu_remove_only": "Remover da lista",
        "menu_remove_files": "Remover e excluir arquivos",
        "menu_clear_only": "Limpar apenas a lista",
        "menu_clear_files": "Limpar lista + excluir todos os arquivos",
        "menu_del_only": "Remover apenas da lista",
        "menu_del_files": "Remover + excluir arquivos",
        "theme_label": "Tema",
        "theme_dark_short": "Escuro",
        "theme_light_short": "Claro",
        "btn_reset": "Redefinir",
        "color_picker_title": "Escolher cor principal",
        "btn_choose_color": "Escolher cor",
        "cur_ver_prefix": "Versão atual: ",
        "max_workers_desc": "Downloads simultâneos (Threads)",
        "audio_only": "Somente áudio",
        "toast_play": "Reproduzir item",
        "toast_done_title": "Download do ClipDock concluído",
        "toast_done_msg": "Download de {n} item(ns) concluído.",
        "tray_open": "Abrir ClipDock",
        "tray_quit": "Sair",
    },
    "ru": {
        "speed_limit_label": "Ограничение скорости", "filename_template_label": "Шаблон имени файла",
        "paste": " Вставить ссылку", "format": "Формат", "quality": "Качество",
        "direct_input": "Ввести URL", "upgrade": " Обновить", "log": " Журнал",
        "clip_detected": "Найдена ссылка: ", "dl_now": "Скачать сейчас", "close": "Закрыть",
        "url_hint": "Ссылки YouTube (по одной в строке)", "download": " Скачать", "clear": "Очистить",
        "empty_title": "Очередь загрузок пуста",
        "empty_desc": "Нажмите Ctrl+V, чтобы вставить ссылку, или кнопку ниже.\nПоддержка видео, плейлистов, каналов и нескольких строк",
        "empty_paste": " Скачать из буфера обмена", "empty_direct": "Ввести URL вручную",
        "tab_all": "Все", "tab_video": "Видео", "tab_audio": "Аудио",
        "tab_active": "Активные", "tab_done": "Готово", "tab_err": "Ошибки",
        "pause": " Пауза", "cancel": " Отмена", "clear_all": "Удалить все",
        "search": "Поиск", "retry_failed": "Повторить", "clear_done": "Очистить готовые",
        "log_title": "Журнал выполнения", "save_prefix": "Папка: ",
        "settings_title": "Настройки ClipDock",
        "tab_general": "Общие", "tab_theme": "Тема / Цвет", "tab_adv": "Дополнительно", "tab_noti": "Уведомления",
        "lang_label": "Язык (Language)",
        "auto_update": "Проверять обновления при запуске",
        "auto_update_desc": "Проверяет последнюю версию на GitHub Releases.",
        "log_feature": "Показывать кнопку журнала",
        "log_feature_desc": "Показывает кнопку журнала на верхней панели. (По умолч.: ВЫКЛ)",
        "tray_minimize": "Сворачивать в трей при закрытии",
        "tray_minimize_desc": "Продолжает работу в фоне при нажатии кнопки X.",
        "check_update_now": "Проверить обновления сейчас",
        "theme_mode": "Оформление", "dark_mode": "Тёмная тема", "light_mode": "Светлая тема",
        "accent_color": "Акцентный цвет", "choose_color": "Выбрать цвет...", "reset_color": "Сбросить",
        "max_workers": "Одновременных загрузок",
        "prefer_h264": "Предпочитать кодек H.264 (совместимость)",
        "prefer_h264_desc": "Приоритет H.264 для лучшей совместимости MP4.",
        "subtitles": "Скачивать субтитры (SRT)",
        "subtitles_desc": "Сохраняет корейские/английские субтитры в SRT при наличии.",
        "embed_thumb": "Встраивать обложку в файл",
        "embed_thumb_desc": "Показывает миниатюру YouTube как обложку в Проводнике.",
        "playlist_sub": "Создавать подпапку для плейлистов/каналов",
        "playlist_sub_desc": "Упорядочивает пакетные загрузки в папке сохранения.",
        "notify_done": "Уведомление по завершении",
        "notify_done_desc": "Показывает уведомление Windows после завершения всех загрузок.",
        "sound_done": "Звук уведомления",
        "sound_done_desc": "Воспроизводит стандартный звук Windows.",
        "tab_account": "Аккаунт YouTube",
        "yt_link_title": "Привязка аккаунта YouTube",
        "yt_link_desc": "Использует cookies браузера для доступа к Подпискам, Смотреть позже и Понравившимся.",
        "yt_unlinked": "Не привязан",
        "yt_linked_as": "Привязан",
        "yt_link_btn": "Привязать",
        "yt_unlink_btn": "Отвязать",
        "yt_browser_lbl": "Браузер / Cookie",
        "yt_pick_cookie": "Выбрать cookies.txt",
        "yt_lib_btn": "Моя библиотека",
        "yt_lib_title": "Скачать мою библиотеку YouTube",
        "yt_target_sub": "Подписки",
        "yt_target_wl": "Смотреть позже",
        "yt_target_ll": "Понравившиеся",
        "yt_auto_sync": "Автозагрузка новых видео в фоне",
        "yt_auto_sync_desc": "Периодически проверяет список и скачивает только новые видео.",
        "yt_sync_target": "Целевой список",
        "yt_sync_interval": "Интервал",
        "yt_dl_now": "Скачать выбранный список",
        "best_quality": "Лучшее",
        "status_loading": "Загрузка модулей...",
        "status_ready": "Готово",
        "status_checking_update": "Проверка обновлений...",
        "status_latest": "Установлена последняя версия.",
        "status_update_fail": "Ошибка проверки обновлений",
        "status_updating": "Загрузка обновления...",
        "status_update_err": "Ошибка обновления",
        "status_theme_changed": "Тема изменена.",
        "status_url_copied": "URL скопирован в буфер обмена.",
        "status_no_retry": "Нет элементов с ошибками для повтора.",
        "status_no_done": "Нет завершенных элементов для очистки.",
        "status_cleared_done": "Очищено {n} завершенных элементов.",
        "status_fetching_list": "Получение плейлиста/канала...",
        "status_no_videos": "Видео не найдены.",
        "status_cancelled": "Отменено",
        "status_downloading": "Загрузка ({done}/{total})",
        "status_building_list": "Создание списка ({done}/{total})",
        "status_resumed": "Загрузка возобновлена",
        "status_paused": "Приостановлено",
        "status_cancelling": "Отмена...",
        "status_upgrading": "Обновление библиотек...",
        "status_upgrade_fail": "Ошибка обновления",
        "status_downloading_workers": "Загрузка ({n} шт., {w} потоков)",
        "status_all_done": "Готово",
        "status_error": "Произошла ошибка",
        "err_title": "Ошибка",
        "info_title": "Информация",
        "done_title": "Готово",
        "warn_busy_title": "Занято",
        "warn_busy_dl": "Сейчас идет загрузка.",
        "warn_busy_upgrade": "Невозможно обновить во время загрузки.",
        "exe_upgrade_info": "В EXE-версии библиотеки обновляются вместе с приложением.",
        "upgrade_done_ver": "Обновление завершено! (yt-dlp {ver})",
        "upgrade_done": "Обновление завершено!",
        "upgrade_fail_msg": "Ошибка обновления:\n{m}",
        "update_notice_title": "Доступно обновление",
        "update_notice_msg": "Доступна новая версия ({v})! (Текущая: {cur})\nМожно скачать на GitHub Releases.",
        "update_check_title": "Проверка обновлений",
        "update_latest_msg": "У вас последняя версия ({cur}).",
        "update_check_fail_msg": "Не удалось получить данные о версии:\n{e}",
        "update_ask_msg": "Доступна новая версия ({v}).\nОбновить сейчас?",
        "update_win_title": "Обновление ClipDock",
        "update_downloading_msg": "Загрузка новой версии...",
        "clip_invalid_title": "Буфер обмена",
        "clip_invalid_msg": "В буфере обмена нет корректного URL.\nСкопируйте URL и повторите попытку.",
        "url_required_title": "Требуется URL",
        "url_required_msg": "Сначала введите URL YouTube.",
        "path_error_title": "Ошибка пути",
        "path_error_msg": "Неверный путь сохранения.",
        "playlist_detected_title": "Обнаружен плейлист/канал",
        "playlist_detected_msg": "Найдено {n} видео.\nСкачать все?",
        "meta_done": "Готово",
        "meta_waiting": "Ожидание",
        "meta_resumed": "Возобновлено",
        "meta_paused": "Пауза",
        "meta_cancelling": "Отмена...",
        "meta_cancelled": "Отменено",
        "meta_retrying": "Повтор...",
        "meta_converting": "Конвертация...",
        "meta_merging": "Объединение...",
        "meta_extracting_audio": "Извлечение аудио...",
        "meta_embedding_thumb": "Встраивание обложки...",
        "meta_converting_sub": "Конвертация субтитров...",
        "meta_failed": "Ошибка",
        "btn_folder": " Папка",
        "btn_retry": "Повтор",
        "btn_pause": "Пауза",
        "btn_resume": "Продолжить",
        "btn_resume_space": " Продолжить",
        "menu_play": "Воспроизвести видео",
        "menu_reveal": "Показать в папке",
        "menu_copy_url": "Копировать URL",
        "menu_retry": "Повторить",
        "menu_remove_only": "Удалить из списка",
        "menu_remove_files": "Удалить и стереть файлы",
        "menu_clear_only": "Очистить только список",
        "menu_clear_files": "Очистить список + удалить все файлы",
        "menu_del_only": "Удалить только из списка",
        "menu_del_files": "Удалить + стереть файлы",
        "theme_label": "Тема",
        "theme_dark_short": "Тёмная",
        "theme_light_short": "Светлая",
        "btn_reset": "Сброс",
        "color_picker_title": "Выбор основного цвета",
        "btn_choose_color": "Выбрать цвет",
        "cur_ver_prefix": "Текущая версия: ",
        "max_workers_desc": "Одновременных загрузок (Потоки)",
        "audio_only": "Только аудио",
        "toast_play": "Воспроизвести",
        "toast_done_title": "Загрузка ClipDock завершена",
        "toast_done_msg": "Завершена загрузка {n} элементов.",
        "tray_open": "Открыть ClipDock",
        "tray_quit": "Выход",
    },
    "vi": {
        "speed_limit_label": "Giới hạn tốc độ", "filename_template_label": "Mẫu tên tệp",
        "paste": " Dán liên kết", "format": "Định dạng", "quality": "Chất lượng",
        "direct_input": "Nhập URL", "upgrade": " Nâng cấp", "log": " Nhật ký",
        "clip_detected": "Đã phát hiện liên kết: ", "dl_now": "Tải ngay", "close": "Đóng",
        "url_hint": "URL YouTube (mỗi dòng một liên kết)", "download": " Tải xuống", "clear": "Xóa",
        "empty_title": "Hàng đợi tải xuống trống",
        "empty_desc": "Nhấn Ctrl+V để dán liên kết hoặc nhấp vào nút bên dưới.\nHỗ trợ video đơn, danh sách phát, kênh và nhiều dòng",
        "empty_paste": " Tải từ bảng nhớ tạm", "empty_direct": "Nhập URL thủ công",
        "tab_all": "Tất cả", "tab_video": "Video", "tab_audio": "Âm thanh",
        "tab_active": "Đang tải", "tab_done": "Hoàn tất", "tab_err": "Thất bại",
        "pause": " Tạm dừng", "cancel": " Hủy", "clear_all": "Xóa tất cả",
        "search": "Tìm kiếm", "retry_failed": "Thử lại mục lỗi", "clear_done": "Dọn mục xong",
        "log_title": "Nhật ký thực thi", "save_prefix": "Lưu: ",
        "settings_title": "Cài đặt ClipDock",
        "tab_general": "Chung", "tab_theme": "Giao diện / Màu", "tab_adv": "Nâng cao", "tab_noti": "Thông báo",
        "lang_label": "Ngôn ngữ (Language)",
        "auto_update": "Tự động kiểm tra cập nhật khi mở",
        "auto_update_desc": "Kiểm tra phiên bản mới nhất trên GitHub Releases.",
        "log_feature": "Hiển thị nút Nhật ký",
        "log_feature_desc": "Hiển thị nút Nhật ký trên thanh công cụ. (Mặc định: TẮT)",
        "tray_minimize": "Thu nhỏ xuống khay hệ thống khi đóng",
        "tray_minimize_desc": "Tiếp tục chạy nền khi nhấn nút X.",
        "check_update_now": "Kiểm tra cập nhật ngay",
        "theme_mode": "Giao diện", "dark_mode": "Chế độ tối", "light_mode": "Chế độ sáng",
        "accent_color": "Màu nhấn", "choose_color": "Chọn màu...", "reset_color": "Đặt lại mặc định",
        "max_workers": "Số luồng tải đồng thời",
        "prefer_h264": "Ưu tiên codec H.264 (Tương thích)",
        "prefer_h264_desc": "Ưu tiên H.264 để tương thích tốt hơn khi tải MP4.",
        "subtitles": "Tải phụ đề (SRT)",
        "subtitles_desc": "Lưu phụ đề tiếng Hàn/Anh dưới dạng SRT nếu có.",
        "embed_thumb": "Nhúng ảnh thu nhỏ vào tệp",
        "embed_thumb_desc": "Hiển thị ảnh thu nhỏ YouTube làm ảnh bìa trong Explorer.",
        "playlist_sub": "Tạo thư mục con cho danh sách phát/kênh",
        "playlist_sub_desc": "Sắp xếp các tệp tải hàng loạt trong thư mục lưu.",
        "notify_done": "Hiện thông báo khi hoàn tất",
        "notify_done_desc": "Hiển thị thông báo Windows khi tất cả tải xong.",
        "sound_done": "Phát âm thanh thông báo",
        "sound_done_desc": "Phát âm thanh thông báo mặc định của Windows.",
        "tab_account": "Tài khoản YouTube",
        "yt_link_title": "Liên kết tài khoản YouTube",
        "yt_link_desc": "Dùng cookie trình duyệt đã đăng nhập để truy cập Kênh đăng ký, Xem sau và Video đã thích.",
        "yt_unlinked": "Chưa liên kết",
        "yt_linked_as": "Đã liên kết",
        "yt_link_btn": "Liên kết",
        "yt_unlink_btn": "Hủy liên kết",
        "yt_browser_lbl": "Trình duyệt / Cookie",
        "yt_pick_cookie": "Chọn cookies.txt",
        "yt_lib_btn": "Thư viện của tôi",
        "yt_lib_title": "Tải hàng loạt thư viện YouTube",
        "yt_target_sub": "Kênh đăng ký",
        "yt_target_wl": "Xem sau",
        "yt_target_ll": "Video đã thích",
        "yt_auto_sync": "Tự động tải video mới ở chế độ nền",
        "yt_auto_sync_desc": "Định kỳ kiểm tra danh sách đã chọn và chỉ tải video mới.",
        "yt_sync_target": "Danh sách theo dõi",
        "yt_sync_interval": "Chu kỳ kiểm tra",
        "yt_dl_now": "Tải danh sách đã chọn ngay",
        "best_quality": "Tốt nhất",
        "status_loading": "Đang tải mô-đun...",
        "status_ready": "Sẵn sàng",
        "status_checking_update": "Đang kiểm tra cập nhật...",
        "status_latest": "Đã là bản mới nhất.",
        "status_update_fail": "Kiểm tra cập nhật thất bại",
        "status_updating": "Đang tải bản cập nhật...",
        "status_update_err": "Cập nhật thất bại",
        "status_theme_changed": "Đã đổi giao diện.",
        "status_url_copied": "Đã sao chép URL vào bảng nhớ tạm.",
        "status_no_retry": "Không có mục lỗi để thử lại.",
        "status_no_done": "Không có mục đã xong để dọn.",
        "status_cleared_done": "Đã dọn {n} mục đã xong.",
        "status_fetching_list": "Đang lấy danh sách phát/kênh...",
        "status_no_videos": "Không tìm thấy video nào.",
        "status_cancelled": "Đã hủy",
        "status_downloading": "Đang tải ({done}/{total})",
        "status_building_list": "Đang tạo danh sách ({done}/{total})",
        "status_resumed": "Đã tiếp tục tải",
        "status_paused": "Đã tạm dừng",
        "status_cancelling": "Đang hủy...",
        "status_upgrading": "Đang nâng cấp thư viện...",
        "status_upgrade_fail": "Nâng cấp thất bại",
        "status_downloading_workers": "Đang tải ({n} mục, {w} luồng)",
        "status_all_done": "Hoàn tất",
        "status_error": "Đã xảy ra lỗi",
        "err_title": "Lỗi",
        "info_title": "Thông báo",
        "done_title": "Hoàn tất",
        "warn_busy_title": "Đang bận",
        "warn_busy_dl": "Hiện đang có quá trình tải xuống.",
        "warn_busy_upgrade": "Không thể nâng cấp khi đang tải.",
        "exe_upgrade_info": "Ở bản EXE, thư viện được cập nhật cùng với ứng dụng.",
        "upgrade_done_ver": "Nâng cấp hoàn tất! (yt-dlp {ver})",
        "upgrade_done": "Nâng cấp hoàn tất!",
        "upgrade_fail_msg": "Nâng cấp thất bại:\n{m}",
        "update_notice_title": "Có bản cập nhật",
        "update_notice_msg": "Đã có phiên bản mới ({v})! (Hiện tại: {cur})\nCó thể tải tại GitHub Releases.",
        "update_check_title": "Kiểm tra cập nhật",
        "update_latest_msg": "Bạn đang dùng phiên bản mới nhất ({cur}).",
        "update_check_fail_msg": "Không thể lấy thông tin phiên bản:\n{e}",
        "update_ask_msg": "Đã có phiên bản mới ({v}).\nCập nhật ngay?",
        "update_win_title": "Cập nhật ClipDock",
        "update_downloading_msg": "Đang tải phiên bản mới...",
        "clip_invalid_title": "Bảng nhớ tạm",
        "clip_invalid_msg": "Không có URL hợp lệ trong bảng nhớ tạm.\nVui lòng sao chép URL và thử lại.",
        "url_required_title": "Cần URL",
        "url_required_msg": "Vui lòng nhập URL YouTube trước.",
        "path_error_title": "Lỗi đường dẫn",
        "path_error_msg": "Đường dẫn lưu không hợp lệ.",
        "playlist_detected_title": "Phát hiện danh sách phát/kênh",
        "playlist_detected_msg": "Tìm thấy {n} video.\nTải tất cả?",
        "meta_done": "Hoàn tất",
        "meta_waiting": "Đang chờ",
        "meta_resumed": "Đã tiếp tục",
        "meta_paused": "Tạm dừng",
        "meta_cancelling": "Đang hủy...",
        "meta_cancelled": "Đã hủy",
        "meta_retrying": "Đang thử lại...",
        "meta_converting": "Đang chuyển đổi...",
        "meta_merging": "Đang ghép...",
        "meta_extracting_audio": "Đang trích xuất âm thanh...",
        "meta_embedding_thumb": "Đang nhúng ảnh thu nhỏ...",
        "meta_converting_sub": "Đang chuyển phụ đề...",
        "meta_failed": "Thất bại",
        "btn_folder": " Thư mục",
        "btn_retry": "Thử lại",
        "btn_pause": "Tạm dừng",
        "btn_resume": "Tiếp tục",
        "btn_resume_space": " Tiếp tục",
        "menu_play": "Phát video",
        "menu_reveal": "Hiển thị trong thư mục",
        "menu_copy_url": "Sao chép URL",
        "menu_retry": "Thử lại",
        "menu_remove_only": "Xóa khỏi danh sách",
        "menu_remove_files": "Xóa & xóa tệp",
        "menu_clear_only": "Chỉ xóa danh sách",
        "menu_clear_files": "Xóa danh sách + xóa tất cả tệp",
        "menu_del_only": "Chỉ xóa khỏi danh sách",
        "menu_del_files": "Xóa + xóa tệp",
        "theme_label": "Giao diện",
        "theme_dark_short": "Tối",
        "theme_light_short": "Sáng",
        "btn_reset": "Đặt lại",
        "color_picker_title": "Chọn màu chủ đạo",
        "btn_choose_color": "Chọn màu",
        "cur_ver_prefix": "Phiên bản hiện tại: ",
        "max_workers_desc": "Số luồng tải đồng thời",
        "audio_only": "Chỉ âm thanh",
        "toast_play": "Phát mục đã tải",
        "toast_done_title": "ClipDock tải xuống hoàn tất",
        "toast_done_msg": "Đã tải xong {n} mục.",
        "tray_open": "Mở ClipDock",
        "tray_quit": "Thoát",
    },
    "id": {
        "speed_limit_label": "Batas kecepatan", "filename_template_label": "Templat nama file",
        "paste": " Tempel Tautan", "format": "Format", "quality": "Kualitas",
        "direct_input": "Masukkan URL", "upgrade": " Tingkatkan", "log": " Log",
        "clip_detected": "Tautan terdeteksi: ", "dl_now": "Unduh Sekarang", "close": "Tutup",
        "url_hint": "URL YouTube (satu per baris)", "download": " Unduh", "clear": "Bersihkan",
        "empty_title": "Antrean unduhan kosong",
        "empty_desc": "Tekan Ctrl+V untuk menempel tautan atau klik tombol di bawah.\nMendukung video tunggal, playlist, saluran, dan banyak baris",
        "empty_paste": " Unduh dari Papan Klip", "empty_direct": "Masukkan URL Manual",
        "tab_all": "Semua", "tab_video": "Video", "tab_audio": "Audio",
        "tab_active": "Aktif", "tab_done": "Selesai", "tab_err": "Gagal",
        "pause": " Jeda", "cancel": " Batal", "clear_all": "Hapus Semua",
        "search": "Cari", "retry_failed": "Ulangi yang Gagal", "clear_done": "Bersihkan Selesai",
        "log_title": "Log Eksekusi", "save_prefix": "Simpan: ",
        "settings_title": "Pengaturan ClipDock",
        "tab_general": "Umum", "tab_theme": "Tema / Warna", "tab_adv": "Lanjutan", "tab_noti": "Notifikasi",
        "lang_label": "Bahasa (Language)",
        "auto_update": "Periksa pembaruan saat mulai",
        "auto_update_desc": "Memeriksa versi terbaru di GitHub Releases.",
        "log_feature": "Tampilkan tombol Log",
        "log_feature_desc": "Menampilkan tombol Log di bilah alat atas. (Default: OFF)",
        "tray_minimize": "Perkecil ke baki sistem saat ditutup",
        "tray_minimize_desc": "Tetap berjalan di latar belakang saat tombol X diklik.",
        "check_update_now": "Periksa Pembaruan Sekarang",
        "theme_mode": "Tampilan", "dark_mode": "Mode Gelap", "light_mode": "Mode Terang",
        "accent_color": "Warna Aksen", "choose_color": "Pilih Warna...", "reset_color": "Reset Default",
        "max_workers": "Unduhan Bersamaan",
        "prefer_h264": "Utamakan codec H.264 (Kompatibilitas)",
        "prefer_h264_desc": "Mengutamakan H.264 untuk kompatibilitas MP4 yang lebih luas.",
        "subtitles": "Unduh Subtitle (SRT)",
        "subtitles_desc": "Menyimpan subtitle Korea/Inggris sebagai file SRT jika tersedia.",
        "embed_thumb": "Sematkan thumbnail ke file media",
        "embed_thumb_desc": "Menampilkan thumbnail YouTube sebagai sampul file di Explorer.",
        "playlist_sub": "Buat subfolder untuk playlist/saluran",
        "playlist_sub_desc": "Mengatur unduhan massal di bawah folder penyimpanan.",
        "notify_done": "Tampilkan notifikasi saat selesai",
        "notify_done_desc": "Menampilkan notifikasi Windows saat semua unduhan selesai.",
        "sound_done": "Putar suara notifikasi",
        "sound_done_desc": "Memutar suara notifikasi default Windows.",
        "tab_account": "Akun YouTube",
        "yt_link_title": "Tautkan Akun YouTube",
        "yt_link_desc": "Menggunakan cookie browser yang masuk untuk mengakses Langganan, Tonton Nanti, dan Video yang Disukai.",
        "yt_unlinked": "Belum ditautkan",
        "yt_linked_as": "Ditautkan",
        "yt_link_btn": "Tautkan Akun",
        "yt_unlink_btn": "Putuskan",
        "yt_browser_lbl": "Browser / Cookie",
        "yt_pick_cookie": "Pilih cookies.txt",
        "yt_lib_btn": "Pustaka Saya",
        "yt_lib_title": "Unduh Massal Pustaka YouTube Saya",
        "yt_target_sub": "Langganan",
        "yt_target_wl": "Tonton Nanti",
        "yt_target_ll": "Video yang Disukai",
        "yt_auto_sync": "Unduh Otomatis Video Baru di Latar Belakang",
        "yt_auto_sync_desc": "Memeriksa daftar secara berkala dan hanya mengunduh video baru.",
        "yt_sync_target": "Daftar Target",
        "yt_sync_interval": "Interval Periksa",
        "yt_dl_now": "Unduh Daftar Sekarang",
        "best_quality": "Terbaik",
        "status_loading": "Memuat modul...",
        "status_ready": "Siap",
        "status_checking_update": "Memeriksa pembaruan...",
        "status_latest": "Versi terbaru.",
        "status_update_fail": "Gagal memeriksa pembaruan",
        "status_updating": "Mengunduh pembaruan...",
        "status_update_err": "Pembaruan gagal",
        "status_theme_changed": "Tema diperbarui.",
        "status_url_copied": "URL disalin ke papan klip.",
        "status_no_retry": "Tidak ada item gagal untuk diulang.",
        "status_no_done": "Tidak ada item selesai untuk dibersihkan.",
        "status_cleared_done": "Membersihkan {n} item selesai.",
        "status_fetching_list": "Mengambil playlist/saluran...",
        "status_no_videos": "Video tidak ditemukan.",
        "status_cancelled": "Dibatalkan",
        "status_downloading": "Mengunduh ({done}/{total})",
        "status_building_list": "Menyusun daftar ({done}/{total})",
        "status_resumed": "Unduhan dilanjutkan",
        "status_paused": "Dijeda",
        "status_cancelling": "Membatalkan...",
        "status_upgrading": "Memperbarui pustaka...",
        "status_upgrade_fail": "Pembaruan gagal",
        "status_downloading_workers": "Mengunduh ({n} item, {w} thread)",
        "status_all_done": "Selesai",
        "status_error": "Terjadi kesalahan",
        "err_title": "Kesalahan",
        "info_title": "Info",
        "done_title": "Selesai",
        "warn_busy_title": "Sibuk",
        "warn_busy_dl": "Unduhan sedang berlangsung.",
        "warn_busy_upgrade": "Tidak dapat memperbarui saat mengunduh.",
        "exe_upgrade_info": "Di versi EXE, pustaka diperbarui bersama pembaruan aplikasi.",
        "upgrade_done_ver": "Pembaruan selesai! (yt-dlp {ver})",
        "upgrade_done": "Pembaruan selesai!",
        "upgrade_fail_msg": "Pembaruan gagal:\n{m}",
        "update_notice_title": "Pembaruan Tersedia",
        "update_notice_msg": "Versi baru ({v}) tersedia! (Saat ini: {cur})\nUnduh di GitHub Releases.",
        "update_check_title": "Periksa Pembaruan",
        "update_latest_msg": "Anda menggunakan versi terbaru ({cur}).",
        "update_check_fail_msg": "Gagal mengambil info versi:\n{e}",
        "update_ask_msg": "Versi baru ({v}) tersedia.\nPerbarui sekarang?",
        "update_win_title": "Pembaruan ClipDock",
        "update_downloading_msg": "Mengunduh versi baru...",
        "clip_invalid_title": "Papan Klip",
        "clip_invalid_msg": "Tidak ada URL valid di papan klip.\nSalin URL lalu coba lagi.",
        "url_required_title": "URL Diperlukan",
        "url_required_msg": "Masukkan URL YouTube terlebih dahulu.",
        "path_error_title": "Kesalahan Jalur",
        "path_error_msg": "Jalur penyimpanan tidak valid.",
        "playlist_detected_title": "Playlist/Saluran Terdeteksi",
        "playlist_detected_msg": "Ditemukan {n} video.\nUnduh semuanya?",
        "meta_done": "Selesai",
        "meta_waiting": "Menunggu",
        "meta_resumed": "Dilanjutkan",
        "meta_paused": "Dijeda",
        "meta_cancelling": "Membatalkan...",
        "meta_cancelled": "Dibatalkan",
        "meta_retrying": "Mengulang...",
        "meta_converting": "Mengonversi...",
        "meta_merging": "Menggabungkan...",
        "meta_extracting_audio": "Mengekstrak audio...",
        "meta_embedding_thumb": "Menyematkan thumbnail...",
        "meta_converting_sub": "Mengonversi subtitle...",
        "meta_failed": "Gagal",
        "btn_folder": " Folder",
        "btn_retry": "Ulangi",
        "btn_pause": "Jeda",
        "btn_resume": "Lanjutkan",
        "btn_resume_space": " Lanjutkan",
        "menu_play": "Putar Video",
        "menu_reveal": "Tampilkan di Folder",
        "menu_copy_url": "Salin URL",
        "menu_retry": "Ulangi",
        "menu_remove_only": "Hapus dari Daftar",
        "menu_remove_files": "Hapus & Hapus File",
        "menu_clear_only": "Kosongkan Daftar Saja",
        "menu_clear_files": "Kosongkan Daftar + Hapus Semua File",
        "menu_del_only": "Hapus dari Daftar Saja",
        "menu_del_files": "Hapus + Hapus File",
        "theme_label": "Tema",
        "theme_dark_short": "Gelap",
        "theme_light_short": "Terang",
        "btn_reset": "Reset",
        "color_picker_title": "Pilih Warna Aksen",
        "btn_choose_color": "Pilih Warna",
        "cur_ver_prefix": "Versi saat ini: ",
        "max_workers_desc": "Unduhan Bersamaan (Thread)",
        "audio_only": "Hanya Audio",
        "toast_play": "Putar Item",
        "toast_done_title": "Unduhan ClipDock Selesai",
        "toast_done_msg": "Selesai mengunduh {n} item.",
        "tray_open": "Buka ClipDock",
        "tray_quit": "Keluar",
    },
}

LANG_OPTIONS = [
    ("ko", "한국어"),
    ("en", "English"),
    ("ja", "日本語"),
    ("zh-CN", "简体中文"),
    ("zh-TW", "繁體中文"),
    ("es", "Español"),
    ("fr", "Français"),
    ("de", "Deutsch"),
    ("pt", "Português"),
    ("ru", "Русский"),
    ("vi", "Tiếng Việt"),
    ("id", "Bahasa Indonesia"),
]
BEST_QUALITY_LABELS = {d.get("best_quality", "최고 화질") for d in I18N.values()} | {"최고 화질", "Best"}

def _parse_ver(v: str):
    nums = [int(x) for x in re.findall(r'\d+', v or "")]
    return tuple(nums) if nums else (0,)

if __name__ == "__main__":
    multiprocessing.freeze_support()

def is_frozen():
    return getattr(sys, "frozen", False)

def get_icon_path(ico_name="icon.ico"):
    base = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, ico_name)

def _silent_install(*packages):
    if is_frozen():
        raise RuntimeError("EXE 환경에서는 자동 설치 불가")
    si = None
    if os.name == "nt":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir", *packages],
                          startupinfo=si, stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

yt_dlp = None
FFMPEG_EXE = None

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser

try:
    from PIL import Image, ImageDraw, ImageTk
except ImportError:
    Image = ImageDraw = ImageTk = None

def _atomic_write_json(file_path: str, data, indent: int = 2) -> None:
    import tempfile
    parent = os.path.dirname(os.path.abspath(file_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=parent or None)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, file_path)
    except Exception:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        raise


def _base_opts():
    return {"quiet": True, "no_warnings": True, "retries": 10, "fragment_retries": 10,
            "extractor_retries": 5, "file_access_retries": 3, "socket_timeout": 30,
            "geo_bypass": True, "ignoreerrors": False, "ffmpeg_location": FFMPEG_EXE, "cachedir": False}

_YT_COOKIE_CFG = {"source": "", "file": ""}

def _make_opts(extra):
    o = _base_opts()
    if "ffmpeg_location" not in o:
        exe_dir = os.path.dirname(os.path.abspath(sys.executable)) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
        local_ff = os.path.join(exe_dir, "ffmpeg.exe")
        if os.path.exists(local_ff):
            o["ffmpeg_location"] = exe_dir
    src = _YT_COOKIE_CFG.get("source", "")
    cfile = _YT_COOKIE_CFG.get("file", "")
    if src in ("chrome", "edge", "firefox", "whale", "brave"):
        o["cookiesfrombrowser"] = (src,)
    elif src == "file" and cfile and os.path.isfile(cfile):
        o["cookiefile"] = cfile
    o.update(extra or {})
    return o

# ── 색상/폰트 (Codex / Antigravity Sleek Dark Theme) ─────────────────
BG      = "#090a0f"
SURFACE = "#0f1118"
CARD    = "#141720"
CARD2   = "#1b1f2c"
HOVER   = "#252a3b"
ACCENT  = "#6d5dfc"
ACCENT2 = "#8b7eff"
ACCENT3 = "#c4b5fd"
RED     = "#f43f5e"
AMBER   = "#f59e0b"
GREEN   = "#10b981"
TEXT    = "#f8fafc"
TEXT2   = "#94a3b8"
BORDER  = "#232838"
INPUT   = "#0c0e14"

UI_FONT  = "Malgun Gothic"
F_TITLE  = (UI_FONT, 12, "bold")
F_LABEL  = (UI_FONT, 10)
F_SMALL  = (UI_FONT, 9)
F_MONO   = (UI_FONT, 9)
F_BTN    = (UI_FONT, 9, "bold")
F_STATUS = (UI_FONT, 9)
F_TINY   = (UI_FONT, 8)

import tkinter.font as tkfont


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
        style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_STYLE)
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_STYLE, style | WS_MINIMIZEBOX | WS_SYSMENU)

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


def _create_icon(kind: str, color: str = TEXT, size: int = 16):
    """4x 슈퍼샘플링으로 안티앨리어싱된 깔끔한 벡터 스타일 아이콘 생성."""
    if Image is None:
        return None
    S = size * 4
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    m = 8
    w = 6
    if kind == "paste":
        d.rounded_rectangle([m+4, m+8, S-m-4, S-m], radius=6, outline=color, width=w)
        d.rounded_rectangle([m+12, m, S-m-12, m+12], radius=4, fill=color)
    elif kind == "download":
        cx = S // 2
        d.line([cx, m, cx, S-m-14], fill=color, width=w)
        d.polygon([(cx-14, S-m-22), (cx+14, S-m-22), (cx, S-m-6)], fill=color)
        d.line([m+4, S-m, S-m-4, S-m], fill=color, width=w)
    elif kind == "folder":
        d.polygon([(m, m+8), (m+20, m+8), (m+26, m+16), (S-m, m+16), (S-m, S-m-4), (m, S-m-4)], outline=color, width=w)
    elif kind == "upgrade":
        d.arc([m, m, S-m, S-m], start=40, end=315, fill=color, width=w)
        d.polygon([(S-m-14, m+2), (S-m+2, m+16), (S-m-18, m+18)], fill=color)
    elif kind == "log":
        d.rounded_rectangle([m+4, m, S-m-4, S-m], radius=6, outline=color, width=w)
        d.line([m+14, m+16, S-m-14, m+16], fill=color, width=4)
        d.line([m+14, m+28, S-m-14, m+28], fill=color, width=4)
        d.line([m+14, m+40, S-m-22, m+40], fill=color, width=4)
    elif kind == "pause":
        d.rounded_rectangle([m+6, m+4, m+18, S-m-4], radius=3, fill=color)
        d.rounded_rectangle([S-m-18, m+4, S-m-6, S-m-4], radius=3, fill=color)
    elif kind == "cancel":
        d.line([m+6, m+6, S-m-6, S-m-6], fill=color, width=w)
        d.line([S-m-6, m+6, m+6, S-m-6], fill=color, width=w)
    elif kind == "video":
        d.rounded_rectangle([m, m+6, S-m, S-m-6], radius=6, outline=color, width=w)
        d.polygon([(m+20, m+16), (m+20, S-m-16), (S-m-16, S//2)], fill=color)
    elif kind == "settings":
        import math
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


def _contrast_fg(hex_color: str) -> str:
    """Return #ffffff or #111827 depending on background luminance."""
    c = (hex_color or "").lstrip("#")
    if len(c) != 6:
        return "#ffffff"
    try:
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
        return "#111827" if lum > 0.6 else "#ffffff"
    except ValueError:
        return "#ffffff"


def export_config(config_path: str, backup_path: str) -> None:
    """Export configuration JSON to a backup file."""
    if not os.path.isfile(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")
    parent = os.path.dirname(backup_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copy2(config_path, backup_path)


def import_config(backup_path: str, config_path: str) -> dict:
    """Validate and restore configuration JSON from a backup file."""
    with open(backup_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("Invalid config backup: expected a JSON object.")
    parent = os.path.dirname(config_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copy2(backup_path, config_path)
    return data


class YouTubeDownloaderApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ClipDock")
        self.root.geometry("1040x640")
        self.root.minsize(860, 560)
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.overrideredirect(True)
        apply_rounded_window(self.root)
        self._is_maximized = False
        self._restore_geom = None
        self.root.bind("<Map>", self._on_root_map, add="+")
        self._init_frameless_resize()
        self.root.option_add("*TCombobox*Listbox.font", F_SMALL)

        try:
            p = get_icon_path("icon.ico")
            if os.path.exists(p):
                self.root.iconbitmap(p)
        except Exception:
            pass

        clipdock_dl = os.path.join(os.path.expanduser("~"), "Videos", "ClipDock")
        default_dl = clipdock_dl if os.path.isdir(clipdock_dl) else os.path.expanduser("~/Downloads")
        self.download_path = tk.StringVar(value=default_dl)
        self.format_var    = tk.StringVar(value="mp4")
        self.quality_var   = tk.StringVar(value="최고 화질")
        self.filter_var    = tk.StringVar(value="all")
        self.is_running    = False
        self.is_paused     = False
        self._pause_event  = threading.Event()
        self._pause_event.set()
        self._cancel_event = threading.Event()
        self._last_save_path = ""
        self._log_visible = False
        self._saved_log_width = 320
        self._url_bar_visible = False
        self._items = []
        self._thumb_refs = []
        self._icons = {}
        self.cfg_auto_update = tk.BooleanVar(value=True)
        self.cfg_notify_done = tk.BooleanVar(value=True)
        self.cfg_sound_done = tk.BooleanVar(value=True)
        self.cfg_prefer_h264 = tk.BooleanVar(value=True)
        self.cfg_playlist_sub = tk.BooleanVar(value=False)
        self.cfg_subtitles = tk.BooleanVar(value=False)
        self.cfg_embed_thumb = tk.BooleanVar(value=True)
        self.cfg_light_mode = tk.BooleanVar(value=False)
        self.cfg_accent = tk.StringVar(value="#7c3aed")
        self.cfg_log_var = tk.BooleanVar(value=False)
        self.cfg_max_workers = tk.IntVar(value=2)
        self.cfg_speed_limit = tk.StringVar(value="Unlimited")
        self.cfg_filename_template = tk.StringVar(value="%(title)s.%(ext)s")
        self.cfg_minimize_to_tray = tk.BooleanVar(value=False)
        self.cfg_lang = tk.StringVar(value="ko")
        self.cfg_yt_cookie_source = tk.StringVar(value="")
        self.cfg_yt_cookie_file = tk.StringVar(value="")
        self.cfg_yt_auto_sync = tk.BooleanVar(value=False)
        self.cfg_yt_sync_target = tk.StringVar(value="subscriptions")
        self.cfg_yt_sync_interval = tk.IntVar(value=60)
        self._tray_icon = None
        self._yt_watch_after_id = None

        self._load_config()
        self._apply_palette()
        self._init_icons()
        self._build_ui()
        self._load_history()
        if not self._log_visible:
            self._log_visible = True
            self._toggle_log_panel()
        self._center_window()

        self.root.bind("<Control-KeyPress>", self._on_ctrl_key)
        self._schedule_yt_watcher()

        self.paste_btn.config(state="disabled")
        self.dl_btn.config(state="disabled")
        self._set_status(self._tr("status_loading"), AMBER)
        threading.Thread(target=self._load_modules, daemon=True).start()

    def _apply_palette(self):
        global BG, SURFACE, CARD, CARD2, HOVER, ACCENT, ACCENT2, ACCENT3, TEXT, TEXT2, BORDER, INPUT
        base_hex = self.cfg_accent.get() or "#7c3aed"
        ACCENT = base_hex
        ACCENT2 = base_hex
        ACCENT3 = base_hex
        if self.cfg_light_mode.get():
            BG      = "#f3f4f6"
            SURFACE = "#ffffff"
            CARD    = "#ffffff"
            CARD2   = "#e5e7eb"
            HOVER   = "#d1d5db"
            TEXT    = "#111827"
            TEXT2   = "#4b5563"
            BORDER  = "#d1d5db"
            INPUT   = "#f9fafb"
        else:
            BG      = "#0b0c10"
            SURFACE = "#12131a"
            CARD    = "#181a24"
            CARD2   = "#212432"
            HOVER   = "#2a2e40"
            TEXT    = "#f3f4f6"
            TEXT2   = "#9ca3af"
            BORDER  = "#272a3a"
            INPUT   = "#101118"
        self.root.configure(bg=BG)

    def _init_icons(self):
        for name, col in [
            ("paste", TEXT), ("download", TEXT), ("folder", TEXT2),
            ("upgrade", ACCENT3), ("log", TEXT2), ("pause", TEXT2),
            ("cancel", RED), ("video", TEXT2), ("settings", TEXT2)
        ]:
            ic = _create_icon(name, col, 15)
            if ic:
                self._icons[name] = ic

    def _load_modules(self):
        global yt_dlp, FFMPEG_EXE
        try:
            if not is_frozen():
                try:
                    import yt_dlp as yt
                except ImportError:
                    _silent_install("yt-dlp")
                    import yt_dlp as yt
            else:
                import yt_dlp as yt
            yt_dlp = yt
        except Exception as ex:
            err_msg = str(ex)
            self._log(f"yt-dlp 로딩 실패: {err_msg}", "err")
            self.root.after(0, lambda m=err_msg: messagebox.showerror(self._tr("err_title"), f"yt-dlp:\n{m}"))
            return

        try:
            if not is_frozen():
                try:
                    import imageio_ffmpeg as iio
                    FFMPEG_EXE = iio.get_ffmpeg_exe()
                except ImportError:
                    _silent_install("imageio-ffmpeg")
                    import imageio_ffmpeg as iio
                    FFMPEG_EXE = iio.get_ffmpeg_exe()
            else:
                import imageio_ffmpeg as iio
                FFMPEG_EXE = iio.get_ffmpeg_exe()
        except Exception as ex:
            err_msg = str(ex)
            self._log(f"imageio-ffmpeg 로딩 실패: {err_msg}", "err")
            self.root.after(0, lambda m=err_msg: messagebox.showerror(self._tr("err_title"), f"imageio-ffmpeg:\n{m}"))
            return

        self.root.after(0, self._on_modules_loaded)

    def _on_modules_loaded(self):
        self.paste_btn.config(state="normal")
        self.dl_btn.config(state="normal")
        self._set_status(self._tr("status_ready"), GREEN)
        self._log("모듈 및 FFmpeg 준비됨", "info")
        self._check_for_updates()

    def _check_for_updates(self, manual: bool = False):
        if not manual and (not is_frozen() or not self.cfg_auto_update.get()):
            return
        if manual:
            self._set_status(self._tr("status_checking_update"), AMBER)

        def checker():
            try:
                req = urllib.request.Request("https://api.github.com/repos/code-ing-m/ClipDock/releases/latest")
                with urllib.request.urlopen(req, timeout=5) as res:
                    data = json.loads(res.read().decode())
                    latest_ver = data.get("tag_name", "")
                    if latest_ver and _parse_ver(latest_ver) > _parse_ver(CURRENT_VERSION):
                        zip_url = ""
                        for asset in data.get("assets", []):
                            if asset.get("name", "").endswith(".zip"):
                                zip_url = asset.get("browser_download_url")
                                break
                        if zip_url and is_frozen():
                            self.root.after(0, lambda v=latest_ver, u=zip_url: self._prompt_update(v, u))
                        elif manual:
                            self.root.after(0, lambda v=latest_ver: messagebox.showinfo(
                                "업데이트 알림",
                                f"새 버전({v})이 있습니다! (현재: {CURRENT_VERSION})\nGitHub Releases에서 다운로드할 수 있습니다."
                            ))
                    elif manual:
                        self.root.after(0, lambda: (
                            self._set_status(self._tr("status_latest"), GREEN),
                            messagebox.showinfo(self._tr("update_check_title"), self._tr("update_latest_msg").format(cur=CURRENT_VERSION))
                        ))
            except Exception as ex:
                if manual:
                    self.root.after(0, lambda e=str(ex): (
                        self._set_status(self._tr("status_update_fail"), RED),
                        messagebox.showerror(self._tr("status_update_fail"), self._tr("update_check_fail_msg").format(e=e))
                    ))
        threading.Thread(target=checker, daemon=True).start()

    def _prompt_update(self, version, zip_url):
        if messagebox.askyesno(self._tr("update_notice_title"), self._tr("update_ask_msg").format(v=version)):
            threading.Thread(target=self._download_and_apply_update, args=(zip_url,), daemon=True).start()

    def _download_and_apply_update(self, zip_url):
        win = None
        pbar = None
        lbl = None

        def create_popup():
            nonlocal win, pbar, lbl
            win = tk.Toplevel(self.root)
            win.title(self._tr("update_win_title"))
            win.geometry("360x130")
            win.resizable(False, False)
            win.configure(bg=CARD)
            win.transient(self.root)
            win.grab_set()
            try:
                p = get_icon_path("icon.ico")
                if os.path.exists(p):
                    win.iconbitmap(p)
            except Exception:
                pass
            tk.Label(win, text=self._tr("update_downloading_msg"), font=F_BTN, bg=CARD, fg=TEXT).pack(pady=(16, 6))
            pbar = ttk.Progressbar(win, mode="determinate", maximum=100, style="Modern.Horizontal.TProgressbar")
            pbar.pack(fill="x", padx=24, pady=4)
            lbl = tk.Label(win, text="0%", font=F_SMALL, bg=CARD, fg=TEXT2)
            lbl.pack(pady=(2, 10))
            win.update_idletasks()
            rx = self.root.winfo_x() + (self.root.winfo_width() - 360) // 2
            ry = self.root.winfo_y() + (self.root.winfo_height() - 130) // 2
            win.geometry(f"+{rx}+{ry}")

        self.root.after(0, create_popup)
        self.root.after(0, lambda: self._set_status(self._tr("status_updating"), AMBER))
        self.root.after(0, lambda: self.paste_btn.config(state="disabled"))

        try:
            if not isinstance(zip_url, str) or not zip_url.lower().startswith("https://"):
                raise ValueError("Insecure or invalid update URL: HTTPS is required.")
            import tempfile
            temp_dir = tempfile.mkdtemp(prefix="clipdock_upd_")
            zip_path = os.path.join(temp_dir, "ClipDock_update.zip")
            extract_dir = os.path.join(temp_dir, "extracted")

            def reporthook(block_num, block_size, total_size):
                if total_size > 0 and pbar and lbl:
                    dl = min(block_num * block_size, total_size)
                    pct = int(dl * 100 / total_size)
                    mb_dl = dl / (1024 * 1024)
                    mb_tot = total_size / (1024 * 1024)
                    self.root.after(0, lambda p=pct, d=mb_dl, t=mb_tot: (
                        pbar.config(value=p),
                        lbl.config(text=f"{p}%  ({d:.1f} / {t:.1f} MB)")
                    ))

            urllib.request.urlretrieve(zip_url, zip_path, reporthook=reporthook)

            bat_path = os.path.join(tempfile.gettempdir(), f"update_clipdock_{os.getpid()}.bat")
            current_dir = os.path.dirname(os.path.abspath(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))

            with open(bat_path, "w", encoding="utf-8") as f:
                f.write("@echo off\n")
                f.write("ping 127.0.0.1 -n 3 > nul\n")
                f.write(f'powershell -NoProfile -Command "Expand-Archive -Force \'{zip_path}\' \'{extract_dir}\'"\n')
                f.write("set /a tries=0\n")
                f.write(":retry\n")
                f.write("set /a tries+=1\n")
                f.write(f'if exist "{extract_dir}\\ClipDock\\*" (xcopy /y /e /q "{extract_dir}\\ClipDock\\*" "{current_dir}\\") else (xcopy /y /e /q "{extract_dir}\\*" "{current_dir}\\")\n')
                f.write("if errorlevel 1 if %tries% LSS 5 (ping 127.0.0.1 -n 2 > nul & goto retry)\n")
                f.write(f'rd /s /q "{temp_dir}"\n')
                f.write(f'explorer.exe "{sys.executable}"\n')
                f.write('del "%~f0"\n')

            clean_env = os.environ.copy()
            for k in ("_MEIPASS2", "_PYI_APPLICATION_HOME_DIR", "TCL_LIBRARY", "TK_LIBRARY"):
                clean_env.pop(k, None)
            flags = (subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP) if os.name == "nt" else 0
            self._save_config()
            self._save_history()
            subprocess.Popen(["cmd", "/c", bat_path], env=clean_env, creationflags=flags)
            os._exit(0)
        except Exception as e:
            err_msg = str(e)
            if win:
                self.root.after(0, win.destroy)
            self.root.after(0, lambda m=err_msg: messagebox.showerror(self._tr("err_title"), self._tr("upgrade_fail_msg").format(m=m)))
            self.root.after(0, lambda: self._set_status(self._tr("status_update_err"), RED))
            self.root.after(0, lambda: self.paste_btn.config(state="normal"))

    def _config_path(self):
        base = os.path.dirname(os.path.abspath(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, "config.json")

    def _load_config(self):
        try:
            p = self._config_path()
            if os.path.exists(p):
                with open(p, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                if cfg.get("download_path") and os.path.isdir(cfg["download_path"]):
                    self.download_path.set(cfg["download_path"])
                if cfg.get("format") in ("mp4", "mp3", "mkv", "webm"):
                    self.format_var.set(cfg["format"])
                if cfg.get("quality") in BEST_QUALITY_LABELS | {"1080p", "720p", "480p", "360p"}:
                    self.quality_var.set(cfg["quality"])
                if isinstance(cfg.get("log_visible"), bool):
                    self._log_visible = cfg["log_visible"]
                    self.cfg_log_var.set(cfg["log_visible"])
                if isinstance(cfg.get("accent_color"), str) and cfg["accent_color"].startswith("#"):
                    self.cfg_accent.set(cfg["accent_color"])
                if isinstance(cfg.get("auto_update"), bool):
                    self.cfg_auto_update.set(cfg["auto_update"])
                if isinstance(cfg.get("notify_done"), bool):
                    self.cfg_notify_done.set(cfg["notify_done"])
                if isinstance(cfg.get("sound_done"), bool):
                    self.cfg_sound_done.set(cfg["sound_done"])
                if isinstance(cfg.get("prefer_h264"), bool):
                    self.cfg_prefer_h264.set(cfg["prefer_h264"])
                if isinstance(cfg.get("playlist_sub"), bool):
                    self.cfg_playlist_sub.set(cfg["playlist_sub"])
                if isinstance(cfg.get("subtitles"), bool):
                    self.cfg_subtitles.set(cfg["subtitles"])
                if isinstance(cfg.get("embed_thumb"), bool):
                    self.cfg_embed_thumb.set(cfg["embed_thumb"])
                if isinstance(cfg.get("light_mode"), bool):
                    self.cfg_light_mode.set(cfg["light_mode"])
                if isinstance(cfg.get("max_workers"), int) and 1 <= cfg["max_workers"] <= 4:
                    self.cfg_max_workers.set(cfg["max_workers"])
                if "speed_limit" in cfg:
                    self.cfg_speed_limit.set(cfg["speed_limit"])
                if "filename_template" in cfg:
                    self.cfg_filename_template.set(cfg["filename_template"])
                if isinstance(cfg.get("minimize_to_tray"), bool):
                    self.cfg_minimize_to_tray.set(cfg["minimize_to_tray"])
                if cfg.get("lang") in ("ko", "en"):
                    self.cfg_lang.set(cfg["lang"])
                if isinstance(cfg.get("yt_cookie_source"), str):
                    self.cfg_yt_cookie_source.set(cfg["yt_cookie_source"])
                if isinstance(cfg.get("yt_cookie_file"), str):
                    self.cfg_yt_cookie_file.set(cfg["yt_cookie_file"])
                if isinstance(cfg.get("yt_auto_sync"), bool):
                    self.cfg_yt_auto_sync.set(cfg["yt_auto_sync"])
                if cfg.get("yt_sync_target") in ("subscriptions", "WL", "LL"):
                    self.cfg_yt_sync_target.set(cfg["yt_sync_target"])
                if isinstance(cfg.get("yt_sync_interval"), int) and cfg["yt_sync_interval"] in (15, 30, 60, 360):
                    self.cfg_yt_sync_interval.set(cfg["yt_sync_interval"])
                self._sync_yt_cookie_global()
                geom = cfg.get("window_geometry")
                if isinstance(geom, str) and "x" in geom:
                    try:
                        self.root.geometry(geom)
                    except Exception:
                        pass
        except Exception:
            pass

    def _save_config(self):
        try:
            cfg = {
                "download_path": self.download_path.get(),
                "format": self.format_var.get(),
                "quality": self.quality_var.get(),
                "log_visible": self._log_visible,
                "auto_update": self.cfg_auto_update.get(),
                "notify_done": self.cfg_notify_done.get(),
                "sound_done": self.cfg_sound_done.get(),
                "prefer_h264": self.cfg_prefer_h264.get(),
                "playlist_sub": self.cfg_playlist_sub.get(),
                "subtitles": self.cfg_subtitles.get(),
                "embed_thumb": self.cfg_embed_thumb.get(),
                "light_mode": self.cfg_light_mode.get(),
                "accent_color": self.cfg_accent.get(),
                "max_workers": self.cfg_max_workers.get(),
                "speed_limit": self.cfg_speed_limit.get(),
                "filename_template": self.cfg_filename_template.get(),
                "minimize_to_tray": self.cfg_minimize_to_tray.get(),
                "lang": self.cfg_lang.get(),
                "yt_cookie_source": self.cfg_yt_cookie_source.get(),
                "yt_cookie_file": self.cfg_yt_cookie_file.get(),
                "yt_auto_sync": self.cfg_yt_auto_sync.get(),
                "yt_sync_target": self.cfg_yt_sync_target.get(),
                "yt_sync_interval": self.cfg_yt_sync_interval.get(),
                "window_geometry": self.root.geometry(),
            }
            _atomic_write_json(self._config_path(), cfg, indent=2)
        except Exception:
            pass

    def _history_path(self):
        base = os.path.dirname(os.path.abspath(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, "history.json")

    def _load_history(self, auto_resume: bool = True):
        try:
            p = self._history_path()
            if not os.path.exists(p):
                return
            with open(p, "r", encoding="utf-8") as f:
                rows = json.load(f)
            incomplete_urls = []
            for row in reversed(rows[:100]):
                if row.get("status") == "incomplete":
                    url = row.get("url", "")
                    if url:
                        incomplete_urls.append(url)
                    continue
                it = self._add_download_item(
                    row.get("url", ""), row.get("fmt", "mp4"),
                    row.get("quality", "최고 화질"), row.get("save_path", self.download_path.get())
                )
                it["active"] = False
                it["files"] = row.get("files", [])
                it["title"].config(text=unicodedata.normalize("NFC", row.get("title") or row.get("url", "")))
                it["pbar"].config(value=100)
                it["meta"].config(text=f"{it['fmt'].upper()} · {self._tr('meta_done')}", fg=GREEN)
                it["pause_btn"].pack_forget()
                it["open_btn"].config(state="normal", fg=GREEN)
            if auto_resume and incomplete_urls:
                self.root.after(300, lambda urls=incomplete_urls: self._begin_urls("\n".join(urls)))
        except Exception:
            pass

    def _save_history(self):
        try:
            rows = []
            for it in self._items:
                is_done = not it.get("active") and bool(it.get("files"))
                is_incomplete = bool(it.get("active"))
                if is_done or is_incomplete:
                    rows.append({
                        "url": it["url"],
                        "title": it["title"].cget("text"),
                        "fmt": it["fmt"],
                        "quality": it["quality"],
                        "save_path": it["save_path"],
                        "files": it.get("files", []),
                        "status": "completed" if is_done else "incomplete",
                    })
                if len(rows) >= 100:
                    break
            _atomic_write_json(self._history_path(), rows, indent=2)
        except Exception:
            pass

    def _center_window(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_width(), self.root.winfo_height()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _apply_ttk_theme(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Dark.TCombobox",
            fieldbackground=CARD2,
            background=CARD2,
            foreground=TEXT,
            arrowcolor=TEXT2,
            bordercolor=BORDER,
            lightcolor=CARD2,
            darkcolor=CARD2,
            padding=5,
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", CARD2), ("disabled", SURFACE)],
            foreground=[("readonly", TEXT), ("disabled", TEXT2)],
            selectbackground=[("readonly", CARD2)],
            selectforeground=[("readonly", TEXT)],
        )
        style.configure(
            "Modern.Horizontal.TProgressbar",
            troughcolor=INPUT,
            background=ACCENT2,
            bordercolor=INPUT,
            lightcolor=ACCENT2,
            darkcolor=ACCENT,
            thickness=6,
        )
        style.configure(
            "Dark.Vertical.TScrollbar",
            background=CARD2,
            troughcolor=SURFACE,
            bordercolor=SURFACE,
            arrowcolor=TEXT2,
        )

    def _bind_hover(self, widget, normal_bg: str, hover_bg: str):
        widget.bind("<Enter>", lambda e: widget.config(bg=hover_bg) if str(widget["state"]) != "disabled" else None)
        widget.bind("<Leave>", lambda e: widget.config(bg=normal_bg))

    # ── UI 빌드 (4K Video Downloader+ 스타일 상단 툴바 + 리스트 + 로그 패널) ──
    def _tr(self, key: str) -> str:
        return I18N.get(self.cfg_lang.get(), I18N["ko"]).get(key, key)

    def _build_ui(self):
        self._apply_ttk_theme()
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(fill="both", expand=True)

        # 커스텀 안티그래비티 스타일 타이틀바
        titlebar = tk.Frame(outer, bg=SURFACE, height=34)
        titlebar.pack(fill="x")
        titlebar.pack_propagate(False)

        self._title_icon = None
        if Image is not None:
            try:
                ip = get_icon_path("icon.ico")
                if os.path.exists(ip):
                    im = Image.open(ip).convert("RGBA").resize((18, 18), Image.LANCZOS)
                    self._title_icon = ImageTk.PhotoImage(im)
            except Exception:
                pass
        title_lbl = tk.Label(
            titlebar, text="  ClipDock", image=self._title_icon, compound="left",
            font=F_SMALL, bg=SURFACE, fg=TEXT2, anchor="w"
        )
        title_lbl.pack(side="left", fill="y", padx=(8, 0))

        def _start_move(e):
            self._drag_x = e.x_root - self.root.winfo_x()
            self._drag_y = e.y_root - self.root.winfo_y()

        def _do_move(e):
            if not getattr(self, "_is_maximized", False):
                self.root.geometry(f"+{e.x_root - self._drag_x}+{e.y_root - self._drag_y}")

        for w in (titlebar, title_lbl):
            w.bind("<ButtonPress-1>", _start_move)
            w.bind("<B1-Motion>", _do_move)
            w.bind("<Double-Button-1>", lambda _e: self._toggle_maximize())

        def _draw_win_icon(cv, kind, color):
            cv.delete("all")
            cx, cy = 22, 17
            if kind == "min":
                cv.create_line(cx - 5, cy, cx + 6, cy, fill=color, width=1)
            elif kind == "max":
                cv.create_rectangle(cx - 4, cy - 4, cx + 5, cy + 5, outline=color, width=1)
            elif kind == "restore":
                cv.create_line(cx - 2, cy - 5, cx + 5, cy - 5, cx + 5, cy + 2, fill=color, width=1)
                cv.create_rectangle(cx - 5, cy - 2, cx + 2, cy + 5, outline=color, width=1)
            elif kind == "close":
                cv.create_line(cx - 4, cy - 4, cx + 5, cy + 5, fill=color, width=1)
                cv.create_line(cx + 4, cy - 4, cx - 5, cy + 5, fill=color, width=1)

        def _win_btn(kind, cmd, hover_bg=HOVER, hover_fg=TEXT):
            cv = tk.Canvas(titlebar, width=44, height=34, bg=SURFACE, highlightthickness=0, bd=0, cursor="hand2")
            cv._kind = kind
            cv.pack(side="right", fill="y")
            _draw_win_icon(cv, kind, TEXT2)
            cv.bind("<Enter>", lambda _e: (cv.config(bg=hover_bg), _draw_win_icon(cv, cv._kind, hover_fg)))
            cv.bind("<Leave>", lambda _e: (cv.config(bg=SURFACE), _draw_win_icon(cv, cv._kind, TEXT2)))
            cv.bind("<Button-1>", lambda _e: cmd())
            return cv

        self._draw_win_icon = _draw_win_icon
        _win_btn("close", lambda: on_closing(self, self.root), hover_bg=RED, hover_fg="#ffffff")
        self._max_btn = _win_btn("max", self._toggle_maximize)
        _win_btn("min", self._minimize_window)

        # 상단 액센트 바 (슬림 2px)
        tk.Frame(outer, bg=ACCENT, height=2).pack(fill="x")

        # 1. 상단 원라인 툴바 (Codex/Antigravity 슬림 필 스타일)
        toolbar = tk.Frame(outer, bg=SURFACE, pady=10, padx=16)
        toolbar.pack(fill="x")

        self.paste_btn = PillButton(
            toolbar, text=self._tr("paste"), image=self._icons.get("paste"),
            font=F_BTN, bg=ACCENT, hover_bg=ACCENT2, fg=_contrast_fg(ACCENT),
            padx=16, pady=10, command=self._paste_and_download)
        self.paste_btn.pack(side="left", padx=(0, 12))

        # 포맷 선택
        tk.Label(toolbar, text=self._tr("format"), font=F_SMALL, bg=SURFACE, fg=TEXT2).pack(side="left", padx=(4, 6))
        fmt_menu = PillDropdown(
            toolbar, textvariable=self.format_var, values=["mp4", "mp3", "mkv", "webm"],
            command=self._on_fmt, font=F_SMALL, padx=10, pady=5)
        fmt_menu.pack(side="left", padx=(0, 12))

        # 화질 선택
        tk.Label(toolbar, text=self._tr("quality"), font=F_SMALL, bg=SURFACE, fg=TEXT2).pack(side="left", padx=(0, 6))
        best_q = self._tr("best_quality")
        if best_q == "best_quality":
            best_q = "Best" if self.cfg_lang.get() == "en" else "최고 화질"
        if self.quality_var.get() in BEST_QUALITY_LABELS:
            self.quality_var.set(best_q)
        self.qual_menu = PillDropdown(
            toolbar, textvariable=self.quality_var,
            values=[best_q, "1080p", "720p", "480p", "360p"],
            font=F_SMALL, padx=10, pady=5)
        self.qual_menu.pack(side="left", padx=(0, 12))

        # 저장 경로 버튼
        init_dir = os.path.basename(self.download_path.get().rstrip("\\/")) or self.download_path.get()
        self.path_btn = tk.Button(
            toolbar, text=f" {init_dir}", image=self._icons.get("folder"), compound="left",
            font=F_SMALL, bg=CARD2, fg=TEXT2, activebackground=HOVER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=12, pady=7, bd=0,
            command=self._browse)
        self.path_btn.pack(side="left", padx=(0, 8))
        self._bind_hover(self.path_btn, CARD2, HOVER)

        self.yt_lib_btn = tk.Button(
            toolbar, text=f" {self._tr('yt_lib_btn')}", image=self._icons.get("list"), compound="left",
            font=F_SMALL, bg=CARD2, fg=ACCENT3, activebackground=HOVER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=12, pady=7, bd=0,
            command=self._open_yt_library_dialog)
        self._bind_hover(self.yt_lib_btn, CARD2, HOVER)
        self._refresh_yt_lib_btn()

        # 우측 유틸 버튼들
        self.settings_btn = tk.Button(
            toolbar, text="", image=self._icons.get("settings"),
            font=F_SMALL, bg=CARD2, fg=TEXT2, activebackground=HOVER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=9, pady=7, bd=0,
            command=self._open_settings)
        self.settings_btn.pack(side="right", padx=(6, 0))
        self._bind_hover(self.settings_btn, CARD2, HOVER)

        self.log_toggle_btn = tk.Button(
            toolbar, text=self._tr("log"), image=self._icons.get("log"), compound="left",
            font=F_SMALL, bg=CARD2, fg=TEXT2, activebackground=HOVER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=11, pady=7, bd=0,
            command=self._toggle_log_panel)
        if self.cfg_log_var.get():
            self.log_toggle_btn.pack(side="right", padx=(6, 0))
            self._bind_hover(self.log_toggle_btn, CARD2, HOVER)

        self.upgrade_btn = tk.Button(
            toolbar, text=self._tr("upgrade"), image=self._icons.get("upgrade"), compound="left",
            font=F_SMALL, bg=CARD2, fg=ACCENT3, activebackground=HOVER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=11, pady=7, bd=0,
            command=self._start_self_upgrade)
        if not is_frozen():
            self.upgrade_btn.pack(side="right", padx=(6, 0))
            self._bind_hover(self.upgrade_btn, CARD2, HOVER)

        self.url_toggle_btn = tk.Button(
            toolbar, text=self._tr("direct_input"), font=F_SMALL,
            bg=CARD2, fg=TEXT2, activebackground=HOVER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=11, pady=7, bd=0,
            command=self._toggle_url_bar)
        self.url_toggle_btn.pack(side="right")
        self._bind_hover(self.url_toggle_btn, CARD2, HOVER)

        # 2. 클립보드 자동 감지 배너 (유튜브 링크 복사 후 창 포커스 시 표시)
        self._dismissed_clip = ""
        self._detected_clip_url = ""
        self.clip_banner = tk.Frame(outer, bg=CARD2, padx=16, pady=7, highlightbackground=ACCENT, highlightthickness=1)
        self.clip_banner_lbl = tk.Label(self.clip_banner, text="", font=F_SMALL, bg=CARD2, fg=TEXT, anchor="w")
        self.clip_banner_lbl.pack(side="left", fill="x", expand=True)
        tk.Button(
            self.clip_banner, text=self._tr("close"), font=F_TINY, bg=CARD, fg=TEXT2,
            activebackground=BORDER, activeforeground=TEXT, relief="flat", cursor="hand2",
            padx=8, pady=3, bd=0, command=self._dismiss_clip_banner).pack(side="right", padx=(6, 0))
        tk.Button(
            self.clip_banner, text=self._tr("dl_now"), font=F_TINY, bg=ACCENT, fg=TEXT,
            activebackground=ACCENT2, activeforeground=TEXT, relief="flat", cursor="hand2",
            padx=10, pady=3, bd=0, command=self._download_clip_banner).pack(side="right")
        self.root.bind("<FocusIn>", lambda e: self.root.after(120, self._check_clipboard_banner), add="+")

        # 3. URL 직접 입력 바 (접기/펼치기)
        self.url_bar = tk.Frame(outer, bg=CARD, padx=16, pady=8, highlightbackground=BORDER, highlightthickness=1)
        hdr = tk.Frame(self.url_bar, bg=CARD)
        hdr.pack(fill="x")
        tk.Label(hdr, text=self._tr("url_hint"), font=F_TINY, bg=CARD, fg=TEXT2).pack(side="left")

        row = tk.Frame(self.url_bar, bg=CARD)
        row.pack(fill="x", pady=(4, 0))
        self.url_entry = tk.Text(
            row, height=2, font=F_LABEL, bg=INPUT, fg=TEXT2,
            insertbackground=TEXT, relief="flat",
            highlightbackground=BORDER, highlightthickness=1, wrap="word")
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.url_entry.insert("1.0", "https://www.youtube.com/watch?v=...")
        self.url_entry.bind("<FocusIn>", self._ph_clear)
        self.url_entry.bind("<FocusOut>", self._ph_restore)

        self.dl_btn = tk.Button(
            row, text=self._tr("download"), image=self._icons.get("download"), compound="left",
            font=F_BTN, bg=ACCENT, fg=TEXT, activebackground=ACCENT2, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=12, bd=0,
            command=self._start_download)
        self.dl_btn.pack(side="left", fill="y", padx=(0, 4))

        tk.Button(row, text=self._tr("clear"), font=F_SMALL, bg=BORDER, fg=TEXT2,
                  activebackground=RED, activeforeground=TEXT,
                  relief="flat", cursor="hand2", padx=8,
                  command=self._clear_url).pack(side="left", fill="y")

        # 3. 메인 2열 영역 (왼쪽: 필터 탭 + 다운로드 리스트, 오른쪽: 로그)
        self.body = tk.Frame(outer, bg=BG)
        self.body.pack(fill="both", expand=True, padx=16, pady=10)
        self.body.grid_rowconfigure(0, weight=1)
        self.body.grid_columnconfigure(0, weight=1, minsize=520)
        self.body.grid_columnconfigure(1, weight=0, minsize=310)

        self.left_pane = tk.Frame(self.body, bg=BG)
        self.left_pane.grid(row=0, column=0, sticky="nsew")

        # 필터 탭 + 제어 바
        tab_bar = tk.Frame(self.left_pane, bg=BG)
        tab_bar.pack(fill="x", pady=(0, 6))
        self._tab_btns = {}
        for key, label in [("all", self._tr("tab_all")), ("video", self._tr("tab_video")), ("audio", self._tr("tab_audio")),
                           ("active", self._tr("tab_active")), ("done", self._tr("tab_done")), ("err", self._tr("tab_err"))]:
            b = tk.Button(
                tab_bar, text=label, font=F_BTN,
                bg=BG, fg=TEXT if key == "all" else TEXT2,
                activebackground=CARD, activeforeground=TEXT,
                relief="flat", cursor="hand2", padx=10, pady=4, bd=0,
                command=lambda k=key: self._set_filter(k))
            b.pack(side="left", padx=(0, 4))
            self._tab_btns[key] = b

        self.clear_all_btn = tk.Button(
            tab_bar, text=self._tr("clear_all"), font=F_SMALL, bg=CARD2, fg=TEXT2,
            activebackground=RED, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0,
            command=self._show_clear_all_menu)
        self.clear_all_btn.pack(side="right", padx=(4, 0))

        self.cancel_btn = tk.Button(
            tab_bar, text=self._tr("cancel"), image=self._icons.get("cancel"), compound="left",
            font=F_SMALL, bg=CARD2, fg=TEXT2, activebackground=RED, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0,
            state="disabled", command=self._cancel_download)
        self.cancel_btn.pack(side="right", padx=(4, 0))

        self.pause_btn = tk.Button(
            tab_bar, text=self._tr("pause"), image=self._icons.get("pause"), compound="left",
            font=F_SMALL, bg=CARD2, fg=TEXT2, activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0,
            state="disabled", command=self._toggle_pause)
        self.pause_btn.pack(side="right")

        # 검색 & 일괄 제어 바
        action_bar = tk.Frame(self.left_pane, bg=BG)
        action_bar.pack(fill="x", pady=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_list_visibility())
        tk.Label(action_bar, text=self._tr("search"), font=F_TINY, bg=BG, fg=TEXT2).pack(side="left", padx=(0, 6))
        self.search_entry = tk.Entry(
            action_bar, textvariable=self.search_var, font=F_SMALL,
            bg=INPUT, fg=TEXT, insertbackground=TEXT, relief="flat",
            highlightbackground=BORDER, highlightthickness=1, width=24)
        self.search_entry.pack(side="left", padx=(0, 8), ipady=2)
        self.search_entry.bind("<Escape>", lambda e: self.root.focus_set())
        self.root.bind("<Button-1>", lambda e: (
            self.root.focus_set()
            if not isinstance(e.widget, (tk.Entry, tk.Text, ttk.Combobox))
            else None
        ), add="+")

        tk.Button(
            action_bar, text=self._tr("clear_done"), font=F_TINY, bg=CARD2, fg=TEXT2,
            activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=3, bd=0,
            command=self._clear_done_items).pack(side="right", padx=(4, 0))
        tk.Button(
            action_bar, text=self._tr("retry_failed"), font=F_TINY, bg=CARD2, fg=AMBER,
            activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=3, bd=0,
            command=self._retry_all_failed).pack(side="right")

        # 스크롤 가능한 다운로드 목록
        list_wrap = tk.Frame(self.left_pane, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        list_wrap.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(list_wrap, bg=SURFACE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_wrap, orient="vertical", command=self.canvas.yview, style="Dark.Vertical.TScrollbar")
        self.list_frame = tk.Frame(self.canvas, bg=SURFACE)
        self.list_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self._canvas_win = self.canvas.create_window((0, 0), window=self.list_frame, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self._canvas_win, width=e.width))
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        self.empty_frame = tk.Frame(self.list_frame, bg=SURFACE, pady=48, padx=24)
        tk.Label(
            self.empty_frame, text=self._tr("empty_title"),
            font=("맑은 고딕", 12, "bold"), bg=SURFACE, fg=TEXT).pack(pady=(0, 6))
        tk.Label(
            self.empty_frame,
            text=self._tr("empty_desc"),
            font=F_SMALL, bg=SURFACE, fg=TEXT2, justify="center").pack(pady=(0, 16))
        empty_btns = tk.Frame(self.empty_frame, bg=SURFACE)
        empty_btns.pack()
        eb1 = tk.Button(
            empty_btns, text=self._tr("empty_paste"), image=self._icons.get("paste"), compound="left",
            font=F_BTN, bg=ACCENT, fg=TEXT, activebackground=ACCENT2, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=14, pady=8, bd=0,
            command=self._paste_and_download)
        eb1.pack(side="left", padx=(0, 8))
        self._bind_hover(eb1, ACCENT, ACCENT2)
        eb2 = tk.Button(
            empty_btns, text=self._tr("empty_direct"),
            font=F_SMALL, bg=CARD2, fg=TEXT2, activebackground=HOVER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=12, pady=8, bd=0,
            command=self._toggle_url_bar)
        eb2.pack(side="left")
        self._bind_hover(eb2, CARD2, HOVER)
        self.empty_frame.pack(fill="x")

        # 하단 상태 바
        status_bar = tk.Frame(self.left_pane, bg=BG, pady=4)
        status_bar.pack(fill="x")
        self.status_label = tk.Label(status_bar, text="", font=F_STATUS, bg=BG, fg=TEXT2)
        self.status_label.pack(side="left")
        tk.Label(status_bar, text=f"  {CURRENT_VERSION}", font=F_TINY, bg=BG, fg=ACCENT3).pack(side="right")
        self.path_label = tk.Label(status_bar, text=f"{self._tr('save_prefix')}{self.download_path.get()}", font=F_TINY, bg=BG, fg=TEXT2)
        self.path_label.pack(side="right")

        # 오른쪽 로그 카드
        self.log_card = tk.Frame(self.body, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        self.log_card.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        log_inner = tk.Frame(self.log_card, bg=CARD, padx=10, pady=8)
        log_inner.pack(fill="both", expand=True)
        self._ui_log(log_inner)

        # 키보드 단축키 바인딩
        self.root.bind("<Control-f>", lambda _e: self._focus_search())
        self.root.bind("<Control-s>", lambda _e: self._open_settings())
        self.root.bind("<Control-comma>", lambda _e: self._open_settings())
        self.root.bind("<Control-l>", lambda _e: self._toggle_url_bar())

    def _focus_search(self):
        if hasattr(self, "search_entry"):
            self.search_entry.focus_set()
            self.search_entry.select_range(0, "end")

    def _filter_items(self, *_args):
        q = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        for it in getattr(self, "_items", []):
            card = it.get("card")
            if not card:
                continue
            title = it["title"].cget("text").lower() if it.get("title") else ""
            url = (it.get("url") or "").lower()
            if not q or q in title or q in url:
                card.pack(fill="x", pady=(0, 8))
            else:
                card.pack_forget()

    def _ui_log(self, f):
        hdr = tk.Frame(f, bg=CARD)
        hdr.pack(fill="x", pady=(0, 6))
        tk.Label(hdr, text=self._tr("log_title"), font=F_BTN, bg=CARD, fg=TEXT).pack(side="left")
        tk.Button(hdr, text=self._tr("clear"), font=F_TINY, bg=CARD2, fg=TEXT2,
                  activebackground=BORDER, activeforeground=TEXT,
                  relief="flat", cursor="hand2", padx=6, pady=2, bd=0,
                  command=self._clear_log).pack(side="right")

        self.log_box = tk.Text(
            f, bg=INPUT, fg=TEXT2, font=F_MONO, relief="flat",
            highlightbackground=BORDER, highlightthickness=1,
            state="disabled", wrap="word")
        self.log_box.pack(fill="both", expand=True)
        self.log_box.tag_config("info", foreground=TEXT2)
        self.log_box.tag_config("ok", foreground=GREEN)
        self.log_box.tag_config("warn", foreground=AMBER)
        self.log_box.tag_config("err", foreground=RED)

    def _init_frameless_resize(self):
        self._resize_edge = ""
        self._resize_data = None
        M = 6

        def _hit_test(e):
            if getattr(self, "_is_maximized", False):
                return ""
            rx, ry = self.root.winfo_rootx(), self.root.winfo_rooty()
            rw, rh = self.root.winfo_width(), self.root.winfo_height()
            x, y = e.x_root - rx, e.y_root - ry
            left = x <= M
            right = x >= rw - M
            top = y <= M
            bottom = y >= rh - M
            edge = ""
            if top:
                edge += "n"
            elif bottom:
                edge += "s"
            if left:
                edge += "w"
            elif right:
                edge += "e"
            return edge

        _CURSORS = {
            "n": "size_ns", "s": "size_ns",
            "w": "size_we", "e": "size_we",
            "nw": "size_nw_se", "se": "size_nw_se",
            "ne": "size_ne_sw", "sw": "size_ne_sw",
        }

        def _on_motion(e):
            if self._resize_data is not None:
                return
            edge = _hit_test(e)
            self.root.config(cursor=_CURSORS.get(edge, ""))

        def _on_press(e):
            edge = _hit_test(e)
            if edge:
                self._resize_edge = edge
                self._resize_data = (
                    e.x_root, e.y_root,
                    self.root.winfo_width(), self.root.winfo_height(),
                    self.root.winfo_x(), self.root.winfo_y(),
                )
                return "break"

        self._resize_pending = False
        self._resize_target_geom = None

        def _apply_resize():
            self._resize_pending = False
            if self._resize_target_geom:
                self.root.geometry(self._resize_target_geom)
                self._resize_target_geom = None

        def _on_drag(e):
            if not self._resize_data:
                return
            sx, sy, sw, sh, rx, ry = self._resize_data
            dx, dy = e.x_root - sx, e.y_root - sy
            nw, nh, nx, ny = sw, sh, rx, ry
            min_w, min_h = 860, 560
            edge = self._resize_edge
            if "e" in edge:
                nw = max(min_w, sw + dx)
            if "s" in edge:
                nh = max(min_h, sh + dy)
            if "w" in edge:
                nw = max(min_w, sw - dx)
                nx = rx + (sw - nw)
            if "n" in edge:
                nh = max(min_h, sh - dy)
                ny = ry + (sh - nh)
            self._resize_target_geom = f"{nw}x{nh}+{nx}+{ny}"
            if not self._resize_pending:
                self._resize_pending = True
                self.root.after(16, _apply_resize)
            return "break"

        def _on_release(_e):
            if self._resize_target_geom:
                self.root.geometry(self._resize_target_geom)
                self._resize_target_geom = None
            self._resize_pending = False
            self._resize_data = None
            self._resize_edge = ""

        self.root.bind("<Motion>", _on_motion, add="+")
        self.root.bind("<ButtonPress-1>", _on_press, add="+")
        self.root.bind("<B1-Motion>", _on_drag, add="+")
        self.root.bind("<ButtonRelease-1>", _on_release, add="+")

    def _minimize_window(self):
        if sys.platform == "win32":
            try:
                import ctypes
                hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
                ctypes.windll.user32.ShowWindow(hwnd, 6)  # SW_MINIMIZE
                return
            except Exception:
                pass
        self.root.overrideredirect(False)
        self.root.iconify()

    def _on_root_map(self, _e=None):
        if self.root.state() == "normal" and not self.root.overrideredirect():
            self.root.overrideredirect(True)
            apply_rounded_window(self.root, caption_hex=SURFACE, text_hex=TEXT, dark_mode=not self.cfg_light_mode.get())

    def _toggle_maximize(self):
        if getattr(self, "_is_maximized", False):
            if self._restore_geom:
                self.root.geometry(self._restore_geom)
            self._is_maximized = False
        else:
            self._restore_geom = self.root.geometry()
            sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            self.root.geometry(f"{sw}x{sh - 40}+0+0")
            self._is_maximized = True
        if hasattr(self, "_max_btn") and self._max_btn.winfo_exists():
            self._max_btn._kind = "restore" if self._is_maximized else "max"
            self._draw_win_icon(self._max_btn, self._max_btn._kind, TEXT2)

    def _open_settings(self):
        existing = getattr(self, "_settings_overlay", None)
        if existing is not None and existing.winfo_exists():
            existing.destroy()
            self._settings_overlay = None
            return

        overlay = tk.Frame(self.root, bg="#050609")
        try:
            from PIL import ImageGrab, ImageFilter, ImageEnhance
            self.root.update_idletasks()
            rx, ry = self.root.winfo_rootx(), self.root.winfo_rooty()
            rw, rh = self.root.winfo_width(), self.root.winfo_height()
            if rw > 10 and rh > 10:
                snap = ImageGrab.grab(bbox=(rx, ry, rx + rw, ry + rh))
                snap = snap.filter(ImageFilter.GaussianBlur(radius=10))
                snap = ImageEnhance.Brightness(snap).enhance(0.45)
                self._blur_snap_pil = snap
                self._blur_bg_photo = ImageTk.PhotoImage(snap)
                bg_lbl = tk.Label(overlay, image=self._blur_bg_photo, bd=0)
                bg_lbl.place(relx=0, rely=0, relwidth=1, relheight=1)
                bg_lbl.bind("<Button-1>", lambda _e: _close_settings())
        except Exception:
            pass
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        overlay.lift()
        self._settings_overlay = overlay

        def _close_settings(_e=None):
            if overlay.winfo_exists():
                overlay.destroy()
            self._settings_overlay = None

        overlay.bind("<Button-1>", _close_settings)
        self.root.bind("<Escape>", _close_settings, add="+")

        W, H, R = 740, 530, 16
        modal_wrap = tk.Canvas(overlay, width=W, height=H, bg="#050609", highlightthickness=0, bd=0)
        modal_wrap.place(relx=0.5, rely=0.56, anchor="center")
        modal_wrap.bind("<Button-1>", lambda e: "break")

        def _anim_up(step=0):
            if not modal_wrap.winfo_exists():
                return
            t = min(1.0, step / 8.0)
            ease = 1.0 - (1.0 - t) ** 3
            modal_wrap.place_configure(rely=0.56 - 0.06 * ease)
            if step < 8:
                self.root.after(12, lambda: _anim_up(step + 1))

        self.root.after(10, _anim_up)

        if Image is not None:
            S = 2
            base_bg = None
            try:
                if hasattr(self, "_blur_snap_pil") and self._blur_snap_pil is not None:
                    bw, bh = self._blur_snap_pil.size
                    x0 = max(0, (bw - W) // 2)
                    y0 = max(0, (bh - H) // 2)
                    base_bg = self._blur_snap_pil.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
            except Exception:
                base_bg = None
            img = base_bg.resize((W * S, H * S), Image.LANCZOS) if base_bg else Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([1, 1, W * S - 2, H * S - 2], radius=R * S, fill=CARD, outline=BORDER, width=2)
            img = img.resize((W, H), Image.LANCZOS)
            self._settings_bg_photo = ImageTk.PhotoImage(img)
            modal_wrap.create_image(0, 0, image=self._settings_bg_photo, anchor="nw")
        else:
            modal_wrap.create_rectangle(0, 0, W, H, fill=CARD, outline=BORDER)

        win = overlay  # compatibility alias for child widgets & _switch_theme_live

        body = tk.Frame(modal_wrap, bg=CARD)
        modal_wrap.create_window(12, 12, window=body, anchor="nw", width=W - 24, height=H - 24)

        sidebar = tk.Frame(body, bg=SURFACE, width=190)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        content = tk.Frame(body, bg=CARD, padx=24, pady=16)
        content.pack(side="left", fill="both", expand=True)

        # 우측 상단 닫기(✕) 버튼 (안티그래비티 스타일)
        close_row = tk.Frame(content, bg=CARD)
        close_row.pack(fill="x", pady=(0, 2))
        PillButton(
            close_row, text="✕", font=F_SMALL, bg=CARD, hover_bg=HOVER, fg=TEXT2,
            padx=8, pady=3, command=_close_settings,
        ).pack(side="right")

        pages = {}
        tab_btns = {}

        def show_page(key):
            for k, f in pages.items():
                f.pack_forget()
                tab_btns[k].config(bg=SURFACE, fg=TEXT2)
            pages[key].pack(fill="both", expand=True)
            tab_btns[key].config(bg=CARD2, fg=TEXT)

        def add_toggle(parent, label, var, desc="", on_change=None):
            row = tk.Frame(parent, bg=CARD, pady=8)
            row.pack(fill="x")
            left = tk.Frame(row, bg=CARD)
            left.pack(side="left", fill="x", expand=True)
            tk.Label(left, text=label, font=F_LABEL, bg=CARD, fg=TEXT, anchor="w").pack(fill="x")
            if desc:
                tk.Label(left, text=desc, font=F_TINY, bg=CARD, fg=TEXT2, anchor="w").pack(fill="x")

            sw = tk.Canvas(row, width=42, height=22, bg=CARD, highlightthickness=0, cursor="hand2")
            sw.pack(side="right", padx=(8, 0))

            def draw_sw():
                sw.delete("all")
                on = var.get()
                track_col = ACCENT2 if on else BORDER
                sw.create_oval(2, 2, 20, 20, fill=track_col, outline=track_col)
                sw.create_oval(22, 2, 40, 20, fill=track_col, outline=track_col)
                sw.create_rectangle(11, 2, 31, 20, fill=track_col, outline=track_col)
                kx = 22 if on else 4
                sw.create_oval(kx, 4, kx + 14, 18, fill="#ffffff", outline="#ffffff")

            def toggle_sw(e=None):
                var.set(not var.get())
                draw_sw()
                self._save_config()
                if on_change:
                    on_change()

            sw.bind("<Button-1>", toggle_sw)
            draw_sw()

        # 일반 페이지
        p_gen = tk.Frame(content, bg=CARD)
        tk.Label(p_gen, text=self._tr("tab_general"), font=F_TITLE, bg=CARD, fg=TEXT, anchor="w").pack(fill="x", pady=(0, 14))
        add_toggle(
            p_gen, self._tr("auto_update"), self.cfg_auto_update,
            self._tr("auto_update_desc")
        )
        lang_row = tk.Frame(p_gen, bg=CARD)
        lang_row.pack(fill="x", pady=(6, 4))
        tk.Label(lang_row, text=self._tr("lang_label"), font=F_LABEL, bg=CARD, fg=TEXT).pack(side="left")
        code_to_label = dict(LANG_OPTIONS)
        label_to_code = {label: code for code, label in LANG_OPTIONS}
        lang_display = tk.StringVar(value=code_to_label.get(self.cfg_lang.get(), "한국어"))
        lang_cb = ttk.Combobox(
            lang_row, textvariable=lang_display, values=[label for _, label in LANG_OPTIONS],
            state="readonly", width=16, font=F_SMALL, style="Dark.TCombobox"
        )
        lang_cb.pack(side="right")

        def _on_lang_change(_e=None):
            new_lang = label_to_code.get(lang_display.get(), "ko")
            if new_lang != self.cfg_lang.get():
                self.cfg_lang.set(new_lang)
                self._save_config()
                self._switch_theme_live(win)

        lang_cb.bind("<<ComboboxSelected>>", _on_lang_change)
        add_toggle(
            p_gen, self._tr("log_feature"), self.cfg_log_var,
            self._tr("log_feature_desc"),
            on_change=lambda: self._set_log_feature(self.cfg_log_var.get())
        )
        add_toggle(
            p_gen, self._tr("tray_minimize"), self.cfg_minimize_to_tray,
            self._tr("tray_minimize_desc")
        )

        # 화면 테마 선택 (Motrix 스타일 시각적 카드)
        t_row = tk.Frame(p_gen, bg=CARD, pady=8)
        t_row.pack(fill="x")
        tk.Label(t_row, text=self._tr("theme_label"), font=F_LABEL, bg=CARD, fg=TEXT).pack(side="left", anchor="n", pady=6)
        t_cards = tk.Frame(t_row, bg=CARD)
        t_cards.pack(side="right")
        is_light = self.cfg_light_mode.get()

        def _make_theme_card(parent, label_text, light_preview, active, on_click):
            border_col = ACCENT if active else BORDER
            card_wrap = tk.Frame(parent, bg=border_col, padx=2, pady=2, cursor="hand2")
            card_wrap.pack(side="left", padx=(8, 0))
            inner = tk.Frame(card_wrap, bg=CARD2, padx=6, pady=5, cursor="hand2")
            inner.pack()
            prev_bg = "#f3f4f6" if light_preview else "#1e1f26"
            prev_side = "#e5e7eb" if light_preview else "#14151a"
            prev = tk.Canvas(inner, width=68, height=40, bg=prev_bg, highlightthickness=0, cursor="hand2")
            prev.pack()
            prev.create_rectangle(0, 0, 18, 40, fill=prev_side, outline="")
            prev.create_rectangle(24, 8, 60, 14, fill=ACCENT if active else "#6b7280", outline="")
            prev.create_rectangle(24, 20, 52, 24, fill="#9ca3af" if light_preview else "#4b5563", outline="")
            prev.create_rectangle(24, 28, 44, 32, fill="#9ca3af" if light_preview else "#4b5563", outline="")
            lbl = tk.Label(
                inner, text=label_text, font=F_TINY,
                bg=CARD2, fg=ACCENT if active else TEXT2, cursor="hand2"
            )
            lbl.pack(pady=(4, 0))
            for w in (card_wrap, inner, prev, lbl):
                w.bind("<Button-1>", lambda _e: on_click())

        _make_theme_card(
            t_cards, self._tr("theme_dark_short"), False, not is_light,
            lambda: (self.cfg_light_mode.set(False), self._save_config(), self._switch_theme_live(win)) if self.cfg_light_mode.get() else None
        )
        _make_theme_card(
            t_cards, self._tr("theme_light_short"), True, is_light,
            lambda: (self.cfg_light_mode.set(True), self._save_config(), self._switch_theme_live(win)) if not self.cfg_light_mode.get() else None
        )

        # 메인 테마 색 변경 & 초기화
        c_row = tk.Frame(p_gen, bg=CARD, pady=8)
        c_row.pack(fill="x")
        tk.Label(c_row, text=self._tr("accent_color"), font=F_LABEL, bg=CARD, fg=TEXT).pack(side="left")
        c_btns = tk.Frame(c_row, bg=CARD)
        c_btns.pack(side="right")
        PillButton(
            c_btns, text=self._tr("btn_reset"), font=F_SMALL, bg=CARD2, hover_bg=HOVER, fg=TEXT2,
            border=BORDER, padx=12, pady=6,
            command=lambda: (self.cfg_accent.set("#7c3aed"), self._save_config(), self._apply_accent_live())
        ).pack(side="right", padx=(8, 0))
        def pick_color():
            col = colorchooser.askcolor(color=self.cfg_accent.get(), title=self._tr("color_picker_title"), parent=win)
            if col and col[1]:
                self.cfg_accent.set(col[1])
                self._save_config()
                self._apply_accent_live()
        PillButton(
            c_btns, text=self._tr("btn_choose_color"), font=F_SMALL, bg=ACCENT, hover_bg=ACCENT2, fg=_contrast_fg(ACCENT),
            padx=14, pady=6, command=pick_color
        ).pack(side="right")

        upd_row = tk.Frame(p_gen, bg=CARD, pady=12)
        upd_row.pack(fill="x")
        tk.Label(upd_row, text=f"{self._tr('cur_ver_prefix')}{CURRENT_VERSION}", font=F_SMALL, bg=CARD, fg=TEXT2).pack(side="left")
        PillButton(
            upd_row, text=self._tr("check_update_now"), font=F_SMALL, bg=ACCENT, hover_bg=ACCENT2, fg=_contrast_fg(ACCENT),
            padx=16, pady=7, command=lambda: self._check_for_updates(manual=True)
        ).pack(side="right")
        pages["general"] = p_gen

        # 고급 설정 페이지
        p_adv = tk.Frame(content, bg=CARD)
        tk.Label(p_adv, text=self._tr("tab_adv"), font=F_TITLE, bg=CARD, fg=TEXT, anchor="w").pack(fill="x", pady=(0, 14))
        w_row = tk.Frame(p_adv, bg=CARD, pady=8)
        w_row.pack(fill="x")
        tk.Label(w_row, text=self._tr("max_workers_desc"), font=F_LABEL, bg=CARD, fg=TEXT, anchor="w").pack(side="left")
        w_combo = ttk.Combobox(w_row, textvariable=self.cfg_max_workers, values=[1, 2, 3, 4],
                               state="readonly", width=4, font=F_SMALL, style="Dark.TCombobox")
        w_combo.pack(side="right")
        w_combo.bind("<<ComboboxSelected>>", lambda e: self._save_config())

        sp_row = tk.Frame(p_adv, bg=CARD, pady=6)
        sp_row.pack(fill="x")
        tk.Label(sp_row, text=self._tr("speed_limit_label"), font=F_LABEL, bg=CARD, fg=TEXT, anchor="w").pack(side="left")
        sp_combo = ttk.Combobox(
            sp_row, textvariable=self.cfg_speed_limit,
            values=["Unlimited", "10 MB/s", "5 MB/s", "2 MB/s", "1 MB/s", "512 KB/s"],
            state="readonly", width=11, font=F_SMALL, style="Dark.TCombobox"
        )
        sp_combo.pack(side="right")
        sp_combo.bind("<<ComboboxSelected>>", lambda e: self._save_config())

        fn_row = tk.Frame(p_adv, bg=CARD, pady=6)
        fn_row.pack(fill="x")
        tk.Label(fn_row, text=self._tr("filename_template_label"), font=F_LABEL, bg=CARD, fg=TEXT, anchor="w").pack(side="left")
        fn_entry = tk.Entry(
            fn_row, textvariable=self.cfg_filename_template,
            font=F_SMALL, bg=SURFACE, fg=TEXT, insertbackground=TEXT,
            relief="flat", bd=4, width=22
        )
        fn_entry.pack(side="right")
        fn_entry.bind("<FocusOut>", lambda e: self._save_config())
        fn_entry.bind("<Return>", lambda e: self._save_config())
        add_toggle(p_adv, self._tr("prefer_h264"), self.cfg_prefer_h264, self._tr("prefer_h264_desc"))
        add_toggle(p_adv, self._tr("subtitles"), self.cfg_subtitles, self._tr("subtitles_desc"))
        add_toggle(p_adv, self._tr("embed_thumb"), self.cfg_embed_thumb, self._tr("embed_thumb_desc"))
        add_toggle(p_adv, self._tr("playlist_sub"), self.cfg_playlist_sub, self._tr("playlist_sub_desc"))
        pages["advanced"] = p_adv

        # 알림 페이지
        p_noti = tk.Frame(content, bg=CARD)
        tk.Label(p_noti, text=self._tr("tab_noti"), font=F_TITLE, bg=CARD, fg=TEXT, anchor="w").pack(fill="x", pady=(0, 14))
        add_toggle(p_noti, self._tr("notify_done"), self.cfg_notify_done, self._tr("notify_done_desc"))
        add_toggle(p_noti, self._tr("sound_done"), self.cfg_sound_done, self._tr("sound_done_desc"))
        pages["notify"] = p_noti

        # YouTube 계정 페이지
        p_acc = tk.Frame(content, bg=CARD)
        tk.Label(p_acc, text=self._tr("yt_link_title"), font=F_TITLE, bg=CARD, fg=TEXT, anchor="w").pack(fill="x", pady=(0, 6))
        tk.Label(p_acc, text=self._tr("yt_link_desc"), font=F_TINY, bg=CARD, fg=TEXT2, anchor="w", wraplength=410, justify="left").pack(fill="x", pady=(0, 12))

        acc_body = tk.Frame(p_acc, bg=CARD)
        acc_body.pack(fill="both", expand=True)

        def render_account_page():
            for w in acc_body.winfo_children():
                w.destroy()
            src = self.cfg_yt_cookie_source.get()
            linked = bool(src)

            status_card = tk.Frame(acc_body, bg=SURFACE, padx=14, pady=12, highlightbackground=BORDER, highlightthickness=1)
            status_card.pack(fill="x", pady=(0, 12))

            if not linked:
                tk.Label(status_card, text=f"● {self._tr('yt_unlinked')}", font=F_LABEL, bg=SURFACE, fg=TEXT2, anchor="w").pack(fill="x", pady=(0, 8))
                row = tk.Frame(status_card, bg=SURFACE)
                row.pack(fill="x")
                tk.Label(row, text=self._tr("yt_browser_lbl"), font=F_SMALL, bg=SURFACE, fg=TEXT2).pack(side="left", padx=(0, 8))
                browser_map = {"Chrome": "chrome", "Edge": "edge", "Firefox": "firefox", "Whale": "whale", "cookies.txt": "file"}
                sel_var = tk.StringVar(value="Chrome")
                cb = ttk.Combobox(row, textvariable=sel_var, values=list(browser_map.keys()),
                                  state="readonly", width=13, font=F_SMALL, style="Dark.TCombobox")
                cb.pack(side="left", padx=(0, 8))

                def do_link():
                    chosen = browser_map.get(sel_var.get(), "chrome")
                    if chosen == "file":
                        fp = filedialog.askopenfilename(parent=win, title=self._tr("yt_pick_cookie"),
                                                        filetypes=[("Cookie file", "*.txt"), ("All", "*.*")])
                        if not fp:
                            return
                        self.cfg_yt_cookie_file.set(fp)
                    self.cfg_yt_cookie_source.set(chosen)
                    self._sync_yt_cookie_global()
                    self._save_config()
                    self._refresh_yt_lib_btn()
                    render_account_page()

                b_link = tk.Button(row, text=self._tr("yt_link_btn"), font=F_SMALL, bg=ACCENT, fg="#ffffff",
                                   activebackground=ACCENT2, activeforeground="#ffffff", relief="flat",
                                   cursor="hand2", padx=12, pady=5, bd=0, command=do_link)
                b_link.pack(side="right")
                self._bind_hover(b_link, ACCENT, ACCENT2)
            else:
                src_label = os.path.basename(self.cfg_yt_cookie_file.get()) if src == "file" else src.capitalize()
                top_r = tk.Frame(status_card, bg=SURFACE)
                top_r.pack(fill="x")
                tk.Label(top_r, text=f"● {self._tr('yt_linked_as')}: {src_label}", font=F_LABEL, bg=SURFACE, fg=GREEN, anchor="w").pack(side="left")

                def do_unlink():
                    self.cfg_yt_cookie_source.set("")
                    self.cfg_yt_auto_sync.set(False)
                    self._sync_yt_cookie_global()
                    self._save_config()
                    self._refresh_yt_lib_btn()
                    self._schedule_yt_watcher()
                    render_account_page()

                b_unlink = tk.Button(top_r, text=self._tr("yt_unlink_btn"), font=F_SMALL, bg=CARD2, fg=RED,
                                     activebackground=HOVER, activeforeground=RED, relief="flat",
                                     cursor="hand2", padx=10, pady=4, bd=0, command=do_unlink)
                b_unlink.pack(side="right")
                self._bind_hover(b_unlink, CARD2, HOVER)

                # 연동된 경우에만 아래 세부 설정 표시
                add_toggle(acc_body, self._tr("yt_auto_sync"), self.cfg_yt_auto_sync,
                           self._tr("yt_auto_sync_desc"), on_change=self._schedule_yt_watcher)

                target_map = {
                    self._tr("yt_target_sub"): "subscriptions",
                    self._tr("yt_target_wl"): "WL",
                    self._tr("yt_target_ll"): "LL",
                }
                rev_target = {v: k for k, v in target_map.items()}
                t_row = tk.Frame(acc_body, bg=CARD, pady=6)
                t_row.pack(fill="x")
                tk.Label(t_row, text=self._tr("yt_sync_target"), font=F_LABEL, bg=CARD, fg=TEXT).pack(side="left")
                t_disp = tk.StringVar(value=rev_target.get(self.cfg_yt_sync_target.get(), self._tr("yt_target_sub")))
                t_cb = ttk.Combobox(t_row, textvariable=t_disp, values=list(target_map.keys()),
                                    state="readonly", width=16, font=F_SMALL, style="Dark.TCombobox")
                t_cb.pack(side="right")
                def on_target_sel(_e=None):
                    self.cfg_yt_sync_target.set(target_map.get(t_disp.get(), "subscriptions"))
                    self._save_config()
                t_cb.bind("<<ComboboxSelected>>", on_target_sel)

                iv_map = {"15m": 15, "30m": 30, "1h": 60, "6h": 360}
                rev_iv = {v: k for k, v in iv_map.items()}
                i_row = tk.Frame(acc_body, bg=CARD, pady=6)
                i_row.pack(fill="x")
                tk.Label(i_row, text=self._tr("yt_sync_interval"), font=F_LABEL, bg=CARD, fg=TEXT).pack(side="left")
                iv_disp = tk.StringVar(value=rev_iv.get(self.cfg_yt_sync_interval.get(), "1h"))
                iv_cb = ttk.Combobox(i_row, textvariable=iv_disp, values=list(iv_map.keys()),
                                     state="readonly", width=10, font=F_SMALL, style="Dark.TCombobox")
                iv_cb.pack(side="right")
                def on_iv_sel(_e=None):
                    self.cfg_yt_sync_interval.set(iv_map.get(iv_disp.get(), 60))
                    self._save_config()
                    self._schedule_yt_watcher()
                iv_cb.bind("<<ComboboxSelected>>", on_iv_sel)

                b_now = tk.Button(acc_body, text=self._tr("yt_dl_now"), font=F_SMALL, bg=ACCENT, fg="#ffffff",
                                  activebackground=ACCENT2, activeforeground="#ffffff", relief="flat",
                                  cursor="hand2", padx=12, pady=6, bd=0,
                                  command=lambda: self._download_yt_target(self.cfg_yt_sync_target.get()))
                b_now.pack(anchor="w", pady=(10, 0))
                self._bind_hover(b_now, ACCENT, ACCENT2)

        render_account_page()
        pages["account"] = p_acc

        for key, title in [("general", self._tr("tab_general")), ("advanced", self._tr("tab_adv")), ("notify", self._tr("tab_noti")), ("account", self._tr("tab_account"))]:
            b = tk.Button(
                sidebar, text=f"  {title}", font=F_LABEL, bg=SURFACE, fg=TEXT2,
                activebackground=CARD2, activeforeground=TEXT, anchor="w",
                relief="flat", cursor="hand2", padx=14, pady=10, bd=0,
                command=lambda k=key: show_page(k))
            b.pack(fill="x", padx=8, pady=(8 if key == "general" else 2, 2))
            tab_btns[key] = b

        def _backup_cfg():
            dst = filedialog.asksaveasfilename(
                parent=win, defaultextension=".json",
                filetypes=[("JSON", "*.json")], initialfile="clipdock_config_backup.json",
            )
            if dst:
                try:
                    self._save_config()
                    export_config(self._config_path(), dst)
                    messagebox.showinfo("ClipDock", "설정이 백업되었습니다.", parent=win)
                except Exception as exc:
                    messagebox.showerror("ClipDock", f"백업 실패: {exc}", parent=win)

        def _restore_cfg():
            src = filedialog.askopenfilename(
                parent=win, filetypes=[("JSON", "*.json")],
            )
            if src:
                try:
                    import_config(src, self._config_path())
                    self._load_config()
                    messagebox.showinfo("ClipDock", "설정이 복원되었습니다.", parent=win)
                except Exception as exc:
                    messagebox.showerror("ClipDock", f"복원 실패: {exc}", parent=win)

        cfg_io_row = tk.Frame(sidebar, bg=SURFACE)
        cfg_io_row.pack(side="bottom", fill="x", padx=8, pady=8)
        tk.Button(
            cfg_io_row, text=self._tr("btn_backup"), font=F_TINY, bg=CARD2, fg=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0, command=_backup_cfg,
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        tk.Button(
            cfg_io_row, text=self._tr("btn_restore"), font=F_TINY, bg=CARD2, fg=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0, command=_restore_cfg,
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))

        show_page("general")

    def _apply_accent_live(self):
        old_accent = ACCENT
        self._apply_palette()
        new_fg = _contrast_fg(ACCENT)

        def _walk(widget):
            for w in widget.winfo_children():
                if isinstance(w, PillButton) and getattr(w, "_bg", None) == old_accent:
                    w._bg = ACCENT
                    w._hover_bg = ACCENT2
                    w._fg = new_fg
                    w._redraw()
                elif isinstance(w, tk.Label):
                    try:
                        if w.cget("fg") == old_accent:
                            w.config(fg=ACCENT)
                    except tk.TclError:
                        pass
                elif isinstance(w, tk.Frame):
                    try:
                        if w.cget("bg") == old_accent:
                            w.config(bg=ACCENT)
                    except tk.TclError:
                        pass
                _walk(w)

        _walk(self.root)
        self._set_status(self._tr("status_theme_changed"), GREEN)

    def _switch_theme_live(self, settings_win=None):
        apply_rounded_window(self.root, caption_hex=SURFACE, text_hex=TEXT, dark_mode=not self.cfg_light_mode.get())
        if settings_win and settings_win.winfo_exists():
            settings_win.destroy()
        self._save_history()
        for w in list(self.root.winfo_children()):
            w.destroy()
        self._items.clear()
        self._apply_palette()
        self._init_icons()
        self._build_ui()
        self._load_history(auto_resume=False)
        if not self._log_visible:
            self._log_visible = True
            self._toggle_log_panel()
        self._set_status(self._tr("status_theme_changed"), GREEN)
        self._open_settings()

    def _toggle_url_bar(self):
        if self._url_bar_visible:
            self.url_bar.pack_forget()
            self._url_bar_visible = False
        else:
            self.url_bar.pack(fill="x", after=self.root.winfo_children()[0].winfo_children()[1])
            self._url_bar_visible = True

    def _set_log_feature(self, enabled: bool):
        if enabled:
            anchor_btn = self.upgrade_btn if not is_frozen() else self.url_toggle_btn
            self.log_toggle_btn.pack(side="right", padx=(6, 0), before=anchor_btn)
        else:
            self.log_toggle_btn.pack_forget()
            if self._log_visible:
                self._toggle_log_panel()

    def _toggle_log_panel(self):
        if self._log_visible:
            self.log_card.grid_remove()
            self.body.grid_columnconfigure(1, weight=0, minsize=0)
            self._log_visible = False
            self.log_toggle_btn.config(fg=TEXT2)
        else:
            self.body.grid_columnconfigure(1, weight=0, minsize=310)
            self.log_card.grid()
            self._log_visible = True
            self.log_toggle_btn.config(fg=TEXT)

    def _set_filter(self, key):
        self.filter_var.set(key)
        for k, b in self._tab_btns.items():
            b.config(fg=ACCENT3 if k == key else TEXT2)
        self._refresh_list_visibility()

    def _refresh_list_visibility(self):
        f = self.filter_var.get()
        q = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        visible_count = 0
        for item in self._items:
            item["frame"].pack_forget()
            is_active = bool(item.get("active", False))
            has_files = bool(item.get("files"))
            if f == "all":
                match_filter = True
            elif f in ("video", "audio"):
                match_filter = (item["kind"] == f)
            elif f == "active":
                match_filter = is_active
            elif f == "done":
                match_filter = (not is_active and has_files)
            elif f == "err":
                match_filter = (not is_active and not has_files)
            else:
                match_filter = True
            if match_filter and q:
                title_txt = item["title"].cget("text").lower()
                if q not in title_txt:
                    match_filter = False
            if match_filter:
                item["frame"].pack(fill="x", padx=8, pady=4)
                visible_count += 1
        if visible_count == 0:
            self.empty_frame.pack(fill="x")
        else:
            self.empty_frame.pack_forget()

    def _check_clipboard_banner(self):
        try:
            txt = self.root.clipboard_get().strip()
        except Exception:
            return
        if not txt or txt == self._dismissed_clip:
            return
        first_line = txt.splitlines()[0].strip()
        if "youtube.com/" not in first_line and "youtu.be/" not in first_line:
            return
        if any(it.get("url") == first_line and it.get("status") in ("wait", "dl") for it in self._items):
            return
        self._detected_clip_url = txt
        preview = first_line if len(first_line) <= 62 else first_line[:59] + "..."
        self.clip_banner_lbl.config(text=f"{self._tr('clip_detected')}{preview}")
        if not self.clip_banner.winfo_ismapped():
            self.clip_banner.pack(fill="x", before=self.body)

    def _dismiss_clip_banner(self):
        self._dismissed_clip = self._detected_clip_url
        self.clip_banner.pack_forget()

    def _download_clip_banner(self):
        txt = self._detected_clip_url
        self._dismissed_clip = txt
        self.clip_banner.pack_forget()
        if txt:
            self._paste_and_download()

    def _add_download_item(self, url: str, fmt: str, quality: str, save_path: str):
        kind = "audio" if fmt == "mp3" else "video"
        card = tk.Frame(self.list_frame, bg=CARD, padx=10, pady=8, highlightbackground=BORDER, highlightthickness=1)

        thumb_lbl = tk.Label(card, image=self._icons.get("video"), bg=INPUT, width=64, height=36)
        thumb_lbl.pack(side="left", padx=(0, 10))

        info = tk.Frame(card, bg=CARD)
        info.pack(side="left", fill="x", expand=True)

        title_lbl = tk.Label(info, text=unicodedata.normalize("NFC", url), font=F_BTN, bg=CARD, fg=TEXT, anchor="w")
        title_lbl.pack(fill="x")

        meta_lbl = tk.Label(info, text=f"{fmt.upper()} · {quality} · {self._tr('meta_waiting')}", font=F_TINY, bg=CARD, fg=TEXT2, anchor="w")
        meta_lbl.pack(fill="x", pady=(2, 4))

        pbar = ttk.Progressbar(info, mode="determinate", maximum=100, style="Modern.Horizontal.TProgressbar")
        pbar.pack(fill="x")

        open_btn = tk.Button(
            card, text=self._tr("btn_folder"), image=self._icons.get("folder"), compound="left",
            font=F_TINY, bg=CARD2, fg=TEXT2, activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0,
            state="disabled", command=lambda p=save_path: self._open_folder(p))
        open_btn.pack(side="right", padx=(6, 0))

        retry_btn = tk.Button(
            card, text=self._tr("btn_retry"), font=F_TINY, bg=CARD2, fg=AMBER,
            activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0)
        # 실패 시에만 pack

        pause_btn = tk.Button(
            card, text=self._tr("btn_pause"), font=F_TINY, bg=CARD2, fg=TEXT2,
            activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=7, pady=4, bd=0)
        pause_btn.pack(side="right", padx=(6, 0))

        del_btn = tk.Button(
            card, text="✕", font=F_TINY, bg=CARD2, fg=TEXT2,
            activebackground=RED, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=6, pady=4, bd=0)
        del_btn.pack(side="right", padx=(6, 0))

        p_ev = threading.Event()
        p_ev.set()
        c_ev = threading.Event()

        item = {
            "url": url, "kind": kind, "fmt": fmt, "quality": quality, "save_path": save_path,
            "frame": card, "thumb": thumb_lbl, "title": title_lbl,
            "meta": meta_lbl, "pbar": pbar, "open_btn": open_btn,
            "pause_btn": pause_btn, "retry_btn": retry_btn, "del_btn": del_btn,
            "files": [], "temp_files": set(), "thumb_normal": None, "thumb_play": None,
            "pause_event": p_ev, "cancel_event": c_ev, "is_paused": False, "active": True,
        }
        pause_btn.config(command=lambda it=item: self._toggle_item_pause(it))
        open_btn.config(command=lambda it=item: self._open_item_location(it))
        thumb_lbl.bind("<Enter>", lambda e, it=item: self._on_thumb_enter(it))
        thumb_lbl.bind("<Leave>", lambda e, it=item: self._on_thumb_leave(it))
        thumb_lbl.bind("<Button-1>", lambda e, it=item: self._play_item(it))
        retry_btn.config(command=lambda it=item: self._retry_item(it))
        del_btn.config(command=lambda it=item, b=del_btn: self._on_item_x(it, b))
        for w in (card, thumb_lbl, title_lbl, meta_lbl):
            w.bind("<Button-3>", lambda e, it=item: self._show_card_context_menu(e, it))
        self._items.insert(0, item)
        self._refresh_list_visibility()
        return item

    def _show_card_context_menu(self, event, item):
        menu = tk.Menu(self.root, tearoff=0, bg=CARD2, fg=TEXT, activebackground=ACCENT, activeforeground=TEXT)
        has_files = bool(item.get("files"))
        is_active = bool(item.get("active", False))
        menu.add_command(
            label=self._tr("menu_play"), state="normal" if has_files else "disabled",
            command=lambda: self._play_item(item))
        menu.add_command(
            label=self._tr("menu_reveal"), state="normal" if has_files else "disabled",
            command=lambda: self._open_item_location(item))
        menu.add_command(label=self._tr("menu_copy_url"), command=lambda: self._copy_item_url(item))
        menu.add_separator()
        menu.add_command(
            label=self._tr("menu_retry"), state="normal" if (not is_active and not has_files) else "disabled",
            command=lambda: self._retry_item(item))
        menu.add_command(label=self._tr("menu_remove_only"), command=lambda: self._remove_item_only(item))
        menu.add_command(label=self._tr("menu_remove_files"), command=lambda: self._remove_item_files(item))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _copy_item_url(self, item):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(item["url"])
            self.status_label.config(text=self._tr("status_url_copied"))
        except Exception:
            pass

    def _retry_all_failed(self):
        failed = [it for it in list(self._items) if not it.get("active", False) and not it.get("files")]
        if not failed:
            self.status_label.config(text=self._tr("status_no_retry"))
            return
        for it in failed:
            self._retry_item(it)

    def _clear_done_items(self):
        done_items = [it for it in list(self._items) if not it.get("active", False) and it.get("files")]
        if not done_items:
            self.status_label.config(text=self._tr("status_no_done"))
            return
        for it in done_items:
            it["frame"].destroy()
            if it in self._items:
                self._items.remove(it)
        self._refresh_list_visibility()
        self.status_label.config(text=self._tr("status_cleared_done").format(n=len(done_items)))

    def _show_clear_all_menu(self):
        if not self._items:
            return
        menu = tk.Menu(self.root, tearoff=0, bg=CARD2, fg=TEXT, activebackground=ACCENT, activeforeground=_contrast_fg(ACCENT))
        menu.add_command(label=self._tr("clear_list_only"), command=lambda: self._clear_all_items(delete_files=False))
        menu.add_command(label=self._tr("clear_list_and_files"), command=lambda: self._clear_all_items(delete_files=True))
        try:
            menu.tk_popup(
                self.clear_all_btn.winfo_rootx(),
                self.clear_all_btn.winfo_rooty() + self.clear_all_btn.winfo_height()
            )
        finally:
            menu.grab_release()

    def _remove_item_files(self, item):
        candidates = list(item.get("files", [])) + list(item.get("temp_files", []))
        for fp in candidates:
            if not fp:
                continue
            for p in (fp, fp + ".part", fp + ".ytdl"):
                if os.path.exists(p):
                    try:
                        os.remove(p)
                    except OSError:
                        pass

    def _clear_all_items(self, delete_files: bool = False):
        for it in list(self._items):
            if it.get("active"):
                it["cancel_event"].set()
                it["pause_event"].set()
            if delete_files:
                self._remove_item_files(it)
            for tk_key in ("thumb_normal", "thumb_play"):
                ref = it.get(tk_key)
                if ref in self._thumb_refs:
                    self._thumb_refs.remove(ref)
            it["frame"].destroy()
        self._items.clear()
        self._refresh_list_visibility()

    def _toggle_item_pause(self, item):
        if not item.get("active"):
            return
        if item["is_paused"]:
            item["pause_event"].set()
            item["is_paused"] = False
            item["pause_btn"].config(text=self._tr("btn_pause"), fg=TEXT2)
            item["meta"].config(text=f"{item['fmt'].upper()} · {self._tr('meta_resumed')}", fg=TEXT2)
        else:
            item["pause_event"].clear()
            item["is_paused"] = True
            item["pause_btn"].config(text=self._tr("btn_resume"), fg=AMBER)
            item["meta"].config(text=f"{item['fmt'].upper()} · {self._tr('meta_paused')}", fg=AMBER)

    def _on_item_x(self, item, btn):
        if item.get("active"):
            item["cancel_event"].set()
            item["pause_event"].set()
            item["meta"].config(text=f"{item['fmt'].upper()} · {self._tr('meta_cancelling')}", fg=AMBER)
        else:
            self._show_delete_menu(item, btn)

    def _show_delete_menu(self, item, btn):
        menu = tk.Menu(self.root, tearoff=0, bg=CARD2, fg=TEXT, activebackground=ACCENT, activeforeground=TEXT)
        menu.add_command(label=self._tr("menu_del_only"), command=lambda: self._delete_item(item, delete_file=False))
        menu.add_command(label=self._tr("menu_del_files"), command=lambda: self._delete_item(item, delete_file=True))
        try:
            menu.tk_popup(btn.winfo_rootx(), btn.winfo_rooty() + btn.winfo_height())
        finally:
            menu.grab_release()

    def _delete_item(self, item, delete_file: bool = False):
        if item.get("active"):
            item["cancel_event"].set()
            item["pause_event"].set()
        if delete_file:
            self._remove_item_files(item)
        if item in self._items:
            self._items.remove(item)
        for tk_key in ("thumb_normal", "thumb_play"):
            ref = item.get(tk_key)
            if ref in self._thumb_refs:
                self._thumb_refs.remove(ref)
        item["frame"].destroy()
        self._refresh_list_visibility()

    def _retry_item(self, item):
        if self.is_running:
            messagebox.showwarning(self._tr("warn_busy_title"), self._tr("warn_busy_dl"))
            return
        item["retry_btn"].pack_forget()
        item["pbar"].config(value=0)
        item["meta"].config(text=f"{item['fmt'].upper()} · {item['quality']} · {self._tr('meta_retrying')}", fg=TEXT2)
        self.is_running = True
        self.is_paused = False
        self._pause_event.set()
        self._cancel_event.clear()
        self._set_dl_controls(True)
        threading.Thread(
            target=self._worker,
            args=([item], item["save_path"], item["fmt"], item["quality"]),
            daemon=True
        ).start()

    def _set_item_thumb(self, item, thumb_url: str):
        if not thumb_url or Image is None:
            return
        def loader():
            try:
                with urllib.request.urlopen(thumb_url, timeout=5) as res:
                    raw = res.read()
                im = Image.open(io.BytesIO(raw)).convert("RGBA").resize((64, 36), Image.LANCZOS)
                tk_normal = ImageTk.PhotoImage(im)

                # 호버 시 4x 슈퍼샘플링으로 깔끔한 원형 재생 버튼 오버레이 생성
                overlay = Image.new("RGBA", (256, 144), (0, 0, 0, 110))
                d = ImageDraw.Draw(overlay)
                cx, cy, r = 128, 72, 42
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 20, 28, 200), outline=(255, 255, 255, 220), width=5)
                d.polygon([(cx - 14, cy - 22), (cx - 14, cy + 22), (cx + 24, cy)], fill=(255, 255, 255, 245))
                overlay = overlay.resize((64, 36), Image.LANCZOS)
                im_play = Image.alpha_composite(im, overlay)
                tk_play = ImageTk.PhotoImage(im_play)

                def apply():
                    self._thumb_refs.extend([tk_normal, tk_play])
                    item["thumb_normal"] = tk_normal
                    item["thumb_play"] = tk_play
                    item["thumb"].config(image=tk_normal, width=64, height=36)
                self.root.after(0, apply)
            except Exception:
                pass
        threading.Thread(target=loader, daemon=True).start()

    def _on_thumb_enter(self, item):
        if item.get("files") and item.get("thumb_play"):
            item["thumb"].config(image=item["thumb_play"], cursor="hand2")

    def _on_thumb_leave(self, item):
        if item.get("thumb_normal"):
            item["thumb"].config(image=item["thumb_normal"], cursor="")

    def _play_item(self, item):
        for fp in item.get("files", []):
            if fp and os.path.exists(fp):
                os.startfile(fp)
                return

    def _open_item_location(self, item):
        for fp in item.get("files", []):
            if fp and os.path.exists(fp):
                subprocess.Popen(["explorer", "/select,", os.path.normpath(fp)])
                return
        self._open_folder(item.get("save_path"))

    def _set_status(self, text: str, color: str = TEXT2):
        self.status_label.config(text=text, fg=color)

    def _log(self, msg: str, tag: str = "info"):
        def append():
            self.log_box.config(state="normal")
            self.log_box.insert("end", msg + "\n", tag)
            self.log_box.see("end")
            self.log_box.config(state="disabled")
        self.root.after(0, append)

    def _clear_log(self):
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

    def _ph_clear(self, e):
        if self.url_entry.get("1.0", "end-1c").strip() == "https://www.youtube.com/watch?v=...":
            self.url_entry.delete("1.0", "end")
            self.url_entry.config(fg=TEXT)

    def _ph_restore(self, e):
        if not self.url_entry.get("1.0", "end-1c").strip():
            self.url_entry.insert("1.0", "https://www.youtube.com/watch?v=...")
            self.url_entry.config(fg=TEXT2)

    def _clear_url(self):
        self.url_entry.delete("1.0", "end")

    def _get_url(self):
        url = self.url_entry.get("1.0", "end-1c").strip()
        return "" if url == "https://www.youtube.com/watch?v=..." else url

    def _browse(self):
        p = filedialog.askdirectory(initialdir=self.download_path.get())
        if p:
            self.download_path.set(p)
            short = os.path.basename(p.rstrip("\\/")) or p
            self.path_btn.config(text=f" {short}")
            self.path_label.config(text=f"{self._tr('save_prefix')}{p}")

    def _on_fmt(self):
        if self.format_var.get() == "mp3":
            self.qual_menu.set(self._tr("audio_only"))
            self.qual_menu.config(state="disabled")
        else:
            if self.qual_menu.get() in {d.get("audio_only", "오디오만") for d in I18N.values()}:
                self.qual_menu.set("최고 화질")
            self.qual_menu.config(state="readonly")

    def _open_folder(self, path=None):
        p = path or self._last_save_path or self.download_path.get()
        if p and os.path.isdir(p):
            os.startfile(p)

    def _on_ctrl_key(self, event=None):
        if not event:
            return
        if event.keycode == 70:
            self._focus_search()
        elif event.keycode == 86:
            if self.root.focus_get() == self.url_entry:
                return
            self._paste_and_download()
    def _sync_yt_cookie_global(self):
        _YT_COOKIE_CFG["source"] = self.cfg_yt_cookie_source.get()
        _YT_COOKIE_CFG["file"] = self.cfg_yt_cookie_file.get()

    def _refresh_yt_lib_btn(self):
        if not hasattr(self, "yt_lib_btn"):
            return
        if self.cfg_yt_cookie_source.get():
            if not self.yt_lib_btn.winfo_ismapped():
                self.yt_lib_btn.pack(side="left", padx=(0, 8), after=self.path_btn)
        else:
            if self.yt_lib_btn.winfo_ismapped():
                self.yt_lib_btn.pack_forget()

    def _yt_target_url(self, target):
        if target == "WL":
            return "https://www.youtube.com/playlist?list=WL"
        if target == "LL":
            return "https://www.youtube.com/playlist?list=LL"
        return "https://www.youtube.com/feed/subscriptions"

    def _download_yt_target(self, target):
        url = self._yt_target_url(target)
        self.url_var.set(url)
        self._start_download()

    def _open_yt_library_dialog(self):
        if not self.cfg_yt_cookie_source.get():
            return
        win = tk.Toplevel(self.root)
        win.title(self._tr("yt_lib_title"))
        win.configure(bg=CARD)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text=self._tr("yt_lib_title"), font=F_TITLE, bg=CARD, fg=TEXT).pack(padx=20, pady=(16, 12), anchor="w")
        for key, label in [
            ("subscriptions", self._tr("yt_target_sub")),
            ("WL", self._tr("yt_target_wl")),
            ("LL", self._tr("yt_target_ll")),
        ]:
            b = tk.Button(
                win, text=label, font=F_LABEL, bg=SURFACE, fg=TEXT,
                activebackground=ACCENT, activeforeground="#ffffff",
                relief="flat", cursor="hand2", padx=16, pady=10, bd=0, width=28,
                command=lambda k=key: (win.destroy(), self._download_yt_target(k)))
            b.pack(padx=20, pady=4, fill="x")
            self._bind_hover(b, SURFACE, HOVER)
        tk.Frame(win, bg=CARD, height=12).pack()

    def _schedule_yt_watcher(self):
        if getattr(self, "_yt_watch_after_id", None):
            try:
                self.root.after_cancel(self._yt_watch_after_id)
            except Exception:
                pass
            self._yt_watch_after_id = None
        if self.cfg_yt_cookie_source.get() and self.cfg_yt_auto_sync.get():
            ms = max(15, self.cfg_yt_sync_interval.get()) * 60 * 1000
            self._yt_watch_after_id = self.root.after(ms, self._on_yt_watch_tick)

    def _on_yt_watch_tick(self):
        self._yt_watch_after_id = None
        if self.cfg_yt_cookie_source.get() and self.cfg_yt_auto_sync.get():
            threading.Thread(target=self._run_yt_watch_once, daemon=True).start()
            self._schedule_yt_watcher()

    def _run_yt_watch_once(self):
        if yt_dlp is None:
            return
        base = os.path.dirname(os.path.abspath(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))
        archive_path = os.path.join(base, "yt_archive.txt")
        seen = set()
        if os.path.isfile(archive_path):
            try:
                with open(archive_path, "r", encoding="utf-8") as f:
                    for line in f:
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            seen.add(parts[1])
            except Exception:
                pass

        url = self._yt_target_url(self.cfg_yt_sync_target.get())
        opts = _make_opts({"extract_flat": True, "playlistend": 15, "ignoreerrors": True})
        new_urls = []
        new_ids = []
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
            for entry in (info or {}).get("entries") or []:
                if not entry:
                    continue
                vid = entry.get("id")
                if vid and vid not in seen:
                    new_ids.append(vid)
                    new_urls.append(f"https://www.youtube.com/watch?v={vid}")
        except Exception as e:
            self.root.after(0, lambda err=e: self._log(f"[YouTube AutoSync] {err}", AMBER))
            return

        if new_ids:
            try:
                with open(archive_path, "a", encoding="utf-8") as f:
                    for vid in new_ids:
                        f.write(f"youtube {vid}\n")
            except Exception:
                pass
            for vurl in new_urls:
                self.root.after(0, lambda u=vurl: (self.url_var.set(u), self._start_download()))

    def _paste_and_download(self):
        try:
            clip = self.root.clipboard_get().strip()
        except Exception:
            clip = ""
        if not clip or not re.search(r'https?://', clip):
            messagebox.showinfo(self._tr("clip_invalid_title"), self._tr("clip_invalid_msg"))
            return
        self._begin_urls(clip)

    def _start_download(self):
        url = self._get_url()
        if not url:
            messagebox.showwarning(self._tr("url_required_title"), self._tr("url_required_msg"))
            return
        self._begin_urls(url)

    def _begin_urls(self, raw_text: str):
        save_path = self.download_path.get()
        if not os.path.isdir(save_path):
            messagebox.showerror(self._tr("path_error_title"), self._tr("path_error_msg"))
            return
        urls = [u.strip() for u in re.split(r'[\s,]+', raw_text) if u.strip()]
        if not urls:
            return

        has_collection = any(
            re.search(r'(list=|/playlist|/channel/|/@|/c/|/user/)', u)
            for u in urls
        )
        if has_collection:
            self._set_status(self._tr("status_fetching_list"), AMBER)
            self._log("재생목록/채널 URL 감지: 개별 영상 목록 추출 중...", "info")
            self.paste_btn.config(state="disabled")
            self.dl_btn.config(state="disabled")

            def expand_worker():
                expanded = []
                flat_opts = {"quiet": True, "no_warnings": True, "extract_flat": "in_playlist"}

                def collect_entries(ydl, target_url, depth=0):
                    if depth > 2:
                        return
                    info = ydl.extract_info(target_url, download=False)
                    if not info:
                        return
                    if "entries" in info:
                        for entry in info["entries"]:
                            if not entry:
                                continue
                            if "entries" in entry or entry.get("_type") == "playlist":
                                sub_url = entry.get("url") or entry.get("webpage_url")
                                if sub_url:
                                    collect_entries(ydl, sub_url, depth + 1)
                            else:
                                vid_url = entry.get("url") or entry.get("webpage_url")
                                if vid_url:
                                    if re.search(r'/(videos|shorts|streams|live)(\?|$)', vid_url):
                                        collect_entries(ydl, vid_url, depth + 1)
                                    else:
                                        if not vid_url.startswith("http"):
                                            vid_url = f"https://www.youtube.com/watch?v={vid_url}"
                                        expanded.append(vid_url)
                    else:
                        expanded.append(target_url)

                try:
                    with yt_dlp.YoutubeDL(flat_opts) as ydl:
                        for u in urls:
                            collect_entries(ydl, u)
                except Exception as ex:
                    self._log(f"목록 추출 실패, 원본 URL로 진행: {ex}", "warn")
                    if not expanded:
                        expanded = urls

                def on_done():
                    self.paste_btn.config(state="normal")
                    self.dl_btn.config(state="normal")
                    if not expanded:
                        self._set_status(self._tr("status_no_videos"), RED)
                        return
                    if len(expanded) > 1:
                        if not messagebox.askyesno(self._tr("playlist_detected_title"), self._tr("playlist_detected_msg").format(n=len(expanded))):
                            self._set_status(self._tr("status_cancelled"), TEXT2)
                            return
                    self._start_queue(expanded, save_path)

                self.root.after(0, on_done)

            threading.Thread(target=expand_worker, daemon=True).start()
        else:
            self._start_queue(urls, save_path)

    def _start_queue(self, urls, save_path):

        self.is_running = True
        self.is_paused = False
        self._pause_event.set()
        self._cancel_event.clear()
        self._last_save_path = save_path
        self._set_dl_controls(True)
        self._set_status(self._tr("status_downloading").format(done=0, total=len(urls)), AMBER)
        self._log(f"시작 ({len(urls)}개): {urls[0]}" + (" 외" if len(urls) > 1 else ""), "warn")

        fmt = self.format_var.get()
        quality = self.quality_var.get()

        # 대량 목록(예: 700개 이상) 시 UI 응답없음 방지를 위해 20개씩 배치로 카드 생성
        if len(urls) <= 25:
            items = [self._add_download_item(u, fmt, quality, save_path) for u in urls]
            threading.Thread(target=self._worker, args=(items, save_path, fmt, quality), daemon=True).start()
        else:
            items = []
            batch_size = 20

            def add_batch(start_idx=0):
                end_idx = min(start_idx + batch_size, len(urls))
                for u in urls[start_idx:end_idx]:
                    items.append(self._add_download_item(u, fmt, quality, save_path))
                if end_idx < len(urls):
                    self._set_status(self._tr("status_building_list").format(done=end_idx, total=len(urls)), AMBER)
                    self.root.after(20, lambda: add_batch(end_idx))
                else:
                    threading.Thread(target=self._worker, args=(items, save_path, fmt, quality), daemon=True).start()

            add_batch(0)

    def _set_dl_controls(self, running: bool):
        st_run = "disabled" if running else "normal"
        st_ctl = "normal" if running else "disabled"
        self.root.after(0, lambda: self.paste_btn.config(state=st_run))
        self.root.after(0, lambda: self.dl_btn.config(state=st_run))
        self.root.after(0, lambda: self.pause_btn.config(state=st_ctl, text=self._tr("pause")))
        self.root.after(0, lambda: self.cancel_btn.config(state=st_ctl))

    def _toggle_pause(self):
        if not self.is_running:
            return
        if self.is_paused:
            self._pause_event.set()
            self.is_paused = False
            self.pause_btn.config(text=self._tr("pause"))
            self._set_status(self._tr("status_resumed"), AMBER)
        else:
            self._pause_event.clear()
            self.is_paused = True
            self.pause_btn.config(text=self._tr("btn_resume_space"))
            self._set_status(self._tr("status_paused"), AMBER)

    def _cancel_download(self):
        if not self.is_running:
            return
        self._cancel_event.set()
        self._pause_event.set()
        self._set_status(self._tr("status_cancelling"), RED)

    def _start_self_upgrade(self):
        if self.is_running:
            messagebox.showwarning(self._tr("warn_busy_title"), self._tr("warn_busy_upgrade"))
            return
        if is_frozen():
            messagebox.showinfo(self._tr("info_title"), self._tr("exe_upgrade_info"))
            return

        self.upgrade_btn.config(state="disabled")
        self._set_status(self._tr("status_upgrading"), AMBER)
        self._log("yt-dlp / imageio-ffmpeg 업그레이드 시작...", "info")

        def worker():
            global yt_dlp, FFMPEG_EXE
            try:
                _silent_install("--upgrade", "--pre", "yt-dlp", "imageio-ffmpeg")
                for mod_name in list(sys.modules):
                    if mod_name == "yt_dlp" or mod_name.startswith("yt_dlp.") or mod_name == "imageio_ffmpeg" or mod_name.startswith("imageio_ffmpeg."):
                        sys.modules.pop(mod_name, None)
                import yt_dlp as yt
                yt_dlp = yt
                import imageio_ffmpeg as iio
                FFMPEG_EXE = iio.get_ffmpeg_exe()
                ver = getattr(yt_dlp, "version", None)
                ver_str = getattr(ver, "__version__", "") if ver else ""
                msg = self._tr("upgrade_done_ver").format(ver=ver_str) if ver_str else self._tr("upgrade_done")
                self._log(msg, "ok")
                self.root.after(0, lambda m=msg: self._set_status(m, GREEN))
                self.root.after(0, lambda m=msg: messagebox.showinfo(self._tr("done_title"), m))
            except Exception as e:
                err_msg = str(e)
                self._log(f"라이브러리 업그레이드 실패: {err_msg}", "err")
                self.root.after(0, lambda: self._set_status(self._tr("status_upgrade_fail"), RED))
                self.root.after(0, lambda m=err_msg: messagebox.showerror(self._tr("err_title"), self._tr("upgrade_fail_msg").format(m=m)))
            finally:
                self.root.after(0, lambda: self.upgrade_btn.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()

    def _send_windows_toast(self, title: str, msg: str, file_path: str = ""):
        if os.name != "nt":
            return
        try:
            from winotify import Notification
            ico = get_icon_path("icon.png")
            if not os.path.exists(ico):
                ico = get_icon_path("icon.ico")
            if os.path.exists(ico):
                try:
                    from PIL import Image
                    toast_ico = os.path.join(tempfile.gettempdir(), "clipdock_toast_96.png")
                    if not os.path.exists(toast_ico):
                        with Image.open(ico) as im:
                            im.convert("RGBA").resize((96, 96), Image.Resampling.LANCZOS).save(toast_ico, "PNG")
                    ico = toast_ico
                except Exception:
                    pass
            toast = Notification(
                app_id="ClipDock",
                title=title,
                msg=msg,
                icon=ico if os.path.exists(ico) else "",
                launch=sys.executable if is_frozen() else ""
            )
            if file_path and os.path.exists(file_path):
                toast.add_actions(label=self._tr("toast_play"), launch=file_path)
            toast.show()
            return
        except Exception:
            pass
        ps_script = (
            "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null;"
            "$t = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);"
            f"$t.GetElementsByTagName('text')[0].AppendChild($t.CreateTextNode('{title}')) > $null;"
            f"$t.GetElementsByTagName('text')[1].AppendChild($t.CreateTextNode('{msg}')) > $null;"
            "$n = [Windows.UI.Notifications.ToastNotification]::new($t);"
            "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('ClipDock').Show($n);"
        )
        try:
            subprocess.Popen(
                ["powershell", "-NoProfile", "-Command", ps_script],
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        except Exception:
            pass

    def _worker(self, items, save_path, fmt, quality):
        def h264_fmt(max_h):
            h = f"[height<={max_h}]" if max_h else ""
            return (f"bestvideo[vcodec^=avc1]{h}+bestaudio[ext=m4a]"
                    f"/bestvideo[vcodec^=avc1]{h}+bestaudio"
                    f"/best[ext=mp4]{h}/best")

        quality_map = {lbl: h264_fmt(None) for lbl in BEST_QUALITY_LABELS}
        quality_map.update({"1080p": h264_fmt(1080),
                       "720p": h264_fmt(720), "480p": h264_fmt(480), "360p": h264_fmt(360)})

        def download_one(item):
            if self._cancel_event.is_set():
                raise Exception("취소됨")

            url = item["url"]
            downloaded_files = []
            meta_loaded = False

            def hook(d, it=item):
                nonlocal meta_loaded
                if self._cancel_event.is_set() or it["cancel_event"].is_set():
                    raise yt_dlp.utils.DownloadCancelled("사용자 취소")
                self._pause_event.wait()
                it["pause_event"].wait()
                if self._cancel_event.is_set() or it["cancel_event"].is_set():
                    raise yt_dlp.utils.DownloadCancelled("사용자 취소")

                if not meta_loaded:
                    info = d.get("info_dict")
                    if info:
                        meta_loaded = True
                        title = info.get("title") or url
                        thumb_url = info.get("thumbnail") or ""
                        self.root.after(0, lambda it2=it, ti=unicodedata.normalize("NFC", title): it2["title"].config(text=ti))
                        if thumb_url:
                            self._set_item_thumb(it, thumb_url)

                if d["status"] == "downloading":
                    for k in ("tmpfilename", "filename"):
                        tf = d.get(k)
                        if tf:
                            it["temp_files"].add(tf)
                    raw = re.sub(r'\x1b\[[0-9;]*m', '', d.get("_percent_str", "0%").strip())
                    try:
                        pct = float(raw.replace("%", ""))
                    except Exception:
                        pct = 0
                    speed = d.get("_speed_str", "").strip()
                    self.root.after(0, lambda p=pct, r=raw, s=speed: (
                        it["pbar"].config(value=p),
                        it["meta"].config(text=f"{fmt.upper()} · {r} · {s}")
                    ))
                elif d["status"] == "finished":
                    fn = d.get("filename")
                    if fn:
                        downloaded_files.append(fn)
                    self.root.after(0, lambda: (
                        it["pbar"].config(value=98),
                        it["meta"].config(text=f"{fmt.upper()} · {self._tr('meta_converting')}")
                    ))

            def pp_hook(d):
                st = d.get("status")
                if st in ("started", "processing"):
                    pp_name = d.get("postprocessor", "")
                    if "Merger" in pp_name:
                        msg = self._tr("meta_merging")
                    elif "ExtractAudio" in pp_name:
                        msg = self._tr("meta_extracting_audio")
                    elif "Thumbnail" in pp_name:
                        msg = self._tr("meta_embedding_thumb")
                    elif "Subtitle" in pp_name:
                        msg = self._tr("meta_converting_sub")
                    else:
                        msg = self._tr("meta_converting")
                    self.root.after(0, lambda m=msg: it["meta"].config(text=f"{fmt.upper()} · {quality} · {m}"))
                elif st == "finished":
                    fp = d.get("info_dict", {}).get("filepath")
                    if fp:
                        downloaded_files.append(fp)

            outtmpl = os.path.join(save_path, "%(title)s.%(ext)s")
            if fmt == "mp3":
                extra = {"format": "bestaudio[ext=m4a]/bestaudio/best", "outtmpl": outtmpl,
                         "progress_hooks": [hook],
                         "postprocessors": [{"key": "FFmpegExtractAudio",
                                             "preferredcodec": "mp3", "preferredquality": "192"}]}
            elif fmt in ("webm", "mkv"):
                extra = {"format": "bestvideo+bestaudio/best", "outtmpl": outtmpl,
                         "progress_hooks": [hook], "merge_output_format": fmt}
            else:
                extra = {"format": quality_map.get(quality, h264_fmt(None)),
                         "outtmpl": outtmpl, "progress_hooks": [hook],
                         "merge_output_format": "mp4",
                         "postprocessor_args": {"merger": ["-c:v", "copy", "-c:a", "copy"]}}

            opts = _make_opts(extra)
            opts["postprocessor_hooks"] = [pp_hook]
            if self.cfg_subtitles.get():
                opts["writesubtitles"] = True
                opts["writeautomaticsub"] = True
                opts["subtitleslangs"] = ["ko", "en"]
                opts["subtitlesformat"] = "srt"
            if self.cfg_embed_thumb.get() and fmt != "webm":
                opts["writethumbnail"] = True
                pps = list(opts.get("postprocessors") or [])
                pps.append({"key": "EmbedThumbnail"})
                opts["postprocessors"] = pps

            try:
                try:
                    with yt_dlp.YoutubeDL(opts) as ydl:
                        ydl.download([url])
                except Exception as first_ex:
                    if "403" in str(first_ex) or "Forbidden" in str(first_ex):
                        self._log("403 감지: 대체 클라이언트로 재시도 중...", "warn")
                        fallback_opts = dict(opts)
                        fallback_opts["extractor_args"] = {"youtube": {"player_client": ["android_vr", "ios", "web"]}}
                        try:
                            with yt_dlp.YoutubeDL(fallback_opts) as ydl:
                                ydl.download([url])
                        except Exception as second_ex:
                            if "403" in str(second_ex) or "Forbidden" in str(second_ex):
                                last_err = second_ex
                                for browser in ("edge", "chrome"):
                                    try:
                                        self._log(f"403 지속: {browser} 브라우저 쿠키로 재시도 중...", "warn")
                                        cookie_opts = dict(opts)
                                        cookie_opts["cookiesfrombrowser"] = (browser,)
                                        with yt_dlp.YoutubeDL(cookie_opts) as ydl:
                                            ydl.download([url])
                                        last_err = None
                                        break
                                    except Exception as ce:
                                        last_err = ce
                                if last_err is not None:
                                    raise last_err
                            else:
                                raise
                    else:
                        raise

                saved = []
                for final_filename in dict.fromkeys(downloaded_files):
                    normalized_filename = unicodedata.normalize('NFC', final_filename)
                    if final_filename != normalized_filename and os.path.exists(final_filename):
                        try:
                            os.rename(final_filename, normalized_filename)
                            final_filename = normalized_filename
                        except OSError:
                            pass
                    saved.append(final_filename)
                item["files"] = saved
                item["active"] = False

                self.root.after(0, lambda it=item: (
                    it["pbar"].config(value=100),
                    it["meta"].config(text=f"{fmt.upper()} · {self._tr('meta_done')}", fg=GREEN),
                    it["pause_btn"].pack_forget(),
                    it["open_btn"].config(state="normal", fg=GREEN)
                ))
                self._log(f"완료: {url}", "ok")
            except Exception as item_ex:
                item["active"] = False
                err = re.sub(r'\x1b\[[0-9;]*m', '', str(item_ex))
                if "취소" in err or "DownloadCancelled" in err or "cancelled" in err.lower():
                    self.root.after(0, lambda it=item: (
                        it["pause_btn"].pack_forget(),
                        it["meta"].config(text=f"{fmt.upper()} · {self._tr('meta_cancelled')}", fg=AMBER),
                        it["retry_btn"].pack(side="right", padx=(6, 0))
                    ))
                    return
                self._log(f"실패 ({url}): {err}", "err")
                self.root.after(0, lambda it=item, e=err: (
                    it["pause_btn"].pack_forget(),
                    it["pbar"].config(value=0),
                    it["meta"].config(text=f"{self._tr('meta_failed')}: {e[:45]}", fg=RED),
                    it["retry_btn"].pack(side="right", padx=(6, 0))
                ))

        try:
            workers = max(1, min(4, int(self.cfg_max_workers.get())))
            self.root.after(0, lambda t=len(items), w=workers: self._set_status(self._tr("status_downloading_workers").format(n=t, w=w), AMBER))
            with ThreadPoolExecutor(max_workers=workers) as executor:
                futures = [executor.submit(download_one, it) for it in items]
                for fut in as_completed(futures):
                    fut.result()

            self._set_status(self._tr("status_all_done"), GREEN)
            if self.cfg_sound_done.get() and os.name == "nt":
                try:
                    import winsound
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
                except Exception:
                    pass
            if self.cfg_notify_done.get():
                first_file = ""
                for it in items:
                    if it.get("files"):
                        first_file = it["files"][0]
                        break
                self._send_windows_toast(self._tr("toast_done_title"), self._tr("toast_done_msg").format(n=len(items)), first_file)

        except Exception as ex:
            err = re.sub(r'\x1b\[[0-9;]*m', '', str(ex))
            if "취소" in err or "DownloadCancelled" in err or "cancelled" in err.lower():
                self._log("다운로드 취소됨", "err")
                self.root.after(0, lambda: self._set_status(self._tr("status_cancelled"), RED))
            else:
                self._log(f"오류: {err}", "err")
                self.root.after(0, lambda: self._set_status(self._tr("status_error"), RED))
        finally:
            self.is_running = False
            self.is_paused = False
            self._pause_event.set()
            self._set_dl_controls(False)


    def _show_tray_icon(self):
        if self._tray_icon is not None:
            return
        try:
            import pystray
            from PIL import Image
        except Exception:
            self.root.destroy()
            return
        ico_path = resource_path("icon.png")
        try:
            img = Image.open(ico_path)
        except Exception:
            img = Image.new("RGBA", (64, 64), (124, 58, 237, 255))

        def _restore(icon=None, item=None):
            if self._tray_icon:
                try:
                    self._tray_icon.stop()
                except Exception:
                    pass
                self._tray_icon = None
            self.root.after(0, lambda: (self.root.deiconify(), self.root.lift()))

        def _quit(icon=None, item=None):
            if self._tray_icon:
                try:
                    self._tray_icon.stop()
                except Exception:
                    pass
                self._tray_icon = None
            self.root.after(0, lambda: _force_close(self, self.root))

        menu = pystray.Menu(
            pystray.MenuItem(self._tr("tray_open"), _restore, default=True),
            pystray.MenuItem(self._tr("tray_quit"), _quit),
        )
        self._tray_icon = pystray.Icon("ClipDock", img, "ClipDock", menu)
        threading.Thread(target=self._tray_icon.run, daemon=True).start()


def _force_close(app, root):
    app._save_config()
    app._save_history()
    app._cancel_event.set()
    app._pause_event.set()
    root.destroy()


def on_closing(app, root):
    if app.cfg_minimize_to_tray.get():
        try:
            import pystray  # noqa: F401
            app._save_config()
            app._save_history()
            root.withdraw()
            app._show_tray_icon()
            return
        except Exception:
            pass
    _force_close(app, root)


if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloaderApp(root)
    root.protocol("WM_DELETE_WINDOW", lambda: on_closing(app, root))
    root.mainloop()

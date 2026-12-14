import sys, os, multiprocessing, threading, subprocess, re, unicodedata
import urllib.request, json, io
from concurrent.futures import ThreadPoolExecutor, as_completed

CURRENT_VERSION = "v1.6.0"

I18N = {
    "ko": {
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
    },
    "en": {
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
    },
    "ja": {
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
    },
    "zh-CN": {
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
    },
    "zh-TW": {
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
    },
    "es": {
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
    },
    "fr": {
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
    },
    "de": {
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
    },
    "pt": {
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
    },
    "ru": {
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
    },
    "vi": {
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
    },
    "id": {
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

def _base_opts():
    return {"quiet": True, "no_warnings": True, "retries": 10, "fragment_retries": 10,
            "ignoreerrors": False, "ffmpeg_location": FFMPEG_EXE, "cachedir": False}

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
    o.update(extra)
    return o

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


class YouTubeDownloaderApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ClipDock")
        self.root.geometry("1040x640")
        self.root.minsize(860, 560)
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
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
        self._set_status("모듈을 로딩 중입니다...", AMBER)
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
            self.root.after(0, lambda m=err_msg: messagebox.showerror("오류", f"yt-dlp 로딩 실패:\n{m}"))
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
            self.root.after(0, lambda m=err_msg: messagebox.showerror("오류", f"imageio-ffmpeg 로딩 실패:\n{m}"))
            return

        self.root.after(0, self._on_modules_loaded)

    def _on_modules_loaded(self):
        self.paste_btn.config(state="normal")
        self.dl_btn.config(state="normal")
        self._set_status("준비 완료", GREEN)
        self._log("모듈 및 FFmpeg 준비됨", "info")
        self._check_for_updates()

    def _check_for_updates(self, manual: bool = False):
        if not manual and (not is_frozen() or not self.cfg_auto_update.get()):
            return
        if manual:
            self._set_status("새 버전 확인 중...", AMBER)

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
                            self._set_status("최신 버전입니다.", GREEN),
                            messagebox.showinfo("업데이트 확인", f"현재 최신 버전({CURRENT_VERSION})을 사용 중입니다.")
                        ))
            except Exception as ex:
                if manual:
                    self.root.after(0, lambda e=str(ex): (
                        self._set_status("업데이트 확인 실패", RED),
                        messagebox.showerror("업데이트 확인 실패", f"버전 정보를 불러오지 못했습니다:\n{e}")
                    ))
        threading.Thread(target=checker, daemon=True).start()

    def _prompt_update(self, version, zip_url):
        if messagebox.askyesno("업데이트 알림", f"새로운 버전({version})이 있습니다.\n지금 업데이트 하시겠습니까?"):
            threading.Thread(target=self._download_and_apply_update, args=(zip_url,), daemon=True).start()

    def _download_and_apply_update(self, zip_url):
        win = None
        pbar = None
        lbl = None

        def create_popup():
            nonlocal win, pbar, lbl
            win = tk.Toplevel(self.root)
            win.title("ClipDock 업데이트")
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
            tk.Label(win, text="새 버전을 다운로드하고 있습니다...", font=F_BTN, bg=CARD, fg=TEXT).pack(pady=(16, 6))
            pbar = ttk.Progressbar(win, mode="determinate", maximum=100, style="Modern.Horizontal.TProgressbar")
            pbar.pack(fill="x", padx=24, pady=4)
            lbl = tk.Label(win, text="0%", font=F_SMALL, bg=CARD, fg=TEXT2)
            lbl.pack(pady=(2, 10))
            win.update_idletasks()
            rx = self.root.winfo_x() + (self.root.winfo_width() - 360) // 2
            ry = self.root.winfo_y() + (self.root.winfo_height() - 130) // 2
            win.geometry(f"+{rx}+{ry}")

        self.root.after(0, create_popup)
        self.root.after(0, lambda: self._set_status("업데이트 다운로드 중...", AMBER))
        self.root.after(0, lambda: self.paste_btn.config(state="disabled"))

        try:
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
            subprocess.Popen(["cmd", "/c", bat_path], env=clean_env, creationflags=flags)
            os._exit(0)
        except Exception as e:
            err_msg = str(e)
            if win:
                self.root.after(0, win.destroy)
            self.root.after(0, lambda m=err_msg: messagebox.showerror("오류", f"업그레이드 실패: {m}"))
            self.root.after(0, lambda: self._set_status("업데이트 실패", RED))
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
                "minimize_to_tray": self.cfg_minimize_to_tray.get(),
                "lang": self.cfg_lang.get(),
                "yt_cookie_source": self.cfg_yt_cookie_source.get(),
                "yt_cookie_file": self.cfg_yt_cookie_file.get(),
                "yt_auto_sync": self.cfg_yt_auto_sync.get(),
                "yt_sync_target": self.cfg_yt_sync_target.get(),
                "yt_sync_interval": self.cfg_yt_sync_interval.get(),
                "window_geometry": self.root.geometry(),
            }
            with open(self._config_path(), "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _history_path(self):
        base = os.path.dirname(os.path.abspath(sys.executable)) if is_frozen() else os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, "history.json")

    def _load_history(self):
        try:
            p = self._history_path()
            if not os.path.exists(p):
                return
            with open(p, "r", encoding="utf-8") as f:
                rows = json.load(f)
            for row in reversed(rows[:100]):
                it = self._add_download_item(
                    row.get("url", ""), row.get("fmt", "mp4"),
                    row.get("quality", "최고 화질"), row.get("save_path", self.download_path.get())
                )
                it["active"] = False
                it["files"] = row.get("files", [])
                it["title"].config(text=unicodedata.normalize("NFC", row.get("title") or row.get("url", "")))
                it["pbar"].config(value=100)
                it["meta"].config(text=f"{it['fmt'].upper()} · 완료", fg=GREEN)
                it["pause_btn"].pack_forget()
                it["open_btn"].config(state="normal", fg=GREEN)
        except Exception:
            pass

    def _save_history(self):
        try:
            rows = []
            for it in self._items:
                if not it.get("active") and it.get("files"):
                    rows.append({
                        "url": it["url"],
                        "title": it["title"].cget("text"),
                        "fmt": it["fmt"],
                        "quality": it["quality"],
                        "save_path": it["save_path"],
                        "files": it["files"],
                    })
                if len(rows) >= 100:
                    break
            with open(self._history_path(), "w", encoding="utf-8") as f:
                json.dump(rows, f, ensure_ascii=False, indent=2)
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

        # 상단 액센트 바
        tk.Frame(outer, bg=ACCENT, height=3).pack(fill="x")

        # 1. 상단 원라인 툴바
        toolbar = tk.Frame(outer, bg=SURFACE, pady=12, padx=16)
        toolbar.pack(fill="x")

        self.paste_btn = tk.Button(
            toolbar, text=self._tr("paste"), image=self._icons.get("paste"), compound="left",
            font=F_BTN, bg=ACCENT, fg=TEXT, activebackground=ACCENT2, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=16, pady=8, bd=0,
            command=self._paste_and_download)
        self.paste_btn.pack(side="left", padx=(0, 14))
        self._bind_hover(self.paste_btn, ACCENT, ACCENT2)

        # 포맷 선택
        tk.Label(toolbar, text=self._tr("format"), font=F_SMALL, bg=SURFACE, fg=TEXT2).pack(side="left", padx=(4, 6))
        fmt_menu = ttk.Combobox(toolbar, textvariable=self.format_var, values=["mp4", "mp3", "mkv", "webm"],
                                state="readonly", width=6, font=F_SMALL, style="Dark.TCombobox")
        fmt_menu.pack(side="left", padx=(0, 12))
        fmt_menu.bind("<<ComboboxSelected>>", lambda e: self._on_fmt())

        # 화질 선택
        tk.Label(toolbar, text=self._tr("quality"), font=F_SMALL, bg=SURFACE, fg=TEXT2).pack(side="left", padx=(0, 6))
        best_q = self._tr("best_quality")
        if best_q == "best_quality":
            best_q = "Best" if self.cfg_lang.get() == "en" else "최고 화질"
        if self.quality_var.get() in BEST_QUALITY_LABELS:
            self.quality_var.set(best_q)
        self.qual_menu = ttk.Combobox(toolbar, textvariable=self.quality_var,
                                      values=[best_q, "1080p", "720p", "480p", "360p"],
                                      state="readonly", width=9, font=F_SMALL, style="Dark.TCombobox")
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
        tk.Label(hdr, text="YouTube URL (여러 개는 줄바꿈으로 구분)", font=F_TINY, bg=CARD, fg=TEXT2).pack(side="left")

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
            row, text=" 다운로드", image=self._icons.get("download"), compound="left",
            font=F_BTN, bg=ACCENT, fg=TEXT, activebackground=ACCENT2, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=12, bd=0,
            command=self._start_download)
        self.dl_btn.pack(side="left", fill="y", padx=(0, 4))

        tk.Button(row, text="지우기", font=F_SMALL, bg=BORDER, fg=TEXT2,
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
        search_entry = tk.Entry(
            action_bar, textvariable=self.search_var, font=F_SMALL,
            bg=INPUT, fg=TEXT, insertbackground=TEXT, relief="flat",
            highlightbackground=BORDER, highlightthickness=1, width=24)
        search_entry.pack(side="left", padx=(0, 8), ipady=2)
        search_entry.bind("<Escape>", lambda e: self.root.focus_set())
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
        self.path_label = tk.Label(status_bar, text=f"저장: {self.download_path.get()}", font=F_TINY, bg=BG, fg=TEXT2)
        self.path_label.pack(side="right")

        # 오른쪽 로그 카드
        self.log_card = tk.Frame(self.body, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        self.log_card.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        log_inner = tk.Frame(self.log_card, bg=CARD, padx=10, pady=8)
        log_inner.pack(fill="both", expand=True)
        self._ui_log(log_inner)

    def _ui_log(self, f):
        hdr = tk.Frame(f, bg=CARD)
        hdr.pack(fill="x", pady=(0, 6))
        tk.Label(hdr, text="실행 로그", font=F_BTN, bg=CARD, fg=TEXT).pack(side="left")
        tk.Button(hdr, text="지우기", font=F_TINY, bg=CARD2, fg=TEXT2,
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

    def _open_settings(self):
        win = tk.Toplevel(self.root)
        win.title(self._tr("settings_title"))
        win.geometry("680x480")
        win.resizable(False, False)
        win.configure(bg=BG)
        win.transient(self.root)
        win.grab_set()
        try:
            p = get_icon_path("icon.ico")
            if os.path.exists(p):
                win.iconbitmap(p)
        except Exception:
            pass

        body = tk.Frame(win, bg=BG)
        body.pack(fill="both", expand=True)

        sidebar = tk.Frame(body, bg=SURFACE, width=160)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        content = tk.Frame(body, bg=CARD, padx=24, pady=20)
        content.pack(side="left", fill="both", expand=True)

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

        # 화면 테마 선택 (다크 / 화이트 버튼)
        t_row = tk.Frame(p_gen, bg=CARD, pady=8)
        t_row.pack(fill="x")
        tk.Label(t_row, text="화면 테마", font=F_LABEL, bg=CARD, fg=TEXT).pack(side="left")
        t_btns = tk.Frame(t_row, bg=CARD)
        t_btns.pack(side="right")
        is_light = self.cfg_light_mode.get()
        tk.Button(
            t_btns, text="다크", font=F_SMALL,
            bg=CARD2 if is_light else ACCENT, fg=TEXT2 if is_light else "#ffffff",
            relief="flat", cursor="hand2", padx=12, pady=4, bd=0,
            command=lambda: (self.cfg_light_mode.set(False), self._save_config(), self._switch_theme_live(win)) if self.cfg_light_mode.get() else None
        ).pack(side="left", padx=(0, 4))
        tk.Button(
            t_btns, text="화이트", font=F_SMALL,
            bg=ACCENT if is_light else CARD2, fg="#ffffff" if is_light else TEXT2,
            relief="flat", cursor="hand2", padx=12, pady=4, bd=0,
            command=lambda: (self.cfg_light_mode.set(True), self._save_config(), self._switch_theme_live(win)) if not self.cfg_light_mode.get() else None
        ).pack(side="left")

        # 메인 테마 색 변경 & 초기화
        c_row = tk.Frame(p_gen, bg=CARD, pady=8)
        c_row.pack(fill="x")
        tk.Label(c_row, text=self._tr("accent_color"), font=F_LABEL, bg=CARD, fg=TEXT).pack(side="left")
        c_btns = tk.Frame(c_row, bg=CARD)
        c_btns.pack(side="right")
        tk.Button(
            c_btns, text="초기화", font=F_TINY, bg=CARD2, fg=TEXT2,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0,
            command=lambda: (self.cfg_accent.set("#7c3aed"), self._save_config(), self._switch_theme_live(win))
        ).pack(side="right", padx=(6, 0))
        def pick_color():
            col = colorchooser.askcolor(color=self.cfg_accent.get(), title="메인 테마 색상 선택", parent=win)
            if col and col[1]:
                self.cfg_accent.set(col[1])
                self._save_config()
                self._switch_theme_live(win)
        tk.Button(
            c_btns, text="색상 선택", font=F_SMALL, bg=ACCENT, fg="#ffffff",
            relief="flat", cursor="hand2", padx=10, pady=4, bd=0,
            command=pick_color
        ).pack(side="right")

        upd_row = tk.Frame(p_gen, bg=CARD, pady=12)
        upd_row.pack(fill="x")
        tk.Label(upd_row, text=f"현재 버전: {CURRENT_VERSION}", font=F_SMALL, bg=CARD, fg=TEXT2).pack(side="left")
        tk.Button(
            upd_row, text=self._tr("check_update_now"), font=F_SMALL, bg=ACCENT, fg=TEXT,
            activebackground=ACCENT2, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=12, pady=5, bd=0,
            command=lambda: self._check_for_updates(manual=True)
        ).pack(side="right")
        pages["general"] = p_gen

        # 고급 설정 페이지
        p_adv = tk.Frame(content, bg=CARD)
        tk.Label(p_adv, text=self._tr("tab_adv"), font=F_TITLE, bg=CARD, fg=TEXT, anchor="w").pack(fill="x", pady=(0, 14))
        w_row = tk.Frame(p_adv, bg=CARD, pady=8)
        w_row.pack(fill="x")
        tk.Label(w_row, text="동시 다운로드 수 (멀티 스레드)", font=F_LABEL, bg=CARD, fg=TEXT, anchor="w").pack(side="left")
        w_combo = ttk.Combobox(w_row, textvariable=self.cfg_max_workers, values=[1, 2, 3, 4],
                               state="readonly", width=4, font=F_SMALL, style="Dark.TCombobox")
        w_combo.pack(side="right")
        w_combo.bind("<<ComboboxSelected>>", lambda e: self._save_config())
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

        show_page("general")
        win.update_idletasks()
        rx = self.root.winfo_x() + (self.root.winfo_width() - 680) // 2
        ry = self.root.winfo_y() + (self.root.winfo_height() - 400) // 2
        win.geometry(f"+{rx}+{ry}")

    def _switch_theme_live(self, settings_win=None):
        if settings_win and settings_win.winfo_exists():
            settings_win.destroy()
        for w in list(self.root.winfo_children()):
            w.destroy()
        self._items.clear()
        self._apply_palette()
        self._init_icons()
        self._build_ui()
        if not self._log_visible:
            self._log_visible = True
            self._toggle_log_panel()
        self._set_status("테마가 변경되었습니다.", GREEN)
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
        self.clip_banner_lbl.config(text=f"복사된 링크 감지: {preview}")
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

        meta_lbl = tk.Label(info, text=f"{fmt.upper()} · {quality} · 대기 중", font=F_TINY, bg=CARD, fg=TEXT2, anchor="w")
        meta_lbl.pack(fill="x", pady=(2, 4))

        pbar = ttk.Progressbar(info, mode="determinate", maximum=100, style="Modern.Horizontal.TProgressbar")
        pbar.pack(fill="x")

        open_btn = tk.Button(
            card, text=" 폴더", image=self._icons.get("folder"), compound="left",
            font=F_TINY, bg=CARD2, fg=TEXT2, activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0,
            state="disabled", command=lambda p=save_path: self._open_folder(p))
        open_btn.pack(side="right", padx=(6, 0))

        retry_btn = tk.Button(
            card, text="재시도", font=F_TINY, bg=CARD2, fg=AMBER,
            activebackground=BORDER, activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=8, pady=4, bd=0)
        # 실패 시에만 pack

        pause_btn = tk.Button(
            card, text="일시중지", font=F_TINY, bg=CARD2, fg=TEXT2,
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
            label="영상 재생", state="normal" if has_files else "disabled",
            command=lambda: self._play_item(item))
        menu.add_command(
            label="폴더에서 파일 선택", state="normal" if has_files else "disabled",
            command=lambda: self._open_item_location(item))
        menu.add_command(label="URL 복사", command=lambda: self._copy_item_url(item))
        menu.add_separator()
        menu.add_command(
            label="다시 시도", state="normal" if (not is_active and not has_files) else "disabled",
            command=lambda: self._retry_item(item))
        menu.add_command(label="목록에서 제거", command=lambda: self._remove_item_only(item))
        menu.add_command(label="목록 및 파일 삭제", command=lambda: self._remove_item_files(item))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _copy_item_url(self, item):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(item["url"])
            self.status_label.config(text="URL이 클립보드에 복사되었습니다.")
        except Exception:
            pass

    def _retry_all_failed(self):
        failed = [it for it in list(self._items) if not it.get("active", False) and not it.get("files")]
        if not failed:
            self.status_label.config(text="재시도할 실패 항목이 없습니다.")
            return
        for it in failed:
            self._retry_item(it)

    def _clear_done_items(self):
        done_items = [it for it in list(self._items) if not it.get("active", False) and it.get("files")]
        if not done_items:
            self.status_label.config(text="정리할 완료 항목이 없습니다.")
            return
        for it in done_items:
            it["frame"].destroy()
            if it in self._items:
                self._items.remove(it)
        self._refresh_list_visibility()
        self.status_label.config(text=f"완료 항목 {len(done_items)}개를 목록에서 정리했습니다.")

    def _show_clear_all_menu(self):
        if not self._items:
            return
        menu = tk.Menu(self.root, tearoff=0, bg=CARD2, fg=TEXT, activebackground=ACCENT, activeforeground=TEXT)
        menu.add_command(label="목록만 전체 비우기", command=lambda: self._clear_all_items(delete_files=False))
        menu.add_command(label="목록 + 저장된 파일 모두 삭제", command=lambda: self._clear_all_items(delete_files=True))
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
            item["pause_btn"].config(text="일시중지", fg=TEXT2)
            item["meta"].config(text=f"{item['fmt'].upper()} · 재개됨", fg=TEXT2)
        else:
            item["pause_event"].clear()
            item["is_paused"] = True
            item["pause_btn"].config(text="재개", fg=AMBER)
            item["meta"].config(text=f"{item['fmt'].upper()} · 일시 중지됨", fg=AMBER)

    def _on_item_x(self, item, btn):
        if item.get("active"):
            item["cancel_event"].set()
            item["pause_event"].set()
            item["meta"].config(text=f"{item['fmt'].upper()} · 취소 중...", fg=AMBER)
        else:
            self._show_delete_menu(item, btn)

    def _show_delete_menu(self, item, btn):
        menu = tk.Menu(self.root, tearoff=0, bg=CARD2, fg=TEXT, activebackground=ACCENT, activeforeground=TEXT)
        menu.add_command(label="목록에서만 지우기", command=lambda: self._delete_item(item, delete_file=False))
        menu.add_command(label="목록 + 파일도 함께 삭제", command=lambda: self._delete_item(item, delete_file=True))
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
            messagebox.showwarning("작업 중", "현재 다운로드가 진행 중입니다.")
            return
        item["retry_btn"].pack_forget()
        item["pbar"].config(value=0)
        item["meta"].config(text=f"{item['fmt'].upper()} · {item['quality']} · 재시도 중...", fg=TEXT2)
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
            self.path_label.config(text=f"저장: {p}")

    def _on_fmt(self):
        if self.format_var.get() == "mp3":
            self.qual_menu.set("오디오만")
            self.qual_menu.config(state="disabled")
        else:
            if self.qual_menu.get() == "오디오만":
                self.qual_menu.set("최고 화질")
            self.qual_menu.config(state="readonly")

    def _open_folder(self, path=None):
        p = path or self._last_save_path or self.download_path.get()
        if p and os.path.isdir(p):
            os.startfile(p)

    def _on_ctrl_key(self, event=None):
        if event and event.keycode == 86:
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
            messagebox.showinfo("클립보드", "클립보드에 유효한 URL이 없습니다.\nURL을 복사한 뒤 다시 눌러주세요.")
            return
        self._begin_urls(clip)

    def _start_download(self):
        url = self._get_url()
        if not url:
            messagebox.showwarning("URL 필요", "YouTube URL을 먼저 입력해주세요.")
            return
        self._begin_urls(url)

    def _begin_urls(self, raw_text: str):
        save_path = self.download_path.get()
        if not os.path.isdir(save_path):
            messagebox.showerror("경로 오류", "저장 경로가 올바르지 않습니다.")
            return
        urls = [u.strip() for u in re.split(r'[\s,]+', raw_text) if u.strip()]
        if not urls:
            return

        has_collection = any(
            re.search(r'(list=|/playlist|/channel/|/@|/c/|/user/)', u)
            for u in urls
        )
        if has_collection:
            self._set_status("재생목록/채널 목록을 불러오는 중...", AMBER)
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
                        self._set_status("영상을 찾지 못했습니다.", RED)
                        return
                    if len(expanded) > 1:
                        if not messagebox.askyesno("재생목록/채널 감지", f"총 {len(expanded)}개의 영상이 발견되었습니다.\n모두 다운로드할까요?"):
                            self._set_status("취소됨", TEXT2)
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
        self._set_status(f"다운로드 중 (0/{len(urls)})", AMBER)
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
                    self._set_status(f"목록 구성 중 ({end_idx}/{len(urls)})", AMBER)
                    self.root.after(20, lambda: add_batch(end_idx))
                else:
                    threading.Thread(target=self._worker, args=(items, save_path, fmt, quality), daemon=True).start()

            add_batch(0)

    def _set_dl_controls(self, running: bool):
        st_run = "disabled" if running else "normal"
        st_ctl = "normal" if running else "disabled"
        self.root.after(0, lambda: self.paste_btn.config(state=st_run))
        self.root.after(0, lambda: self.dl_btn.config(state=st_run))
        self.root.after(0, lambda: self.pause_btn.config(state=st_ctl, text=" 일시 중지"))
        self.root.after(0, lambda: self.cancel_btn.config(state=st_ctl))

    def _toggle_pause(self):
        if not self.is_running:
            return
        if self.is_paused:
            self._pause_event.set()
            self.is_paused = False
            self.pause_btn.config(text=" 일시 중지")
            self._set_status("다운로드 재개됨", AMBER)
        else:
            self._pause_event.clear()
            self.is_paused = True
            self.pause_btn.config(text=" 재개")
            self._set_status("일시 중지됨", AMBER)

    def _cancel_download(self):
        if not self.is_running:
            return
        self._cancel_event.set()
        self._pause_event.set()
        self._set_status("취소 중...", RED)

    def _start_self_upgrade(self):
        if self.is_running:
            messagebox.showwarning("작업 중", "다운로드 중에는 업그레이드할 수 없습니다.")
            return
        if is_frozen():
            messagebox.showinfo("안내", "EXE 실행 환경에서는 앱 업데이트를 통해 라이브러리가 함께 갱신됩니다.")
            return

        self.upgrade_btn.config(state="disabled")
        self._set_status("라이브러리 업그레이드 중...", AMBER)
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
                msg = f"업그레이드 완료! (yt-dlp {ver_str})" if ver_str else "업그레이드 완료!"
                self._log(msg, "ok")
                self.root.after(0, lambda m=msg: self._set_status(m, GREEN))
                self.root.after(0, lambda m=msg: messagebox.showinfo("완료", m))
            except Exception as e:
                err_msg = str(e)
                self._log(f"라이브러리 업그레이드 실패: {err_msg}", "err")
                self.root.after(0, lambda: self._set_status("업그레이드 실패", RED))
                self.root.after(0, lambda m=err_msg: messagebox.showerror("오류", f"업그레이드 실패:\n{m}"))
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
                toast.add_actions(label="다운로드 항목 재생", launch=file_path)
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
                        it["meta"].config(text=f"{fmt.upper()} · 변환 중...")
                    ))

            def pp_hook(d):
                st = d.get("status")
                if st in ("started", "processing"):
                    pp_name = d.get("postprocessor", "")
                    if "Merger" in pp_name:
                        msg = "병합 중..."
                    elif "ExtractAudio" in pp_name:
                        msg = "오디오 추출 중..."
                    elif "Thumbnail" in pp_name:
                        msg = "썸네일 적용 중..."
                    elif "Subtitle" in pp_name:
                        msg = "자막 변환 중..."
                    else:
                        msg = "변환 중..."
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
                    it["meta"].config(text=f"{fmt.upper()} · 완료", fg=GREEN),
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
                        it["meta"].config(text=f"{fmt.upper()} · 취소됨", fg=AMBER),
                        it["retry_btn"].pack(side="right", padx=(6, 0))
                    ))
                    return
                self._log(f"실패 ({url}): {err}", "err")
                self.root.after(0, lambda it=item, e=err: (
                    it["pause_btn"].pack_forget(),
                    it["pbar"].config(value=0),
                    it["meta"].config(text=f"실패: {e[:45]}", fg=RED),
                    it["retry_btn"].pack(side="right", padx=(6, 0))
                ))

        try:
            workers = max(1, min(4, int(self.cfg_max_workers.get())))
            self.root.after(0, lambda t=len(items), w=workers: self._set_status(f"다운로드 중 ({t}개, 동시 {w}스레드)", AMBER))
            with ThreadPoolExecutor(max_workers=workers) as executor:
                futures = [executor.submit(download_one, it) for it in items]
                for fut in as_completed(futures):
                    fut.result()

            self._set_status("작업 완료", GREEN)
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
                self._send_windows_toast("ClipDock 다운로드 완료", f"총 {len(items)}개 항목의 다운로드가 완료되었습니다.", first_file)

        except Exception as ex:
            err = re.sub(r'\x1b\[[0-9;]*m', '', str(ex))
            if "취소" in err or "DownloadCancelled" in err or "cancelled" in err.lower():
                self._log("다운로드 취소됨", "err")
                self.root.after(0, lambda: self._set_status("취소됨", RED))
            else:
                self._log(f"오류: {err}", "err")
                self.root.after(0, lambda: self._set_status("오류 발생", RED))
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
            pystray.MenuItem("ClipDock 열기", _restore, default=True),
            pystray.MenuItem("종료", _quit),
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

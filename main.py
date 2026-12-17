import multiprocessing
import os
import sys

if __name__ == "__main__":
    multiprocessing.freeze_support()

    if len(sys.argv) > 1 and "clipdock://focus" in sys.argv[1].lower():
        if sys.platform == "win32":
            try:
                import ctypes
                user32 = ctypes.windll.user32
                hwnd = user32.FindWindowW(None, "ClipDock")
                if hwnd:
                    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                    user32.SetForegroundWindow(hwnd)
            except Exception:
                pass
        sys.exit(0)

    root_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(root_dir, "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)

    meipass = getattr(sys, "_MEIPASS", None)
    if meipass and os.path.isdir(meipass):
        os.environ["PATH"] = meipass + os.pathsep + os.environ.get("PATH", "")

    try:
        import truststore
        truststore.inject_into_ssl()
    except Exception:
        pass

    try:
        import certifi
        ca_path = certifi.where()
        if ca_path and os.path.exists(ca_path):
            os.environ["SSL_CERT_FILE"] = ca_path
            os.environ["REQUESTS_CA_BUNDLE"] = ca_path
        else:
            os.environ.pop("SSL_CERT_FILE", None)
            os.environ.pop("REQUESTS_CA_BUNDLE", None)
    except Exception:
        pass

    from clipdock.ui.webview_app import run_webview_app

    run_webview_app()

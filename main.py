import multiprocessing
import os
import sys

if __name__ == "__main__":
    multiprocessing.freeze_support()

    root_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(root_dir, "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)

    from clipdock.ui.webview_app import run_webview_app

    run_webview_app()

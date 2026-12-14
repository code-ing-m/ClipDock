import multiprocessing
import os
import sys

if __name__ == "__main__":
    multiprocessing.freeze_support()

    root_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(root_dir, "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)

    import tkinter as tk
    from clipdock.ui.main_window import YouTubeDownloaderApp, on_closing

    root = tk.Tk()
    app = YouTubeDownloaderApp(root)
    root.protocol("WM_DELETE_WINDOW", lambda: on_closing(app, root))
    root.mainloop()

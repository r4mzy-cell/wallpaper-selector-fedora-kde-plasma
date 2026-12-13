#!/usr/bin/env python3
"""
Wallpaper Strip Selector - Qt WebEngine App
Jalan di Wayland (XWayland) untuk overlay transparent fullscreen
"""

import sys
import os
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QUrl, Qt, QTimer, Slot
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings, QWebEnginePage
from PySide6.QtGui import QKeySequence, QShortcut

PROJECT_DIR = Path(__file__).parent
SERVER_URL = "http://127.0.0.1:8765/index.html"


class WallpaperSelectorPage(QWebEnginePage):
    """Custom page untuk handle console messages"""
    def javaScriptConsoleMessage(self, level, message, line_number, source_id):
        level_names = {0: "INFO", 1: "WARNING", 2: "ERROR"}
        level_name = level_names.get(level, "DEBUG")
        print(f"[JS {level_name}] {source_id}:{line_number} - {message}", flush=True)

    def javaScriptAlert(self, security_origin, msg):
        print(f"[JS ALERT] {msg}", flush=True)
        return True


class WallpaperSelectorWindow(QWebEngineView):
    def __init__(self):
        super().__init__()

        # Window flags: frameless, always on top, fullscreen
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Window
        )

        # Transparent background untuk glassmorphism
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_AlwaysStackOnTop, True)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)
        self.setAutoFillBackground(False)

        # Custom page untuk console logging
        self._page = WallpaperSelectorPage(self)
        self.setPage(self._page)

        # Make WebEngine page background transparent
        self._page.setBackgroundColor(Qt.GlobalColor.transparent)

        # WebEngine settings
        settings = self.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, True)

        # Load the UI
        self.setUrl(QUrl(SERVER_URL))

        # Center on primary screen after load
        self.loadFinished.connect(self._on_load_finished)

        # Shortcut ESC untuk close
        esc_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        esc_shortcut.activated.connect(self.close)

        # Set transparent palette
        palette = self.palette()
        palette.setColor(self.backgroundRole(), Qt.GlobalColor.transparent)
        self.setPalette(palette)

    @Slot(bool)
    def _on_load_finished(self, ok):
        if ok:
            print("[Qt] Page loaded successfully", flush=True)
            QTimer.singleShot(50, self.center_and_focus)
        else:
            print("[Qt] Page load failed", flush=True)

    def center_and_focus(self):
        screen = QApplication.primaryScreen()
        if screen:
            geom = screen.availableGeometry()
            self.move(
                (geom.width() - self.width()) // 2,
                (geom.height() - self.height()) // 2
            )
        self.raise_()
        self.activateWindow()
        self.setFocus(Qt.FocusReason.ActiveWindowFocusReason)
        print("[Qt] Centered and focused", flush=True)

    def closeEvent(self, event):
        print("[Qt] Window closing", flush=True)
        QApplication.quit()
        event.accept()


def main():
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    # Use X11 platform (XWayland on Wayland sessions) for proper window management
    os.environ.setdefault("QT_QPA_PLATFORM", "xcb")

    app = QApplication(sys.argv)
    app.setApplicationName("Wallpaper Strip Selector")
    app.setApplicationDisplayName("Wallpaper Strip Selector")
    app.setQuitOnLastWindowClosed(True)

    window = WallpaperSelectorWindow()
    window.resize(1400, 500)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
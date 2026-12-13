#!/usr/bin/env python3
"""
Wallpaper Strip Selector - Native Qt WebEngine App
Uses X11 backend (via XWayland) for stability while maintaining transparency.
"""

import sys
import os
from pathlib import Path

# Use X11 backend (via XWayland) - much more stable with Intel drivers
os.environ['QT_QPA_PLATFORM'] = 'xcb'
os.environ['QT_AUTO_SCREEN_SCALE_FACTOR'] = '1'
os.environ['QT_ENABLE_HIGHDPI_SCALING'] = '1'

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QUrl, Qt, QTimer, Slot
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings, QWebEnginePage
from PySide6.QtGui import QColor


PROJECT_DIR = Path(__file__).parent
SERVER_URL = "http://127.0.0.1:8765/index.html"


class TransparentWebEnginePage(QWebEnginePage):
    """Custom WebEngine page with transparent background and safe close handling"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.titleChanged.connect(self._on_title_changed)
        self.windowCloseRequested.connect(self._close_host_window)

    @Slot()
    def _close_host_window(self):
        view = self.parent()
        if view is not None:
            view.close()
        QApplication.quit()

    @Slot(str)
    def _on_title_changed(self, title: str):
        if title == "__CLOSE_WINDOW__":
            self._close_host_window()

    def acceptNavigationRequest(self, url, nav_type, is_main_frame):
        # Block custom scheme to prevent error dialog
        if url.scheme() == "wallpaper-selector":
            if url.host() == "close":
                self._close_host_window()
            return False
        return super().acceptNavigationRequest(url, nav_type, is_main_frame)

    def javaScriptConsoleMessage(self, level, message, line_number, source_id):
        level_names = {0: "INFO", 1: "WARNING", 2: "ERROR"}
        level_name = level_names.get(level, "DEBUG")
        print(f"[JS {level_name}] {source_id}:{line_number} - {message}")

    def javaScriptAlert(self, security_origin, msg):
        print(f"[JS ALERT] {msg}")
        return True


class WallpaperSelectorWindow(QWebEngineView):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )

        # Transparent background
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_AlwaysStackOnTop, True)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)
        self.setAutoFillBackground(False)
        self.setStyleSheet("background: transparent; border: none;")

        # Custom page
        self._page = TransparentWebEnginePage(self)
        self.setPage(self._page)
        self.page().setBackgroundColor(QColor(0, 0, 0, 0))

        # Disable context menu
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)

        # WebEngine settings - disable GPU features
        settings = self.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.Accelerated2dCanvasEnabled, False)

        # Load UI
        self.setUrl(QUrl(SERVER_URL))

        QTimer.singleShot(80, self.center_on_screen)
        QTimer.singleShot(150, self.force_focus)

    def center_on_screen(self):
        screen = QApplication.primaryScreen()
        if screen:
            geom = screen.availableGeometry()
            target_w = min(int(geom.width() * 0.96), 1600)
            target_h = 460
            self.resize(target_w, target_h)
            self.move(
                geom.x() + (geom.width() - self.width()) // 2,
                geom.y() + (geom.height() - self.height()) // 2
            )
        self.force_focus()

    def force_focus(self):
        self.raise_()
        self.activateWindow()
        self.setFocus(Qt.FocusReason.ActiveWindowFocusReason)
        if self.focusProxy():
            self.focusProxy().setFocus(Qt.FocusReason.ActiveWindowFocusReason)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            QApplication.quit()
        else:
            super().keyPressEvent(event)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self.force_focus)
        QTimer.singleShot(120, self.force_focus)
        QTimer.singleShot(350, self.force_focus)

    def closeEvent(self, event):
        QApplication.quit()
        event.accept()


def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Wallpaper Strip Selector")
    app.setApplicationDisplayName("Wallpaper Strip Selector")
    app.setDesktopFileName("wallpaper-strip-selector")
    app.setQuitOnLastWindowClosed(True)

    window = WallpaperSelectorWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
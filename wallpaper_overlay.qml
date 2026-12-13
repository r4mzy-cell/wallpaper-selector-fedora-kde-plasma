import QtQuick
import QtQuick.Window
import QtQuick.Controls
import QtWebEngine

Window {
    id: root
    width: 1400
    height: 500
    visible: true
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
    color: "transparent"

    // Center on screen
    x: (Screen.width - width) / 2
    y: (Screen.height - height) / 2

    // Close on Escape
    Keys.onEscapePressed: close()

    WebEngineView {
        id: webView
        anchors.fill: parent
        url: "http://127.0.0.1:8765/index.html"

        // Allow local content to access remote URLs
        settings.localContentCanAccessRemoteUrls: true
        settings.javascriptEnabled: true
    }
}
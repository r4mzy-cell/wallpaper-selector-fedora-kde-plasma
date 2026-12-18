#!/usr/bin/env bash
# launch.sh - Buka Wallpaper Strip Selector (Native Qt preferred, browser fallback)
# Portable: uses relative paths from script location

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="${SCRIPT_DIR}"
SERVER_URL="http://127.0.0.1:8765/index.html"

# Fungsi: cek apakah server sudah jalan
check_server() {
    curl -sf "http://127.0.0.1:8765/health" >/dev/null 2>&1
}

# Fungsi: start server jika belum jalan
start_server() {
    if ! check_server; then
        echo "[INFO] Starting server..."
        cd "$PROJECT_DIR"
        python3 server.py &
        SERVER_PID=$!
        # Tunggu server siap (max 5 detik)
        for i in {1..50}; do
            if check_server; then
                echo "[OK] Server ready (PID: $SERVER_PID)"
                return 0
            fi
            sleep 0.1
        done
        echo "[ERROR] Server failed to start"
        kill $SERVER_PID 2>/dev/null || true
        return 1
    else
        echo "[INFO] Server already running"
    fi
    return 0
}

# Fungsi: buka native Qt app (TRUE transparency on Wayland)
open_qt_native() {
    echo "[INFO] Opening native Qt overlay (true Wayland transparency)..."
    cd "$PROJECT_DIR"

    # Check if PySide6 is available
    if python3 -c "import PySide6.QtWebEngineWidgets" 2>/dev/null; then
        python3 wallpaper_selector_qt_native.py &
        QT_PID=$!
        echo "[OK] Native Qt overlay launched (PID: $QT_PID)"
        return 0
    else
        echo "[WARN] PySide6 not available, falling back to browser"
        return 1
    fi
}

# Fungsi: buka di browser (fallback)
open_ui() {
    echo "[INFO] Opening UI in browser (fallback)..."

    # Prioritas browser: Firefox -> Zen (flatpak) -> Chromium
    if command -v firefox &>/dev/null; then
        echo "[INFO] Opening in Firefox (windowed)..."
        firefox --new-window "$SERVER_URL" &
        return
    fi

    # Fallback: Zen Browser (Flatpak) - disable sandbox
    if flatpak info app.zen_browser.zen &>/dev/null; then
        echo "[INFO] Opening in Zen Browser (flatpak, sandbox disabled)..."
        flatpak run --env=MOZ_DISABLE_CONTENT_SANDBOX=1 app.zen_browser.zen \
            --new-window "$SERVER_URL" &
        return
    fi

    # Fallback: Chromium
    if command -v chromium &>/dev/null; then
        echo "[INFO] Opening in Chromium (windowed)..."
        chromium --new-window "$SERVER_URL" &
        return
    fi

    echo "[ERROR] Tidak ada browser yang didukung (firefox, zen-browser, chromium)"
    return 1
}

# Main
echo "=== Wallpaper Strip Selector ==="
start_server || exit 1

# Try native Qt first (true transparency), fallback to browser
if ! open_qt_native; then
    open_ui
fi

echo "[OK] Wallpaper Strip Selector opened"
echo "Press ESC to close"
echo "Right-click on desktop/panel works (overlay is click-through)"

# Keep script running to keep server alive
wait
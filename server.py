#!/usr/bin/env python3
"""
Server lokal untuk Wallpaper Strip Selector - KDE Plasma
Menerima POST /set-wallpaper dan mengubah wallpaper via qdbus6 ke plasmashell
"""

import json
import subprocess
import sys
from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

PORT = 8765
HOST = "127.0.0.1"

# Helper untuk bangun entry video sesuai schema Smart Video Wallpaper Reborn
def build_video_entry(filename: str) -> dict:
    return {
        "filename": filename,
        "enabled": True,
        "duration": 0,
        "customDuration": 0,
        "playbackRate": 0,
        "alternativePlaybackRate": 0,
        "loop": False,
        "dayNightPhase": 4
    }


def build_plasma_script(selected_video: str, all_videos: list = None) -> str:
    """
    Bangun script Plasma untuk mengganti wallpaper.
    
    - Jika all_videos disediakan: pindahkan selected_video ke posisi pertama,
      pertahankan sisa video sebagai daftar cadangan (untuk mode rotasi).
    - Jika tidak: tulis selected_video sebagai satu-satunya video.
    """
    if all_videos:
        # Pindahkan video yang dipilih ke depan, sisanya belakang
        reordered = [selected_video] + [v for v in all_videos if v != selected_video]
    else:
        reordered = [selected_video]
    
    # Build JSON array for JS - use JSON.stringify in the script (most reliable)
    entries = []
    for v in reordered:
        entries.append(f'{{"filename": "{v}", "enabled": true, "duration": 0, "customDuration": 0, "playbackRate": 0, "alternativePlaybackRate": 0, "loop": false, "dayNightPhase": 4}}')
    entries_js = ",\n        ".join(entries)
    
    selected_video_js = selected_video.replace("\\", "\\\\").replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r')
    
    script = f"""
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {{
    var d = allDesktops[i];
    d.wallpaperPlugin = "luisbocanegra.smart.video.wallpaper.reborn";
    d.currentConfigGroup = Array("Wallpaper", "luisbocanegra.smart.video.wallpaper.reborn", "General");
    d.writeConfig("VideoUrls", JSON.stringify([
        {entries_js}
    ]));
    d.writeConfig("LastVideo", "{selected_video_js}");
    d.writeConfig("LastVideoPosition", "0");
    d.writeConfig("ChangeWallpaperMode", 0);
    d.writeConfig("ResumeLastVideo", false);
    d.writeConfig("RandomMode", false);
    d.writeConfig("DayNightCycleMode", 0);
}}

// Force wallpaper plugin reload
for (var i = 0; i < allDesktops.length; i++) {{
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.wallpaperPlugin = "luisbocanegra.smart.video.wallpaper.reborn";
}}
"""
    return script


class WallpaperHandler(SimpleHTTPRequestHandler):
    """Handler untuk serve file statis + endpoint POST /set-wallpaper"""

    def do_GET(self):
        """Serve file dari direktori yang sama dengan server.py"""
        parsed = urlparse(self.path)
        path = parsed.path

        print(f"[DEBUG] do_GET called: {path}", file=sys.stderr)

        if path == "/health":
            self._send_json(200, {"status": "ok", "service": "wallpaper-selector"})
            return

        if path in ("/", "/index.html"):
            self.path = "/index.html"
        elif path.startswith("/thumbs/"):
            # Serve thumbnail
            pass
        elif path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        # Disable caching for HTML files to prevent browser cache issues
        if path.endswith(".html") or path in ("/", "/index.html"):
            print(f"[DEBUG] Serving HTML with cache control: {path}", file=sys.stderr)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
            self.end_headers()
            with open(self.path[1:], "rb") as f:
                self.wfile.write(f.read())
            return

        return super().do_GET()

    def do_HEAD(self):
        """Handle HEAD requests with cache control"""
        print(f"[DEBUG] do_HEAD called: {self.path}", file=sys.stderr)
        self.do_GET()

    def do_POST(self):
        if self.path == "/set-wallpaper":
            try:
                length = int(self.headers.get("Content-Length", 0))
                data = json.loads(self.rfile.read(length).decode("utf-8"))
                video_path = data.get("video", "")
                all_videos = data.get("allVideos", None)

                if not video_path:
                    self._send_json(400, {"status": "error", "error": "Missing 'video' field"})
                    return

                # Validasi path file ada
                if video_path.startswith("file://"):
                    local_path = video_path[7:]  # remove file://
                else:
                    local_path = video_path

                if not Path(local_path).exists():
                    self._send_json(400, {
                        "status": "error",
                        "error": f"File tidak ditemukan: {local_path}"
                    })
                    return

                # Bangun script Plasma dengan reordering playlist
                js_code = build_plasma_script(video_path, all_videos)
                print(f"[DEBUG] Generated script length: {len(js_code)}", file=sys.stderr)
                print(f"[DEBUG] Script preview: {js_code[:200]}", file=sys.stderr)

                result = subprocess.run(
                    [
                        "qdbus-qt6",
                        "org.kde.plasmashell",
                        "/PlasmaShell",
                        "org.kde.PlasmaShell.evaluateScript",
                        js_code,
                    ],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )

                if result.returncode != 0:
                    err = result.stderr.strip() or result.stdout.strip() or "qdbus-qt6 failed"
                    self._send_json(500, {"status": "error", "error": err})
                    return

                # Verifikasi dengan membaca config
                verify = subprocess.run(
                    [
                        "qdbus-qt6",
                        "org.kde.plasmashell",
                        "/PlasmaShell",
                        "org.kde.PlasmaShell.evaluateScript",
                        "var d = desktops()[0];\n"
                        "d.currentConfigGroup = Array('Wallpaper', 'luisbocanegra.smart.video.wallpaper.reborn', 'General');\n"
                        "print(d.readConfig('LastVideo'));",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )

                self._send_json(200, {
                    "status": "ok",
                    "video": video_path,
                    "qdbus_output": verify.stdout.strip(),
                })

            except subprocess.TimeoutExpired:
                self._send_json(500, {"status": "error", "error": "qdbus-qt6 timeout"})
            except Exception as e:
                self._send_json(500, {"status": "error", "error": str(e)})
            return

        self._send_json(404, {"status": "error", "error": "Not found"})

    def _send_json(self, code, obj):
        """Kirim response JSON"""
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        """Log request ke stdout (untuk systemd journal)"""
        sys.stdout.write(f"[server] {args[0]}\n")
        sys.stdout.flush()


if __name__ == "__main__":
    # Ganti working directory ke lokasi file ini (agar bisa serve thumbs/)
    script_dir = Path(__file__).parent.resolve()
    import os
    os.chdir(script_dir)

    server = HTTPServer((HOST, PORT), WallpaperHandler)
    print(f"[server] Wallpaper Selector Server berjalan di http://{HOST}:{PORT}")
    print(f"[server] Serve directory: {script_dir}")
    print(f"[server] Ctrl+C untuk stop")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[server] Dihentikan")
        server.server_close()
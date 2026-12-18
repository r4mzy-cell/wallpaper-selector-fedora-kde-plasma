# Wallpaper Strip Selector

Interactive skewed collage strip untuk **Smart Video Wallpaper Reborn** di KDE Plasma (Fedora/Wayland).
- **Hover zoom** pada setiap panel
- **Click** untuk ganti wallpaper instan
- **Keyboard navigation** (←/→, Enter, ESC)
- **Glassmorphism UI** transparan, jalan di browser kiosk / native Qt overlay

---

## 📦 Install (Run Once)

```bash
# 1. Clone & copy ke ~/.local/share
git clone https://github.com/r4mzy-cell/wallpaper-selector-fedora-kde-plasma.git
mkdir -p ~/.local/share/wallpaper-selector
cp -r wallpaper-selector-fedora-kde-plasma/* ~/.local/share/wallpaper-selector/
chmod +x ~/.local/share/wallpaper-selector/launch.sh
chmod +x ~/.local/share/wallpaper-selector/generate-thumbs.sh

# 2. Install dependencies (Fedora)
# System packages:
sudo dnf install -y ffmpeg python3 qt6-tools
# Optional browsers (pick one):
#   - Firefox (default, works out of box)
#   - Zen Browser: flatpak install flathub app.zen_browser.zen
#   - Chromium: sudo dnf install chromium
# Python deps (for native Qt overlay):
pip install --user -r ~/.local/share/wallpaper-selector/requirements.txt
#   Atau: pip install --user PySide6>=6.6.0

# 3. Siapkan video wallpaper
#    Letakkan file .mp4 Anda di folder manapun (default: ~/Videos/wallpaper/)
mkdir -p ~/Videos/wallpaper
#    Copy file .mp4 Anda ke sana, lalu edit generate-thumbs.sh jika pakai folder lain:
#    nano ~/.local/share/wallpaper-selector/generate-thumbs.sh
#    # VIDEO_BASE="${VIDEO_BASE:-$HOME/Videos/wallpaper}"  ← sudah default ke ~/Videos/wallpaper

# 4. Generate thumbnails dari video
cd ~/.local/share/wallpaper-selector && ./generate-thumbs.sh

# 5. Edit daftar video di index.html (WAJIB - sesuaikan VIDEO_BASE & nama file)
nano ~/.local/share/wallpaper-selector/index.html
#    Ganti konstanta VIDEO_BASE ke path absolut folder video Anda:
#    const VIDEO_BASE = "file:///home/USERNAME/Videos/wallpaper";

# 6. Install systemd user service (server HTTP + DBus)
mkdir -p ~/.config/systemd/user
cp ~/.local/share/wallpaper-selector/wallpaper-selector.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now wallpaper-selector

# 7. (Optional) Install shortcut daemon untuk global hotkey Meta+Alt+W
cp ~/.local/share/wallpaper-selector/wallpaper-shortcut-daemon.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now wallpaper-shortcut-daemon

# 8. Add desktop entry untuk app menu / KRunner (fix path di .desktop)
mkdir -p ~/.local/share/applications
sed "s|__INSTALL_PREFIX__|$HOME|g" ~/.local/share/wallpaper-selector/wallpaper-selector.desktop > ~/.local/share/applications/wallpaper-selector.desktop
update-desktop-database ~/.local/share/applications/

# 9. Shortcut KDE manual (alternatif jika tidak pakai shortcut daemon):
#    System Settings → Shortcuts → Custom Shortcuts → New → Command/URL
#    Name: Wallpaper Strip Selector
#    Command: ~/.local/share/wallpaper-selector/launch.sh
#    Trigger: Meta+W (atau combo favorit)
```

---

## 🪟 Wayland / KWin Window Rules (Optional)

Untuk frameless, always-on-top, centered overlay:

1. **System Settings → Window Management → Window Rules → New**
2. **Window class / title**: `Wallpaper Strip Selector` (match exact title)
3. **Appearance & Fixes** tab:
   - ☑ **No titlebar and frame** → **Force** → **Yes**
   - ☑ **Keep above other windows** → **Force** → **Yes**
   - ☑ **Center on screen** → **Force** → **Yes**
4. Apply.

---

## 🔧 Customize Video List

Edit `~/.local/share/wallpaper-selector/index.html` → konstanta `VIDEO_BASE` dan array `wallpapers`:

```js
// GANTI INI ke path absolut folder video Anda (wajib prefix file://)
const VIDEO_BASE = "file:///home/user/Videos/wallpaper";

const wallpapers = [
  {
    title: "My Wallpaper",
    thumb: "thumbs/my-thumb.jpg",              // relative ke index.html (di folder thumbs/)
    videoPath: VIDEO_BASE + "/my-video.mp4"    // path ABSOLUT + prefix file://
  },
  // ...
];
```

**Penting:**
- `VIDEO_BASE` **harus** pakai `file://` + **path absolut** ke folder video (tanpa trailing slash)
- `videoPath` otomatis digabung: `VIDEO_BASE + "/nama-file.mp4"`
- `thumb` → path relatif dari `index.html` ke file JPG di folder `thumbs/`
- File video **tidak termasuk di repo** — sediakan sendiri (download/buat sendiri)
- Thumbnail di-generate otomatis oleh `generate-thumbs.sh` dari file video

Lalu re-generate thumbnail (kalau video baru):
```bash
cd ~/.local/share/wallpaper-selector && ./generate-thumbs.sh
```

---

## ⌨️ Keyboard Shortcuts (di overlay)

| Key | Action |
|-----|--------|
| `←` / `→` | Navigasi kiri/kanan |
| `↑` / `↓` | Navigasi kiri/kanan (alternatif) |
| `Enter` / `Space` | Terapkan wallpaper yang difokuskan |
| `ESC` | Tutup overlay |
| `Home` | Ke wallpaper pertama |
| `End` | Ke wallpaper terakhir |

---

## 🐛 Troubleshooting

| Issue | Fix |
|-------|-----|
| `qdbus6: command not found` / `qdbus-qt6: command not found` | `sudo dnf install qt6-tools` |
| `ModuleNotFoundError: PySide6` | `pip install --user PySide6` atau `pip install --user -r requirements.txt` |
| Server won't start (port 8765 busy) | `systemctl --user status wallpaper-selector` |
| Wallpaper tidak berubah | `journalctl --user -u wallpaper-selector -f` |
| Thumbnails tidak muncul | Run `./generate-thumbs.sh` lagi, cek file di `thumbs/` |
| Native Qt overlay tidak buka (fallback ke browser) | Pastikan PySide6 terinstall, cek log `journalctl --user -u wallpaper-selector` |
| Zen kiosk tidak buka | Pakai flatpak: `flatpak run --env=MOZ_DISABLE_CONTENT_SANDBOX=1 app.zen_browser.zen --kiosk ...` |
| Shortcut Meta+Alt+W tidak jalan | Cek `systemctl --user status wallpaper-shortcut-daemon`, pastikan KGlobalAccel jalan |

---

## 📁 File Layout

```
~/.local/share/wallpaper-selector/
├── index.html                      # UI (edit VIDEO_BASE & video list here)
├── server.py                       # Python HTTP + DBus bridge (port 8765)
├── launch.sh                       # Launcher (server + Qt native / browser fallback)
├── generate-thumbs.sh              # Thumbnail extractor (VIDEO_BASE default ~/Videos/wallpaper)
├── requirements.txt                # Python deps (PySide6)
├── thumbs/                         # Auto-generated thumbnails (JPG)
│   ├── 91562-629172467_medium.jpg
│   └── ...
├── wallpaper-selector.service      # Systemd user service (server)
├── wallpaper-shortcut-daemon.service # Systemd user service (global hotkey)
├── wallpaper-selector.desktop      # App menu entry
├── wallpaper_selector_qt.py        # Qt WebEngine app (legacy, X11 backend)
├── wallpaper_selector_qt_native.py # Qt WebEngine app (native, XWayland, recommended)
├── shortcut_daemon.py              # KGlobalAccel daemon (Meta+Alt+W)
├── wallpaper_overlay.qml           # QML alternative UI (experimental)
└── main.js                         # Electron app (alternative, deprecated)

# Video files (.mp4) — TARUH DI LUAR REPO, default:
~/Videos/wallpaper/
├── my-video-1.mp4
├── my-video-2.mp4
└── ...
```

---

## 🔄 Uninstall

```bash
# Stop & disable services
systemctl --user disable --now wallpaper-selector wallpaper-shortcut-daemon 2>/dev/null || true

# Remove systemd units
rm -f ~/.config/systemd/user/wallpaper-selector.service
rm -f ~/.config/systemd/user/wallpaper-shortcut-daemon.service

# Remove desktop entry
rm -f ~/.local/share/applications/wallpaper-selector.desktop

# Remove app data
rm -rf ~/.local/share/wallpaper-selector

# Reload daemon
systemctl --user daemon-reload
update-desktop-database ~/.local/share/applications/ 2>/dev/null || true
```

---

## 📋 Requirements Summary

### System (Fedora/RHEL)
```bash
sudo dnf install -y ffmpeg python3 qt6-tools
# Optional browsers:
# sudo dnf install firefox chromium
# flatpak install flathub app.zen_browser.zen
```

### Python (user install recommended)
```bash
pip install --user -r requirements.txt
# Atau manual:
pip install --user PySide6>=6.6.0
```

### KDE Plasma
- **Smart Video Wallpaper Reborn** plugin (install via KDE Store / `plasma-wallpaper-smart-video-wallpaper-reborn`)
- KWin compositing enabled (default)
- `qdbus-qt6` (from `qt6-tools`) untuk komunikasi DBus ke plasmashell

---

## 🏗️ Architecture

```
┌─────────────────┐     HTTP/JSON      ┌──────────────┐     DBus      ┌─────────────┐
│  Browser/Qt UI  │ ◄─────────────────► │  server.py   │ ────────────► │ plasmashell │
│  (port 8765)    │   POST /set-wallpaper│  (Python)   │  qdbus-qt6    │  (KWin)     │
└─────────────────┘                     └──────────────┘               └─────────────┘
       ▲                                        ▲
       │ launch.sh                              │ systemd --user
       ▼                                        ▼
┌─────────────────┐                     ┌──────────────────┐
│ shortcut_daemon │                     │  wallpaper-      │
│ (Meta+Alt+W)    │                     │  selector.service│
└─────────────────┘                     └──────────────────┘
```

- **server.py**: HTTP server + DBus bridge, menerima POST `/set-wallpaper`, menjalankan script Plasma via `qdbus-qt6`
- **launch.sh**: Smart launcher, cek server → start jika perlu → buka native Qt overlay (PySide6) atau fallback browser
- **wallpaper_selector_qt_native.py**: Native Qt WebEngine overlay (transparan, frameless, always-on-top, XWayland)
- **shortcut_daemon.py**: Register global shortcut `Meta+Alt+W` via KGlobalAccel DBus
- **generate-thumbs.sh**: Ekstrak frame pertama video jadi thumbnail JPG (480px width)
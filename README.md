# Wallpaper Strip Selector

Interactive skewed collage strip untuk **Smart Video Wallpaper Reborn** di KDE Plasma (Fedora/Wayland).
- **Hover zoom** pada setiap panel
- **Click** untuk ganti wallpaper instan
- **Keyboard navigation** (←/→, Enter, ESC)
- **Glassmorphism UI** transparan, jalan di browser kiosk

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
sudo dnf install -y ffmpeg python3 zen-browser qt6-tools

# 3. Siapkan video wallpaper
#    Letakkan file .mp4 Anda di folder manapun (contoh: ~/Videos/wallpaper/)
#    Lalu edit generate-thumbs.sh → ubah VIDEO_BASE ke folder tersebut:
#    nano ~/.local/share/wallpaper-selector/generate-thumbs.sh
#    # Ganti line 8: VIDEO_BASE="$HOME/Videos/wallpaper"

# 4. Generate thumbnails dari video
cd ~/.local/share/wallpaper-selector && ./generate-thumbs.sh

# 5. Install systemd user service
mkdir -p ~/.config/systemd/user
cp wallpaper-selector.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now wallpaper-selector

# 6. Add desktop entry untuk app menu / KRunner
mkdir -p ~/.local/share/applications
cp wallpaper-selector.desktop ~/.local/share/applications/
update-desktop-database ~/.local/share/applications/

# 7. Shortcut KDE: Meta+W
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

Edit `~/.local/share/wallpaper-selector/index.html` → array `wallpapers`:

```js
const wallpapers = [
  {
    title: "My Wallpaper",
    thumb: "thumbs/my-thumb.jpg",              // relative ke index.html (di folder thumbs/)
    videoPath: "file:///home/user/Videos/wallpaper/my-video.mp4"  // path ABSOLUT + prefix file://
  },
  // ...
];
```

**Penting:**
- `videoPath` **harus** pakai `file://` + **path absolut** ke file `.mp4`
- `thumb` → path relatif dari `index.html` ke file JPG di folder `thumbs/`
- File video **tidak termasuk di repo** — sediakan sendiri (download/buat sendiri)

Lalu re-generate thumbnail (kalau video baru):
```bash
cd ~/.local/share/wallpaper-selector && ./generate-thumbs.sh
```

---

## 🐛 Troubleshooting

| Issue | Fix |
|-------|-----|
| `qdbus6: command not found` | `sudo dnf install qt6-tools` |
| Server won't start (port 8765 busy) | `systemctl --user status wallpaper-selector` |
| Wallpaper tidak berubah | `journalctl --user -u wallpaper-selector -f` |
| Thumbnails tidak muncul | Run `./generate-thumbs.sh` lagi, cek file di `thumbs/` |
| Zen kiosk tidak buka | Pakai flatpak: `flatpak run --env=MOZ_DISABLE_CONTENT_SANDBOX=1 app.zen_browser.zen --kiosk ...` |

---

## 📁 File Layout

```
~/.local/share/wallpaper-selector/
├── index.html                 # UI (edit video list here)
├── server.py                  # Python HTTP + DBus bridge
├── launch.sh                  # Launcher (server + browser kiosk)
├── generate-thumbs.sh         # Thumbnail extractor (EDIT VIDEO_BASE di sini)
├── thumbs/                    # Auto-generated thumbnails (JPG)
│   ├── 91562-629172467_medium.jpg
│   └── ...
├── wallpaper-selector.service # Systemd user service
└── wallpaper-selector.desktop # App menu entry

# Video files (.mp4) — TARUH DI LUAR REPO, misal:
~/Videos/wallpaper/
├── my-video-1.mp4
├── my-video-2.mp4
└── ...
```

---

## 🔄 Uninstall

```bash
systemctl --user disable --now wallpaper-selector
rm ~/.config/systemd/user/wallpaper-selector.service
rm ~/.local/share/applications/wallpaper-selector.desktop
rm -rf ~/.local/share/wallpaper-selector
systemctl --user daemon-reload
```
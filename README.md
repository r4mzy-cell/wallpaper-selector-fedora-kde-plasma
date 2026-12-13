# Wallpaper Strip Selector

Interactive skewed collage strip untuk **Smart Video Wallpaper Reborn** di KDE Plasma (Fedora/Wayland).
- **Hover zoom** pada setiap panel
- **Click** untuk ganti wallpaper instan
- **Keyboard navigation** (←/→, Enter, ESC)
- **Glassmorphism UI** transparan, jalan di browser kiosk

---

## 📦 Install (Run Once)

```bash
# 1. Copy project ke ~/.local/share
mkdir -p ~/.local/share/wallpaper-selector
cp -r /home/r4mzy/wallpaper-selector/* ~/.local/share/wallpaper-selector/
chmod +x ~/.local/share/wallpaper-selector/launch.sh
chmod +x ~/.local/share/wallpaper-selector/generate-thumbs.sh

# 2. Install dependencies (Fedora)
sudo dnf install -y ffmpeg python3 zen-browser

# 3. Generate thumbnails dari video
cd ~/.local/share/wallpaper-selector && ./generate-thumbs.sh

# 4. Install systemd user service
mkdir -p ~/.config/systemd/user
cp wallpaper-selector.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now wallpaper-selector

# 4. Add desktop entry untuk app menu / KRunner
mkdir -p ~/.local/share/applications
cp wallpaper-selector.desktop ~/.local/share/applications/
update-desktop-database ~/.local/share/applications/

# 5. Shortcut KDE: Meta+W
#    System Settings → Shortcuts → Custom Shortcuts → New → Command/URL
#    Name: Wallpaper Strip Selector
#    Command: /home/r4mzy/wallpaper-selector/launch.sh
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
    thumb: "thumbs/my-thumb.jpg",           // relative ke index.html
    videoPath: "file:///path/to/video.mp4"  // harus cocok format plugin
  },
  // ...
];
```

Lalu re-generate thumbnail:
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
├── generate-thumbs.sh         # Thumbnail extractor
├── thumbs/                    # Auto-generated thumbnails
│   ├── 91562-629172467_medium.jpg
│   └── ...
├── wallpaper-selector.service # Systemd user service
└── wallpaper-selector.desktop # App menu entry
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
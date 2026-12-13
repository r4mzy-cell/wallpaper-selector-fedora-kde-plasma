const { app, BrowserWindow, screen } = require('electron');
const path = require('path');

// Disable GPU acceleration for Wayland - MUST BE BEFORE app.ready()
app.commandLine.appendSwitch('disable-gpu');
app.commandLine.appendSwitch('disable-gpu-compositing');
app.commandLine.appendSwitch('disable-software-rasterizer');
app.commandLine.appendSwitch('disable-gpu-rasterization');
app.commandLine.appendSwitch('disable-3d-apis');
app.commandLine.appendSwitch('disable-accelerated-2d-canvas');
app.commandLine.appendSwitch('disable-accelerated-jpeg-decoding');
app.commandLine.appendSwitch('disable-accelerated-mjpeg-decode');
app.commandLine.appendSwitch('disable-accelerated-video-decode');
app.commandLine.appendSwitch('disable-accelerated-video-encode');
app.commandLine.appendSwitch('disable-accelerated-vpx-decode');
app.commandLine.appendSwitch('disable-webgl');
app.commandLine.appendSwitch('disable-webgl2');
app.commandLine.appendSwitch('disable-3d-apis');
app.commandLine.appendSwitch('disable-accelerated-2d-canvas');
app.commandLine.appendSwitch('disable-accelerated-jpeg-decoding');
app.commandLine.appendSwitch('disable-accelerated-mjpeg-decode');
app.commandLine.appendSwitch('disable-accelerated-video-decode');
app.commandLine.appendSwitch('disable-accelerated-video-encode');
app.commandLine.appendSwitch('disable-accelerated-vpx-decode');
app.commandLine.appendSwitch('disable-webgl');
app.commandLine.appendSwitch('disable-webgl2');
app.commandLine.appendSwitch('use-gl', 'swiftshader');
app.commandLine.appendSwitch('enable-features', 'UseOzonePlatform');
app.commandLine.appendSwitch('ozone-platform', 'wayland');
app.commandLine.appendSwitch('enable-wayland-ime');
app.commandLine.appendSwitch('in-process-gpu');

function createWindow() {
  const primaryDisplay = screen.getPrimaryDisplay();
  const { width: screenWidth, height: screenHeight } = primaryDisplay.workAreaSize;

  const win = new BrowserWindow({
    width: 1200,
    height: 400,
    x: Math.round((screen.width - 1200) / 2),
    y: Math.round((screenHeight - 400) / 2),
    frame: false,
    transparent: true,           // KUNCI: background transparan
    alwaysOnTop: true,           // Selalu di atas
    skipTaskbar: true,           // Tidak muncul di taskbar
    resizable: false,
    movable: false,
    minimizable: false,
    maximizable: false,
    fullscreenable: false,
    hasShadow: false,
    backgroundColor: '#00000000', // Transparan
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: false,        // Diperlukan untuk load file:// URLs
      allowRunningInsecureContent: true,
      webSecurity: false,
      experimentalFeatures: true
    }
  });

  // Load index.html
  win.loadFile('index.html');

  // Prevent context menu
  win.webContents.on('context-menu', (e) => e.preventDefault());

  // Disable zoom
  win.webContents.setZoomFactor(1);
  win.webContents.setVisualZoomLevelLimits(1, 1);

  // Disable window controls
  win.setMenuBarVisibility(false);

  // Keep window on all workspaces
  win.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });

  // Prevent window from being focused away
  win.on('blur', () => {
    win.focus();
  });
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

// Security: prevent navigation to external URLs
app.on('web-contents-created', (event, contents) => {
  contents.on('will-navigate', (e, url) => {
    if (!url.startsWith('file://') && !url.startsWith('http://127.0.0.1:8765')) {
      e.preventDefault();
    }
  });
});
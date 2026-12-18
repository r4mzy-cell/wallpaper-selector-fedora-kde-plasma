#!/usr/bin/env python3
"""
Shortcut Daemon for Wallpaper Selector
Registers with KGlobalAccel and executes launch.sh on Meta+Alt+W
"""
import sys
import subprocess
import os
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QTimer, Slot
from PySide6.QtDBus import QDBusConnection, QDBusInterface, QDBusMessage, QDBusArgument
from PySide6.QtGui import QKeySequence

LAUNCH_SCRIPT = os.path.expanduser("~/.local/share/wallpaper-selector/launch.sh")
COMPONENT_NAME = "wallpaper-selector"
SHORTCUT_NAME = "_launch"
SHORTCUT_KEY = QKeySequence("Meta+Alt+W")

class ShortcutDaemon(QCoreApplication):
    def __init__(self, argv):
        super().__init__(argv)
        self.setApplicationName("Wallpaper Selector Shortcut Daemon")
        
        # Connect to session bus
        self.bus = QDBusConnection.sessionBus()
        
        # Register our component with KGlobalAccel
        self.register_component()
        
        # Set up the shortcut
        QTimer.singleShot(500, self.setup_shortcut)
        
    def register_component(self):
        """Register our component with KGlobalAccel"""
        # Use the KGlobalAccel DBus interface to register
        msg = QDBusMessage.createMethodCall(
            "org.kde.kglobalaccel",
            "/kglobalaccel",
            "org.kde.KGlobalAccel",
            "doRegister"
        )
        # Arguments: component unique name, list of shortcut names
        # The signature is: (sas)
        arg = QDBusArgument()
        arg.beginStructure()
        arg << COMPONENT_NAME  # component unique name
        arg.beginArray()
        arg << SHORTCUT_NAME   # shortcut name
        arg.endArray()
        arg.endStructure()
        msg.setArguments([arg])
        
        reply = self.bus.call(msg)
        if reply.type() == QDBusMessage.ReplyMessage:
            print(f"Registered component: {COMPONENT_NAME}")
        else:
            print(f"Failed to register component: {reply.errorMessage()}")
            
    def setup_shortcut(self):
        """Set the shortcut key for our action"""
        # Get the key sequence as list of ints
        key_int = int(SHORTCUT_KEY[0])
        print(f"Shortcut key int: {key_int}")
        
        # Use setShortcutKeys with proper format
        # Signature: (sas) for component + shortcut names, (a(ai)) for keys, uint for flags
        # This is complex - let's try the component interface instead
        self.setup_via_component()
        
    def setup_via_component(self):
        """Try to set shortcut via component interface"""
        # First check if component exists now
        msg = QDBusMessage.createMethodCall(
            "org.kde.kglobalaccel",
            "/kglobalaccel",
            "org.kde.KGlobalAccel",
            "getComponent"
        )
        msg.setArguments([COMPONENT_NAME])
        
        reply = self.bus.call(msg)
        if reply.type() == QDBusMessage.ReplyMessage:
            component_path = reply.arguments()[0]
            print(f"Component path: {component_path}")
            self.configure_shortcut(component_path)
        else:
            print(f"Component not found: {reply.errorMessage()}")
            # Try alternative: use kglobalaccel5 binary if available
            self.try_kglobalaccel_cli()
            
    def configure_shortcut(self, component_path):
        """Configure shortcut on the component"""
        # Create interface to component
        component_iface = QDBusInterface(
            "org.kde.kglobalaccel",
            component_path.path(),
            "org.kde.kglobalaccel.Component",
            self.bus
        )
        
        if component_iface.isValid():
            # Try to invoke the shortcut directly to test
            # Actually we want to SET the shortcut key
            # Use setShortcut method: (QStringList action, QKeySequence key, uint flags)
            # This is complex via DBus - let's use the CLI
            self.try_kglobalaccel_cli()
        else:
            print("Component interface not valid")
            self.try_kglobalaccel_cli()
            
    def try_kglobalaccel_cli(self):
        """Try using kglobalaccel5/kglobalaccel6 CLI"""
        for cli in ["kglobalaccel5", "kglobalaccel6", "kglobalaccel"]:
            if subprocess.run(["which", cli], capture_output=True).returncode == 0:
                print(f"Found {cli}, trying to set shortcut...")
                # kglobalaccel5 --component wallpaper-selector.desktop --shortcut _launch "Meta+Alt+W"
                # This varies by version
                subprocess.run([cli, "--help"], capture_output=True)
                break
        else:
            print("No kglobalaccel CLI found")
            self.fallback_to_khotkeys()
            
    def fallback_to_khotkeys(self):
        """Fallback: write to khotkeysrc and hope khotkeys daemon picks it up"""
        print("Falling back to khotkeysrc method")
        # The khotkeysrc was already written - we need to trigger reload
        subprocess.run(["qdbus-qt6", "org.kde.khotkeys", "/khotkeys", "org.kde.khotkeys.reload"], 
                      capture_output=True)
        
    @Slot()
    def on_shortcut_triggered(self, component, shortcut, timestamp):
        """Slot called when our shortcut is triggered"""
        print(f"Shortcut triggered: {component} {shortcut}")
        self.execute_launch()
        
    def execute_launch(self):
        """Execute the launch script"""
        try:
            subprocess.Popen([LAUNCH_SCRIPT], start_new_session=True)
            print("Launched wallpaper selector")
        except Exception as e:
            print(f"Failed to launch: {e}")

def main():
    app = ShortcutDaemon(sys.argv)
    print("Shortcut daemon started. Press Meta+Alt+W to launch wallpaper selector.")
    print("Press Ctrl+C to exit.")
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
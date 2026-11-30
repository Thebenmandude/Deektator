"""A Windows notification-area icon for the desktop app."""

from PIL import Image
from pystray import Icon, Menu, MenuItem


class TrayIcon:
    def __init__(self, icon_path, events):
        with Image.open(icon_path) as icon:
            image = icon.copy()
        self.icon = Icon(
            "Deektator", image, "Deektator",
            menu=Menu(
                MenuItem("Open Deektator", lambda _icon, _item: events.put(("tray", "show")), default=True),
                MenuItem("Quit Deektator", lambda _icon, _item: events.put(("tray", "quit"))),
            ),
        )

    def start(self):
        self.icon.run_detached()

    def stop(self):
        self.icon.stop()

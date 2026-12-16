"""AvatarPicker: clickable avatar pictures with a preview of the chosen one."""
from PyQt5.QtGui import QPixmap

from app.paths import avatar_path

SELECTED_STYLE = "border: 4px solid rgb(122, 12, 12); border-radius: 6px;"


class AvatarPicker:
    def __init__(self, options, preview, selected_style=SELECTED_STYLE):
        """options: {avatar file name: QLabel showing it}."""
        self.options = options
        self.preview = preview
        self.selected_style = selected_style
        self.selected = None
        for name, label in options.items():
            label.mousePressEvent = lambda _event, name=name: self.select(name)

    def select(self, avatar):
        self.selected = avatar
        self.preview.setPixmap(QPixmap(avatar_path(avatar)))
        for name, label in self.options.items():
            label.setStyleSheet(self.selected_style if name == avatar else "")

"""HighlightLabel: a label that can be marked (yellow) and put back to its design look."""
from PyQt5.QtCore import QRect

HIGHLIGHT_STYLE = "background-color: yellow; border: 2px solid rgb(122, 12, 12); color: rgb(122, 12, 12);"


class HighlightLabel:
    def __init__(self, label, style=HIGHLIGHT_STYLE):
        self.label = label
        self.style = style
        self.normal_style = label.styleSheet()
        self.normal_geometry = label.geometry()

    def text(self):
        return self.label.text()

    def set_text(self, text):
        self.label.setText(text)

    def set_highlighted(self, on):
        if on:
            normal = self.normal_geometry
            self.label.setStyleSheet(self.style)
            # A slimmer box so the colour sits behind the text only.
            self.label.setGeometry(QRect(normal.x(), normal.y() + 20, normal.width() - 10, 30))
        else:
            self.label.setStyleSheet(self.normal_style)
            self.label.setGeometry(self.normal_geometry)

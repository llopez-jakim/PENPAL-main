"""ToggleGroup: checkable buttons where the selection is the checked buttons' text."""

CHECKED_STYLE = "QPushButton:checked { background-color: #FFD27F; border-radius: 8px; }"


class ToggleGroup:
    def __init__(self, buttons, on_change=None, checked_style=CHECKED_STYLE):
        self.buttons = buttons
        self.on_change = on_change
        for button in buttons:
            button.setCheckable(True)
            # Keep the design's look and add a visible "picked" state.
            button.setStyleSheet(f"QPushButton {{ {button.styleSheet()} }} {checked_style}")
            button.toggled.connect(self._changed)

    def selected(self):
        return [button.text() for button in self.buttons if button.isChecked()]

    def set_selected(self, values):
        for button in self.buttons:
            button.blockSignals(True)
            button.setChecked(button.text() in values)
            button.blockSignals(False)
        self._changed()

    def _changed(self, *_):
        if self.on_change:
            self.on_change(self.selected())

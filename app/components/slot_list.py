"""SlotList: a fixed number of rows from the design, each a label plus optional buttons.

    requests = SlotList(labels, accept=accept_buttons, decline=decline_buttons)
    requests.on("accept", lambda item: ...)
    requests.set_items(items, text=lambda item: item["from_user"])
"""


class SlotList:
    def __init__(self, labels, **button_columns):
        self.labels = labels
        self.buttons = button_columns       # action name -> list of buttons, one per row
        self.handlers = {}
        self.items = []
        for action, buttons in button_columns.items():
            for row, button in enumerate(buttons):
                button.clicked.connect(lambda _=False, action=action, row=row: self._clicked(action, row))
        self.set_items([])

    @property
    def capacity(self):
        return len(self.labels)

    def on(self, action, handler):
        """Call handler(item) when that action's button is clicked on a row."""
        self.handlers[action] = handler

    def set_items(self, items, text=str):
        self.items = list(items)[:self.capacity]
        for row, label in enumerate(self.labels):
            filled = row < len(self.items)
            label.setText(text(self.items[row]) if filled else "")
            for buttons in self.buttons.values():
                buttons[row].setVisible(filled)

    def _clicked(self, action, row):
        if row < len(self.items) and action in self.handlers:
            self.handlers[action](self.items[row])

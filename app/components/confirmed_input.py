"""ConfirmedInput: a "new value" field plus a "confirm" field, e.g. new password."""
from PyQt5.QtWidgets import QLineEdit


class ConfirmedInput:
    def __init__(self, name, new_field, confirm_field, validate=None, secret=False):
        """validate(value) returns an error message or None."""
        self.name = name
        self.new_field = new_field
        self.confirm_field = confirm_field
        self.validate = validate
        if secret:
            new_field.setEchoMode(QLineEdit.Password)
            confirm_field.setEchoMode(QLineEdit.Password)

    def read(self):
        """Return the new value, or None if both fields are blank.

        Raises ValueError with a message the user can read.
        """
        new = self.new_field.text().strip()
        confirm = self.confirm_field.text().strip()
        if not new and not confirm:
            return None
        if new != confirm:
            raise ValueError(f"The new {self.name} and its confirmation don't match.")
        problem = self.validate(new) if self.validate else None
        if problem:
            raise ValueError(problem)
        return new

    def clear(self):
        self.new_field.clear()
        self.confirm_field.clear()

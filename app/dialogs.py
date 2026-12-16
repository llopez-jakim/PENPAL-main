"""Message boxes used across pages."""
from PyQt5.QtWidgets import QMessageBox


def info(parent, message, title="PenPal"):
    QMessageBox.information(parent, title, message)


def error(parent, message, title="Error"):
    QMessageBox.critical(parent, title, message)


def confirm(parent, message, title="PenPal"):
    """Ask a yes/no question; return True for Yes."""
    answer = QMessageBox.question(parent, title, message, QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
    return answer == QMessageBox.Yes

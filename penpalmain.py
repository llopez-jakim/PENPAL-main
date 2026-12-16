"""Start PenPal: launch the API server, show the splash screen, open the main window."""
import atexit
import subprocess
import sys
import time

from PyQt5.QtWidgets import QApplication, QMessageBox

from app.api import PenPalApi
from app.main_window import MainWindow
from app.paths import ROOT_DIR
from app.splash import SplashScreen


def start_server():
    """Start the REST API (python -m BACKEND.server) with the same Python (venv) as this app."""
    # In the PyInstaller .exe, sys.executable is the .exe itself, so fall back
    # to the system Python (it needs the packages from requirements.txt).
    python = 'python' if getattr(sys, 'frozen', False) else sys.executable
    return subprocess.Popen([python, '-m', 'BACKEND.server'], cwd=ROOT_DIR)


def wait_for_server(process, api, timeout=15):
    """Return True once the server answers, False if it stopped or timed out."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if process.poll() is not None:  # server exited, usually a MySQL error
            return False
        if api.is_up():
            return True
        time.sleep(0.5)
    return False


def main():
    server = start_server()
    atexit.register(server.terminate)

    app = QApplication(sys.argv)
    api = PenPalApi()
    if not wait_for_server(server, api):
        QMessageBox.critical(
            None,
            "PenPal - server not running",
            "The backend server could not start.\n\n"
            "Check that MySQL is running (XAMPP > MySQL > Start) and that the "
            "'penpaldbaccount' database is imported.\n"
            "See the terminal for the exact error, and README.md > Troubleshooting.",
        )
        return 1

    SplashScreen().exec_()
    window = MainWindow(api)
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())

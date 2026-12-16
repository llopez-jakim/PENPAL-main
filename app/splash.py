"""Splash screen shown while the app starts."""
import os

from PyQt5.QtCore import Qt, QPropertyAnimation, QTimer
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtWidgets import QDialog, QGraphicsOpacityEffect, QLabel, QSizePolicy, QSpacerItem, QVBoxLayout

from app.paths import IMAGES_DIR


class SplashScreen(QDialog):
    def __init__(self, duration_ms=1000):
        super().__init__()
        self.setFixedSize(1000, 850)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        layout = QVBoxLayout(self)
        layout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        logo = QLabel(self)
        logo_path = os.path.join(IMAGES_DIR, 'Icon.png')
        if os.path.exists(logo_path):
            logo.setPixmap(QPixmap(logo_path).scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        layout.addWidget(logo, alignment=Qt.AlignCenter)

        title = QLabel("Penpal:\nA Social Media\n Friend Recommendation System", self)
        font = QFont()
        font.setPointSize(30)
        title.setFont(font)
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: white;")
        layout.addWidget(title)
        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Fade the title in.
        opacity = QGraphicsOpacityEffect()
        title.setGraphicsEffect(opacity)
        self.fade_in = QPropertyAnimation(opacity, b"opacity")
        self.fade_in.setDuration(500)
        self.fade_in.setStartValue(0)
        self.fade_in.setEndValue(1)
        self.fade_in.start()

        QTimer.singleShot(duration_ms, self.accept)

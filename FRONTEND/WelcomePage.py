from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QDialog, QApplication, QSizePolicy, QGraphicsOpacityEffect, QSpacerItem, QSizePolicy
from PyQt5.QtGui import QPixmap, QFont, QCursor
from PyQt5.QtCore import Qt, QRect, QPropertyAnimation, QTimer
import os
import sys


class Ui_WelcomePage(object):
    def setupUi(self, WelcomePage):
        # Set the fixed size of the main window
        WelcomePage.setFixedSize(1440, 850)
        WelcomePage.setObjectName("WelcomePage")

        # Create a widget to hold the content
        content_widget = QWidget(WelcomePage)
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)

        # Create a label to hold the background image
        self.background_label = QLabel(content_widget)
        self.background_label.setFixedSize(1700, 900)

        # Set the background image
        current_directory = os.path.dirname(os.path.abspath(__file__))
        background_image_path = os.path.join(current_directory, '..', 'resources', 'images', 'POPUP.png')
        if os.path.exists(background_image_path):
            self.background_label.setPixmap(QPixmap(background_image_path).scaled(1450, 900))
        else:
            print(f"Background image not found: {background_image_path}")

        # Add the background label to the content layout
        content_layout.addWidget(self.background_label)

        # Add the background label to the content layout
        content_layout.addWidget(self.background_label)

      
        # Create the Press To Continue button
        self.press_to_continue = QPushButton("PRESS TO CONTINUE", content_widget)
        self.press_to_continue.setGeometry(QRect(613, 613, 290, 100))
        font = QFont()
        font.setPointSize(50)
        self.press_to_continue.setFont(font)
        self.press_to_continue.setCursor(QCursor(Qt.PointingHandCursor))
        self.press_to_continue.setStyleSheet("""
            QPushButton {
                font:28px;
                color: #9E2932;
                border: 3px solid #9E2932; 
                background: transparent;
                border-radius: 15px;
            }
            QPushButton:hover {
                background-color: #9E2932;
                color: #FFFFFF;
            }
        """)
        self.press_to_continue.setObjectName("PressToContinue")

        # Set the layout of the main window
        main_layout = QVBoxLayout(WelcomePage)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(content_widget)
        WelcomePage.setLayout(main_layout)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    WelcomePage = QWidget()
    ui = Ui_WelcomePage()
    ui.setupUi(WelcomePage)
    WelcomePage.show()
    sys.exit(app.exec_())

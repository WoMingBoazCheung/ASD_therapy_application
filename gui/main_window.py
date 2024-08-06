"""
The class for the main dashboard of the application.
As of right now, this is the window that displays upon starting the app.
"""

from PyQt6.QtWidgets import QMainWindow, QPushButton, QDialog
from PyQt6.QtCore import QSize


class MainWindow(QMainWindow):

    def __init__(self):
        # Note that we must call the superclass's constructor first.
        super().__init__()

        self.setWindowTitle("ASD Therapy Assistant")
        self.setFixedSize(QSize(800, 600))  # QSize(width, height)

        button = QPushButton("Press Me")
        # button.setCheckable(True)  # this sets the button to togglable
        button.clicked.connect(self.button_clicked)  # callback function

        self.setCentralWidget(button)

    def button_clicked(self, s):
        print("Button is clicked!", s)

        dialog = QDialog(self)
        dialog.setWindowTitle("Test Dialog Window")
        dialog.setFixedSize(QSize(300, 150))
        dialog.exec()

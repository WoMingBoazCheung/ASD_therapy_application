"""
File containing the class for the main dashboard of the application.
As of right now, this is the window that displays upon starting the app.
"""

from PyQt6.QtWidgets import QMainWindow, QHBoxLayout, QWidget
from PyQt6.QtCore import QSize
from PyQt6.QtGui import QFont

from gui.sidebar import Sidebar
from gui.overview import Overview

FONT_SIZE_MULTIPLIER = 1.25  # for defining custom font size for the app


class MainWindow(QMainWindow):
    """Main window / dashboard of the app."""

    def __init__(self, app_version: str):
        # Note that we must call the superclass's constructor first.
        super().__init__()

        # Setting up the window:
        self.setWindowTitle(f"ASD Therapy Assistant - v{app_version}")
        self.setMinimumSize(QSize(900, 600))  # QSize(width, height)

        # Setting up the font for the entire application:
        self.app_font = QFont()  # starting with default system font
        self.app_font.setPointSize(
            int(FONT_SIZE_MULTIPLIER * self.app_font.pointSize())
        )
        self.setFont(self.app_font)

        # Setting up UI: Note that sub-widgets must be wrapped in a parent
        # widget; they should be arranged in a layout, then put in the parent.
        main_widget = QWidget(self)

        self.overview = Overview(parent=main_widget)
        self.sidebar = Sidebar(
            select_patient_callback=self.overview.change_displayed_patient,
            parent=main_widget,
        )
        self.overview.inject_sidebar_update_callback(
            self.sidebar.refresh_patient_list_completely  # callback injection
        )

        main_layout = QHBoxLayout()
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.overview)

        main_widget.setLayout(main_layout)

        self.setCentralWidget(main_widget)

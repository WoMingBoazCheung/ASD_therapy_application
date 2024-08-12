"""
File containing the class for the main dashboard of the application.
As of right now, this is the window that displays upon starting the app.
"""

import shelve
from PyQt6.QtWidgets import QMainWindow, QHBoxLayout, QWidget
from PyQt6.QtCore import QSize

from gui.sidebar import Sidebar
from gui.overview import Overview


class MainWindow(QMainWindow):

    def __init__(self, app_version: str):
        # Note that we must call the superclass's constructor first.
        super().__init__()

        # Setting up the window:
        self.setWindowTitle(f"ASD Therapy Assistant - v{app_version}")
        self.setMinimumSize(QSize(900, 600))  # QSize(width, height)

        # Initializing data:
        with shelve.open('database') as db:
            # db['patients'] should contain the list of Patient objects
            if 'patients' not in db:  # file not exist or opened first time
                db['patients'] = []

            patients = db['patients']

        # Setting up UI: Note that sub-widgets must be wrapped in a parent
        # widget; they should be arranged in a layout, then put in the parent.
        main_widget = QWidget(self)

        self.overview = Overview(parent=main_widget)
        self.sidebar = Sidebar(
            patients=patients, parent=main_widget,
            new_patient_callback=self.overview.change_displayed_widget
        )

        main_layout = QHBoxLayout()
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.overview)

        main_widget.setLayout(main_layout)

        self.setCentralWidget(main_widget)

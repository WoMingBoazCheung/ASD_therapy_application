"""
The class for the main dashboard of the application.
As of right now, this is the window that displays upon starting the app.
"""

from PyQt6.QtWidgets import QMainWindow, QHBoxLayout, QWidget
from PyQt6.QtCore import QSize

from .patient_list import PatientList
from .patient_overview import PatientOverview


class MainWindow(QMainWindow):

    def __init__(self):
        # Note that we must call the superclass's constructor first.
        super().__init__()

        self.setWindowTitle("ASD Therapy Assistant")
        self.setMinimumSize(QSize(900, 600))  # QSize(width, height)

        main_widget = QWidget(self)

        main_layout = QHBoxLayout()
        main_layout.addWidget(
            PatientList(parent=main_widget)
        )
        main_layout.addWidget(
            PatientOverview(parent=main_widget)
        )

        main_widget.setLayout(main_layout)

        self.setCentralWidget(main_widget)

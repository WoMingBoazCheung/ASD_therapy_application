"""
File containing the class for the overview of a patient, if one is selected
from the patient list.
Displays placeholder message if no patient is selected.
"""

from PyQt6.QtWidgets import QGroupBox, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt


class PatientOverview(QGroupBox):

    def __init__(self, parent):
        super().__init__("Patient Overview", parent=parent)

        # (Initially no patient is selected.)
        layout = QVBoxLayout()
        layout.addWidget(
            QLabel('Select a patient to begin.'),
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        self.setLayout(layout)

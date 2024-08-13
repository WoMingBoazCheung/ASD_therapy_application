"""
File containing the class for the overview of a patient, if one is selected
from the patient list.
Displays placeholder message if no patient is selected.
"""

from PyQt6.QtWidgets import (
    QWidget, QGroupBox, QVBoxLayout, QLabel, QStackedLayout,
    # QGridLayout
)
from PyQt6.QtCore import Qt

from model.patient import Patient

from PyQt6.QtGui import QPalette, QColor


class NoPatientLabel(QWidget):
    """Label in the middle when no patient is selected initially."""

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        layout.addWidget(
            QLabel('Select a patient to begin.'),
            alignment=Qt.AlignmentFlag.AlignCenter
        )
        self.setLayout(layout)


class PatientOverview(QWidget):
    """Overview of a selected patient."""

    def __init__(self):
        super().__init__()

        self.setAutoFillBackground(True)

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor('blue'))
        self.setPalette(palette)


class Overview(QGroupBox):
    """
    Widget for the right-hand side of the main interface, displays details
    of a patient along with other functionalities.
    """

    def __init__(self, parent):
        super().__init__('Overview', parent=parent)

        # For this section of the interface, initillay (upon app startup)
        # no patient is selected, thus we display a placeholder label in the
        # center. Upon selection of a patient, this widget should update to
        # display the details of that patient, plus other functionalities.

        self.initial_label = NoPatientLabel()
        self.patient_overview = PatientOverview()

        self.layout = QStackedLayout()
        self.layout.addWidget(self.initial_label)  # default
        self.layout.addWidget(self.patient_overview)

        self.setLayout(self.layout)

    def change_displayed_patient(self, patient: Patient):
        """
        Callback function to change the patient displayed.
        """
        self.layout.setCurrentIndex(1)  # display patient overview

        print(f"{patient.name} ({patient.alias})")

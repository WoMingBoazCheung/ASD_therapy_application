"""
File containing classes for the window that allows for displaying the progress
of a single patient.
"""

from PyQt6.QtWidgets import QWidget

from model.patient import Patient


class PatientProgressViewWindow(QWidget):
    """
    Free floating window for viewing the progress of a patient across
    multiple sessions.
    Currently one window is created to display one graph that is specified.
    """

    def __init__(self, patient: Patient):
        super().__init__()

        self.patient = patient

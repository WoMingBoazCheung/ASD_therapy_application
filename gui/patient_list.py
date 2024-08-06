"""
Class for the list of all patients.
Currently resides in the main window.
"""

from PyQt6.QtWidgets import QGroupBox


class PatientList(QGroupBox):

    def __init__(self, parent):
        super().__init__("Patients", parent=parent)

        self.setMaximumWidth(300)

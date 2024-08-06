"""
Class for the overview of a patient, if one is selected from the patient list.
Displays placeholder message if no patient is selected.
"""

from PyQt6.QtWidgets import QGroupBox


class PatientOverview(QGroupBox):

    def __init__(self, parent):
        super().__init__("Patient Overview", parent=parent)

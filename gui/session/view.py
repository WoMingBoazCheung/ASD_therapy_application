"""
File containing classes for the window that allows for viewing the result of
one single session.
"""

from PyQt6.QtWidgets import QWidget

from model.patient import Patient
from model.session import Session


class SessionViewWindow(QWidget):
    """
    Free floating window for viewing data of a single session.
    """

    def __init__(self, patient: Patient, session: Session):
        super().__init__()

        # Data to display:
        self.patient = patient
        self.session = session

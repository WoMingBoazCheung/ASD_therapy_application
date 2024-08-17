"""
File containing classes for the window that allows for creating a new session.
"""

from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QVBoxLayout, QMessageBox
from PyQt6.QtWidgets import QDialogButtonBox as BBox

from model.patient import Patient
from gui.session.form import SessionFormLayout


class NewSession(QDialog):
    """Dialog window that creates a new session."""

    def __init__(self, patient: Patient, parent=None):
        super().__init__(parent)
        self.patient = patient  # patient that we're dealing with

        self.setWindowTitle('New Session')

        # Buttons in the dialog:
        buttons = (
            BBox.StandardButton.Save | BBox.StandardButton.Cancel
        )
        self.button_box = QDialogButtonBox(buttons)
        self.button_box.accepted.connect(self.create_session)
        self.button_box.rejected.connect(self.reject)

        # The form in the dialog:
        self.session_form = SessionFormLayout()

        layout = QVBoxLayout()
        layout.addLayout(self.session_form)
        layout.addWidget(self.button_box)

        self.setLayout(layout)

    def create_session(self):
        # Custom function for saving the new patient into DB before exiting.
        valid, err_messages = self.session_form.validate_fields()

        # Handler when the form is not valid:
        if not valid:
            QMessageBox.warning(
                self,
                'Some fields entered are invalid!',
                "\n".join(err_messages),
                buttons=QMessageBox.StandardButton.Ok,
                defaultButton=QMessageBox.StandardButton.Ok
            )
            return

        self.accept()

        # TODO: CALL WORKER THREAD HERE (after the dialog's been hidden)

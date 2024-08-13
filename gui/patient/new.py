"""
File containing classes for the window that allows for creating a new patient.
"""

import shelve
from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QVBoxLayout, QMessageBox
from PyQt6.QtWidgets import QDialogButtonBox as BBox

from model.patient import Patient
from gui.patient.form import PatientFormLayout


class NewPatient(QDialog):
    """Dialog window that creates a new patient."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle('New Patient')

        # Buttons in the dialog:
        buttons = (
            BBox.StandardButton.Save | BBox.StandardButton.Cancel
        )
        self.button_box = QDialogButtonBox(buttons)
        self.button_box.accepted.connect(self.create_entry)
        self.button_box.rejected.connect(self.reject)
        self.button_box.setCenterButtons(True)

        # The form in the dialog:
        self.patient_form = PatientFormLayout()

        layout = QVBoxLayout()
        layout.addLayout(self.patient_form)
        layout.addWidget(self.button_box)

        self.setLayout(layout)

    def create_entry(self):
        # Custom function for saving the new patient into DB before quitting.
        valid, err_messages = self.patient_form.validate_fields()

        if not valid:
            QMessageBox.warning(
                self,
                'Some fields entered are invalid!',
                "\n".join(err_messages),
                buttons=QMessageBox.StandardButton.Ok,
                defaultButton=QMessageBox.StandardButton.Ok
            )
        else:
            with shelve.open('database') as db:
                patients = db['patients']
                patients.append(
                    Patient(
                        self.patient_form.get_name(),
                        self.patient_form.get_alias(),
                        self.patient_form.get_birthday(),
                    )
                )
                db['patients'] = patients

            self.accept()

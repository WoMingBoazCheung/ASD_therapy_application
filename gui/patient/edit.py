"""
File containing classes for the window that allows for editing and deleting
an existing patient.
"""

import shelve
from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QVBoxLayout, QMessageBox,
    QPushButton,
)
from PyQt6.QtWidgets import QDialogButtonBox as BBox

# from model.patient import Patient
from gui.patient.form import PatientFormLayout


class EditPatient(QDialog):
    """Dialog window that edits or deletes an existing patient."""

    def __init__(self, patient, parent=None):
        super().__init__(parent)

        self.setWindowTitle('Edit Patient')

        self.patient = patient  # the patient that we're editing

        # Buttons in the dialog:
        buttons = (
            BBox.StandardButton.Save | BBox.StandardButton.Cancel
        )
        self.button_box = QDialogButtonBox(buttons)
        self.button_box.accepted.connect(self.edit_entry)
        self.button_box.rejected.connect(self.reject)

        # The Delete button:
        self.delete_button = QPushButton('DELETE')
        self.delete_button.clicked.connect(self.delete_entry)

        # The form in the dialog:
        self.patient_form = PatientFormLayout(patient=self.patient)

        # The layout for the bottom row of buttons:
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.button_box)

        layout = QVBoxLayout()
        layout.addLayout(self.patient_form)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def edit_entry(self):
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

                for i, patient in enumerate(patients):
                    if patient.uuid == self.patient.uuid:
                        patients[i].name = self.patient_form.get_name()
                        patients[i].alias = self.patient_form.get_alias()
                        patients[i].birthday = self.patient_form.get_birthday()
                        break

                db['patients'] = patients

            self.accept()

    def delete_entry(self):
        # Custom function for deleting a patient, and all its data.
        confirmed = QMessageBox.warning(
            self,
            'Are you really sure?',
            "Are you really sure?\n This will remove all the user's data too!",
            buttons=(
                QMessageBox.StandardButton.No | QMessageBox.StandardButton.Yes
            ),
            defaultButton=QMessageBox.StandardButton.No,
        )

        if confirmed == QMessageBox.StandardButton.Yes:
            with shelve.open('database') as db:
                patients = db['patients']

                for i, patient in enumerate(patients):
                    if patient.uuid == self.patient.uuid:
                        patients.pop(i)

                db['patients'] = patients

            self.accept()
        else:
            pass  # no, just do nothing

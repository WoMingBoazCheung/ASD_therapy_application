"""
File containing the class for the form widget for creating / editing a patient.
"""

from datetime import date
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QDateEdit

from model.patient import Patient


class PatientFormLayout(QFormLayout):
    """Form layout for a patient. (expandable)"""

    def __init__(self, patient: Patient = None, parent=None):
        # If we are using the form in edit mode, then patient will be passed in
        # as the patient that we need to edit.
        super().__init__(parent)

        self.name_field = QLineEdit()
        self.name_field.setMaxLength(50)

        self.alias_field = QLineEdit()
        self.alias_field.setMaxLength(50)

        self.birthday_field = QDateEdit()
        self.birthday_field.setDisplayFormat('yyyy-MM-dd')
        self.birthday_field.setMaximumDate(date.today())

        # If the form is in edit mode, then we need to fill out the form with
        # existing data:
        if patient:
            self.name_field.setText(patient.name)
            self.alias_field.setText(patient.alias)
            self.birthday_field.setDate(patient.birthday)

        self.addRow("Name:", self.name_field)
        self.addRow("Alias:", self.alias_field)
        self.addRow("Birthday (Y-M-D):", self.birthday_field)

    def get_name(self) -> str:
        return self.name_field.text().strip()

    def get_alias(self) -> str:
        return self.alias_field.text().strip()

    def get_birthday(self) -> date:
        return self.birthday_field.date().toPyDate()

    def validate_fields(self) -> (bool, [str]):
        """
        Validates form fields.
        Returns a tuple containing a bool value signifying whether inputs are
        valid, and a list of error messages.
        """
        valid = True
        error_messages = []

        name = self.get_name()
        alias = self.get_alias()

        if not len(name) > 0:
            valid = False
            error_messages.append("Name must not be empty.")

        if not len(alias) > 0:
            valid = False
            error_messages.append("Alias must not be empty.")

        return (valid, error_messages)

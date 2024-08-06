"""
File containing the class for the list of all patients that resides
in the main window, the class that displays one patient in the list,
and the class that represents the button that adds a new patient.
"""

from PyQt6.QtWidgets import (
        QGroupBox, QListWidget, QListWidgetItem, QVBoxLayout, QPushButton
)


class PatientListItem(QListWidgetItem):
    """
    One item in the patient list view representing one patient.
    Clicking on it results in the overview displaying data of the patient.
    """

    def __init__(self, patient):
        super().__init__()

        self.setText(
            f"{patient.alias} ({patient.get_age_years()})"
        )


class AddNewPatientButton(QPushButton):
    """
    The button that adds a new patient.
    """

    def __init__(self):
        super().__init__()

        self.setText('Add New Patient')


class PatientList(QGroupBox):
    """
    List of patients on the right side of the main window, also contains
    the button for adding a new patient.
    """

    def __init__(self, patients, parent):
        super().__init__("Patients", parent=parent)

        self.setMaximumWidth(300)

        patient_list = QListWidget(self)
        for patient in patients:
            patient_list.addItem(
                PatientListItem(patient)
            )

        layout = QVBoxLayout()
        layout.addWidget(
            AddNewPatientButton()
        )
        layout.addWidget(patient_list)

        self.setLayout(layout)

"""
File containing the class for the list of all patients that resides
in the main window, the class that displays one patient in the list,
and the class that represents the button that adds a new patient.
"""

from PyQt6.QtWidgets import (
        QGroupBox, QListWidget, QListWidgetItem, QVBoxLayout, QPushButton
)
from model.patient import Patient


class PatientListItem(QListWidgetItem):
    """
    One item in the patient list view representing one patient.
    Clicking on it results in the overview displaying data of the patient.
    """

    def __init__(self, patient: Patient):
        super().__init__()
        self.patient = patient  # link to patient's data in here

        self.setText(
            f"{patient.alias} ({patient.get_age_years()})"
        )


class AddNewPatientButton(QPushButton):
    """
    The button that adds a new patient.
    """

    def __init__(self, click_callback):
        super().__init__()

        self.setText('Add New Patient')
        self.clicked.connect(click_callback)


class Sidebar(QGroupBox):
    """
    Widget that contains the list of patients on the right side of the main
    window, also contains the button for adding a new patient.
    """

    def __init__(self, patients: list[Patient], parent, new_patient_callback):
        super().__init__('Patients', parent=parent)

        self.setMaximumWidth(300)

        self.patient_list = QListWidget(self)
        for patient in patients:
            self.patient_list.addItem(
                PatientListItem(patient)
            )
        self.patient_list.itemSelectionChanged.connect(self.patient_changed)

        layout = QVBoxLayout()
        layout.addWidget(
            AddNewPatientButton(new_patient_callback)
        )
        layout.addWidget(self.patient_list)

        self.setLayout(layout)

    def patient_changed(self):
        """
        The function where the selected patient is changed.
        """
        item = self.patient_list.currentItem()  # item is a QListWidgetItem
        print(f"{item.patient.name} ({item.patient.alias})")

        # TODO: call callback function to update patient displayed

"""
File containing the class for the list of all patients that resides
in the main window, the class that displays one patient in the list,
and the class that represents the button that adds a new patient.
"""

import shelve
from PyQt6.QtWidgets import (
        QGroupBox, QListWidget, QListWidgetItem, QVBoxLayout, QPushButton
)
from model.patient import Patient
from gui.patient.new import NewPatient


class PatientListItem(QListWidgetItem):
    """
    One item in the patient list view representing one patient.
    Clicking on it results in the overview displaying data of the patient.
    """

    def __init__(self, patient: Patient):
        super().__init__()
        # Note: We have to store a link to the patient's data in here for
        # use later, since ListWidget returns an instance of QListWidgetItem
        # instead of an index upon clicking a list item.
        self.patient = patient

        self.setText(
            f"{patient.alias} ({patient.get_age_years()})"
        )


class Sidebar(QGroupBox):
    """
    Widget that contains the list of patients on the right side of the main
    window, also contains the button for adding a new patient.
    """

    def __init__(self, parent, select_patient_callback):
        super().__init__('Patients', parent=parent)

        self.setMaximumWidth(300)

        # Initialize data:
        self.patients = self.load_patients()

        # List of patients:
        self.patient_list = QListWidget(self)
        for patient in self.patients:
            self.patient_list.addItem(
                PatientListItem(patient)
            )
        self.patient_list.itemSelectionChanged.connect(self.patient_changed)
        self.select_callback = select_patient_callback  # install callback func
        # (select_callback is called in the instance method patient_changed)

        # Button to add a new patient:
        self.new_patient_button = QPushButton('Add New Patient')
        self.new_patient_button.clicked.connect(self.new_patient_clicked)

        layout = QVBoxLayout()
        layout.addWidget(self.new_patient_button)
        layout.addWidget(self.patient_list)

        self.setLayout(layout)

    def load_patients(self):
        """
        Loads the list of all patients, used upon init and upon update.
        Returns a COPY of the list of patients in the database.
        """
        with shelve.open('database') as db:
            # db['patients'] should contain the list of Patient objects
            if 'patients' not in db:  # file not exist or opened first time
                db['patients'] = []

            patients = db['patients']

        return patients

    def refresh_patient_list(self):
        """
        Refresh the embedded patient list in the sidebar.
        Assumes that self.patients contains the correct data.
        """
        self.patient_list.clear()
        for patient in self.patients:
            self.patient_list.addItem(
                PatientListItem(patient)
            )
        self.patient_list.update()

    def patient_changed(self):
        """Callback when selecting a new patient from the list."""
        item = self.patient_list.currentItem()  # item is a QListWidgetItem
        self.select_callback(item.patient)  # calling the Overview's callback

    def new_patient_clicked(self):
        """
        Callback upon clicking the new patient button. Creates a dialog window
        to create a new patient. Background freezes until dialog is dismissed.
        """
        dialog = NewPatient()
        if dialog.exec():
            # new patient added successfully, refresh UI
            self.patients = self.load_patients()
            self.refresh_patient_list()
        else:
            pass  # canceled, no action

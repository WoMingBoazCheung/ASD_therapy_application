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

        self.setText(f"{patient.alias}")  # can be customized in the future


class Sidebar(QGroupBox):
    """
    Widget that contains the list of patients on the right side of the main
    window, also contains the button for adding a new patient.
    """

    def __init__(self, select_patient_callback, parent=None):
        super().__init__('Patients', parent=parent)

        self.setMaximumWidth(300)

        # Initialize data:
        self.patients = self._load_patients()

        # List of patients:
        self.patient_list = QListWidget(self)
        self._refresh_patient_list()
        self.patient_list.itemSelectionChanged.connect(self.patient_changed)

        # Installing callback function inside PatientOverview for updating the
        # current displayed patient (upon clicking on a different patient):
        # (select_patient_callback is passed in on initializtion)
        # (self.select_callback is called in self.patient_changed upon signal)
        self.select_callback = select_patient_callback

        # Button to add a new patient:
        self.new_patient_button = QPushButton('Add New Patient')
        self.new_patient_button.clicked.connect(self.new_patient_clicked)

        layout = QVBoxLayout()
        layout.addWidget(self.new_patient_button)
        layout.addWidget(self.patient_list)

        self.setLayout(layout)

    def _load_patients(self):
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

    def _refresh_patient_list(self):
        """
        Refresh the embedded patient list in the sidebar with new data.
        !!! Assumes that self.patients contains the correct data already.
        """
        self.patient_list.clear()

        for patient in self.patients:
            self.patient_list.addItem(PatientListItem(patient))

        self.patient_list.update()

    def refresh_patient_list_completely(self, patient: Patient):
        """
        Callback that loads new patient data AND refreshes the UI at the
        same time. This callback is used primarily EXTERNALLY upon
        patient edit or patient deletion within the Overview widget.

        @param patient : the patient that was being edited or had been deleted
        """
        self.patients = self._load_patients()
        self._refresh_patient_list()

        if patient:
            uuid = patient.uuid
            for p in self.patients:
                if p.uuid == uuid:
                    # Find the corresponding QListWidgetItem and set it as current
                    for i in range(self.patient_list.count()):
                        item = self.patient_list.item(i)
                        if item.patient.uuid == uuid:
                            self.patient_list.setCurrentItem(item)
                            break
                    self.select_callback(p)  # reselect patient
                    return

        self.select_callback(None)  # patient deleted or not found, revert to init screen

    def patient_changed(self):
        """
        Callback when selecting a new patient from the list.
        """
        item = self.patient_list.currentItem()  # item is a QListWidgetItem
        self.select_callback(item.patient)  # calling the Overview's callback

    def new_patient_clicked(self):
        """
        Callback upon clicking the new patient button. Creates a dialog window
        to create a new patient. Background freezes until dialog is dismissed.
        """
        dialog = NewPatient(parent=self)

        if dialog.exec():
            # New patient added successfully, refresh UI:
            self.patients = self._load_patients()
            self._refresh_patient_list()
        else:
            pass  # dialog canceled, no action

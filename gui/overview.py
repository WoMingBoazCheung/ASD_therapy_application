"""
File containing the class for the overview of a patient, if one is selected
from the patient list.
Displays placeholder message if no patient is selected.
"""

import shelve
from PyQt6.QtWidgets import (
    QWidget, QGroupBox, QVBoxLayout, QHBoxLayout, QLabel, QStackedLayout,
    QListWidget, QListWidgetItem, QPushButton,
)
from PyQt6.QtCore import Qt

from model.patient import Patient
from model.session import Session
from gui.session.new import NewSession


class NoPatientLabel(QWidget):
    """Label in the middle when no patient is selected initially."""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout()
        layout.addWidget(
            QLabel('Select a patient to begin.'),
            alignment=Qt.AlignmentFlag.AlignCenter
        )
        self.setLayout(layout)


class SessionListItem(QListWidgetItem):
    """
    One item in the session list representing one session of a patient.
    Double clicking results in displaying data of the session in a modal.
    """

    def __init__(self, session: Session):
        super().__init__()

        self.session = session

        s_date = self.session.session_date
        duration = self.session.duration
        self.setText(
            f"Session on {s_date.strftime('%B %d, %Y')} " +
            f"for around {duration.total_seconds() // 60} minutes"
        )


class PatientOverview(QWidget):
    """Overview of a selected patient."""

    def __init__(self, parent=None):
        super().__init__(parent)

        # Note: Initially this widget should be in an empty state, since
        # no patient would have been selected. Update with callback func.
        self.patient = None

        self.alias_label = QLabel('', self)
        self.name_label = QLabel('', self)
        self.birthday_label = QLabel('', self)
        self.age_label = QLabel('', self)

        self.session_list = QListWidget(self)
        # TODO: Link session selection callback (after doing CRUD for sessions)

        # Button to edit the patient's details:
        self.edit_patient_button = QPushButton('Edit Patient Details')
        self.edit_patient_button.clicked.connect(self.edit_patient_clicked)

        # Button to add a new session to a patient:
        self.new_session_button = QPushButton('Submit a New Session')
        self.new_session_button.clicked.connect(self.new_session_clicked)

        # Building layout:
        layout = QVBoxLayout()
        layout.addWidget(self.alias_label)
        layout.addSpacing(20)
        layout.addWidget(self.name_label)
        layout.addWidget(self.birthday_label)
        layout.addWidget(self.age_label)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.edit_patient_button)
        button_layout.addWidget(self.new_session_button)
        layout.addLayout(button_layout)

        layout.addWidget(self.session_list)

        self.setLayout(layout)

    def display_patient(self, patient: Patient):
        """
        Callback method for displaying a patient's data (from initial state).
        Also used to switch from displaying one patient's data to another.
        """
        self.patient = patient

        self.alias_label.setText(f'" {patient.alias} "')
        self.name_label.setText(f"Name: {patient.name}")
        self.birthday_label.setText(f"Birthday: {patient.birthday}")
        self.age_label.setText(f"Age: {patient.get_age_years()}")

        self.session_list.clear()
        for session in patient.sessions:
            self.session_list.addItem(SessionListItem(session))
        self.session_list.update()

    def load_sessions(self):
        """
        Loads the list of all sessions for current patient, used upon update.
        Replace the stored copy of patient with a new copy IN PLACE.
        !!! Assume self.patient still exists in DB.
        """
        with shelve.open('database') as db:
            patients = db['patients']
            for patient in patients:
                if patient.uuid == self.patient.uuid:
                    self.patient = patient
                    break

    def refresh_session_list(self):
        """
        Refresh the embedded session list in the patient overview.
        Assumes that self.patient.sessions contains the correct data.
        """
        self.session_list.clear()
        for session in self.patient.sessions:
            self.session_list.addItem(SessionListItem(session))
        self.session_list.update()

    def edit_patient_clicked(self):
        """
        Callback upon clicking the edit patient button. Creates a dialog window
        to edit the current patient's data. Updates UI upon successful edit.
        """
        pass  # TODO

    def new_session_clicked(self):
        """
        Callback upon clicking the new session button. Creates a dialog window
        to create a new session. Background freezes until dialog is dismissed.
        """
        dialog = NewSession(self.patient, self)  # assumes self.patient exists
        if dialog.exec():
            # new session added successfully, refresh UI
            self.load_sessions()
            self.refresh_session_list()
        else:
            pass  # canceled, no action


class Overview(QGroupBox):
    """
    Widget for the right-hand side of the main interface, displays details
    of a patient along with other functionalities.
    """

    def __init__(self, parent=None):
        super().__init__('Overview', parent=parent)

        # For this section of the interface, initillay (upon app startup)
        # no patient is selected, thus we display a placeholder label in the
        # center. Upon selection of a patient, this widget should update to
        # display the details of that patient, plus other functionalities.

        self.initial_label = NoPatientLabel(self)
        self.patient_overview = PatientOverview(self)

        self.layout = QStackedLayout()
        self.layout.addWidget(self.initial_label)  # default
        self.layout.addWidget(self.patient_overview)

        self.setLayout(self.layout)

    def change_displayed_patient(self, patient: Patient):
        """
        Callback function to change the patient displayed.
        """
        # First update the data of patient overview in the background:
        self.patient_overview.display_patient(patient)

        # Then actually display the overview from the stacked layout:
        self.layout.setCurrentIndex(1)

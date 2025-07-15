"""
File containing the class for the overview of a patient, if one is selected
from the patient list.
Displays placeholder message if no patient is selected.
"""

from PyQt6.QtWidgets import (
    QWidget, QGroupBox, QVBoxLayout, QHBoxLayout, QLabel, QStackedLayout,
    QListWidget, QListWidgetItem, QPushButton, QProgressDialog, QMessageBox,
    QMenu,
)
from PyQt6.QtCore import Qt, QThreadPool
from PyQt6.QtGui import QAction

from model.patient import Patient
from model.session import Session
from gui.patient.edit import EditPatient
from gui.session.new import NewSession
from gui.session.view import SessionViewWindow
from gui.progress_view import ProgressViewWindow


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
            f"Session on {s_date.strftime('%B %d, %Y')} ---- " +
            f"for around {round(duration.total_seconds() / 60, 2)} minutes"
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
        self.session_list.itemDoubleClicked.connect(self.view_session)

        # Button to edit the patient's details:
        self.edit_patient_button = QPushButton('Edit Patient Details')
        self.edit_patient_button.clicked.connect(self.edit_patient_clicked)

        # Button to delete the patient:
        self.delete_patient_button = QPushButton('Delete Patient')
        self.delete_patient_button.clicked.connect(self.delete_patient_clicked)

        # External callback FUNCTION passed in later, to update sidebar and
        # to redisplay patient data (or return to no patient selected status):
        self.refresh_patient_sidebar_callback = None  # injected later

        # Button to add a new session to a patient:
        self.new_session_button = QPushButton('Submit a New Session')
        self.new_session_button.clicked.connect(self.new_session_clicked)

        # The thread pool object for use in processing session recordings
        # asynchronously later:
        self.threadpool = QThreadPool()

        # Button, drop-down menu, and actions for patient progess tracking:
        self.tracking_menu_button = QPushButton('Progess')
        self.tracking_menu_button.setMaximumWidth(100)
        self.tracking_menu = QMenu()

        self.t_mutual_attention_rate = QAction("Mutual Attention Rate")
        self.t_mutual_attention_rate.triggered.connect(
            self._t_mutual_attention_rate
        )
        self.t_joint_attention_rate = QAction("Joint Attention Rate")
        self.t_joint_attention_rate.triggered.connect(
            self._t_joint_attention_rate
        )

        self.tracking_menu.addAction(self.t_mutual_attention_rate)
        self.tracking_menu.addAction(self.t_joint_attention_rate)
        self.tracking_menu_button.setMenu(self.tracking_menu)

        # Building layout:
        layout = QVBoxLayout()

        top_layout = QHBoxLayout()
        top_layout.addWidget(self.alias_label)
        top_layout.addWidget(self.tracking_menu_button)
        layout.addLayout(top_layout)

        # layout.addWidget(self.alias_label)
        layout.addSpacing(20)
        layout.addWidget(self.name_label)
        layout.addWidget(self.birthday_label)
        layout.addWidget(self.age_label)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.edit_patient_button)
        button_layout.addWidget(self.delete_patient_button)
        button_layout.addWidget(self.new_session_button)
        layout.addLayout(button_layout)

        layout.addWidget(self.session_list)

        self.setLayout(layout)

    def display_patient(self, patient: Patient):
        """
        Callback method for displaying a patient's data (from initial state).
        Also used to switch from displaying one patient's data to another.

        Function is called externally in a method of the Overview class, which
        is in turn also called externally by the sidebar.
        """
        self.patient = patient

        self.alias_label.setText(f'" {patient.alias} "')
        self.name_label.setText(f"Name: {patient.name}")
        self.birthday_label.setText(f"Birthday: {patient.birthday}")
        self.age_label.setText(f"Age: {patient.get_age_years()}")

        self._refresh_session_list()

    def _refresh_session_list(self):
        """
        Refresh the embedded session list in the patient overview.
        !!! Assumes that self.patient.sessions contains the correct data.
        !!! Correct data is loaded by a method in the Sidebar class btw.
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
        dialog = EditPatient(self.patient, self)  # assumes self.patient exists

        if dialog.exec():
            # use the injected callback to update sidebar (and will also
            # re-display the selected patient if not deleted)
            self.refresh_patient_sidebar_callback(self.patient)
        else:
            pass  # canceled, no action

    def delete_patient_clicked(self):
        """
        Callback upon clicking the delete patient button. Creates a confirmation
        dialog and deletes the patient if confirmed.
        """
        if not self.patient:
            return

        reply = QMessageBox.question(
            self,
            'Delete Patient',
            f'Are you sure you want to delete "{self.patient.alias}"?\nThis action cannot be undone.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            import shelve
            with shelve.open('database') as db:
                patients = db['patients']
                patients = [p for p in patients if p.uuid != self.patient.uuid]
                db['patients'] = patients
            self.refresh_patient_sidebar_callback(None)  # Go back to initial screen

    def new_session_clicked(self):
        """
        Callback upon clicking the new session button. Creates a dialog window
        to create a new session. Background freezes until dialog is dismissed.
        """
        self.progess_dialog = QProgressDialog(parent=self)
        self.progess_dialog.setCancelButton(None)  # no cancel button, for now
        # BUG: When new session form opens, an empty progress dialog opens too.

        # First we define the signal handlers for session processing worker:
        # The reason that they are nested functions is because they would still
        # have access to the class instance through 'self' without taking it in
        # as a parameter.

        def work_started():
            self.progess_dialog.setLabelText('Starting up.')
            self.progess_dialog.exec()

        def progress_update(value: int, msg: str):
            self.progess_dialog.setLabelText(msg)
            self.progess_dialog.setValue(value)

        def work_finished():
            self.progess_dialog.accept()
            # Refreshing self.patient from inside the PatientOverview widget
            # DOES NOT WORK (tested). Thus we need our external callback here:
            self.refresh_patient_sidebar_callback(self.patient)

        def work_threw_error(err):
            self.progess_dialog.reject()
            QMessageBox.critical(
                self,
                'Error Occurred Processing Therapy Recording',
                repr(err),
            )

        dialog = NewSession(
            self.patient, self.threadpool,
            work_started, work_finished,
            progress_update, work_threw_error,
            parent=self
        )
        dialog.exec()

    def view_session(self, item):
        """
        Internal callback to view data of a single session.
        Note: Currently only 1 such window can be active at a given time, and
        opening a new window will replace the current one, because of how PyQt6
        windows work.
        """
        # Note: item passed in is a QListWidgetItem (SessionListItem)
        self.session_window = SessionViewWindow(self.patient, item.session)
        self.session_window.show()

    # Progress Tracking Callbacks:
    # NOTE: Keep writing new methods for tracking new metrics is a code smell;
    # it's better to use some sort of function factory to achieve this.

    def _t_mutual_attention_rate(self):
        """
        Internal callback function for gathering and displaying data across
        multiple sessions.
        """
        if len(self.patient.sessions) < 2:
            QMessageBox.information(
                self, 'Not Enough Data',
                'Please have data for at least 2 sessions.'
            )
            return

        self.progress_window = ProgressViewWindow(
            [s.mutual_attention_rate for s in self.patient.sessions],
            'Mutual Attention Rate'
        )
        self.progress_window.show()

    def _t_joint_attention_rate(self):
        """
        Internal callback function for gathering and displaying data across
        multiple sessions.
        """
        if len(self.patient.sessions) < 2:
            QMessageBox.information(
                self, 'Not Enough Data',
                'Please have data for at least 2 sessions.'
            )
            return

        self.progress_window = ProgressViewWindow(
            [s.joint_attention_rate for s in self.patient.sessions],
            'Joint Attention Rate'
        )
        self.progress_window.show()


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

    def inject_sidebar_update_callback(self, callback):
        """
        Function used to inject the sidebar's callback function to update
        the list of patients into self.patient_overview.
        (And to also redisplay the patient with new updated data.)
        !!! Must be called right after creating the sidebar and the overview.
        """
        self.patient_overview.refresh_patient_sidebar_callback = callback

    def change_displayed_patient(self, patient: Patient = None):
        """
        Callback function to change the patient displayed, or un-display a
        patient if no patient is passed in.
        Used EXTERNALLY from the sidebar to display a patient in the overview.
        """
        if patient:
            # First update the data of patient overview in the background:
            self.patient_overview.display_patient(patient)

            # Then actually display the overview from the stacked layout:
            self.layout.setCurrentIndex(1)
        else:
            # Un-display a patient by returning back to empty screen:
            self.layout.setCurrentIndex(0)

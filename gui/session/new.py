"""
File containing classes for the window that allows for creating a new session.
"""

from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QVBoxLayout, QMessageBox
from PyQt6.QtWidgets import QDialogButtonBox as BBox
from PyQt6.QtCore import QThreadPool

from model.patient import Patient
from gui.session.form import SessionFormLayout
from gui.session.worker import Worker


class NewSession(QDialog):
    """Dialog window that creates a new session."""

    def __init__(self, patient: Patient, threadpool: QThreadPool,
                 work_started_callback, work_finished_callback,
                 progress_update_callback, error_occurred_callback,
                 parent=None):
        super().__init__(parent)
        self.patient = patient  # patient that we're dealing with
        self.threadpool = threadpool  # threadpool for running worker later

        # Callback functions for worker later:
        self.work_started_func = work_started_callback
        self.work_finished_func = work_finished_callback
        self.progress_update_func = progress_update_callback
        self.error_occurred_func = error_occurred_callback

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

        # Start session recording processing worker on another thread:
        worker = Worker(
            self.patient.uuid, self.session_form.get_session_date(),
            self.session_form.get_file_path(),
            self.session_form.get_diff_angle_file_path(),
            self.session_form.get_therapist_file_path(),
            self.session_form.use_alternate_algo(),
        )
        worker.signals.work_started.connect(self.work_started_func)
        worker.signals.work_finished.connect(self.work_finished_func)
        worker.signals.progress_update.connect(self.progress_update_func)
        worker.signals.error_occurred.connect(self.error_occurred_func)

        self.threadpool.start(worker)

        self.accept()

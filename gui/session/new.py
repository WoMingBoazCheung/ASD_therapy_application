"""
File containing classes for the window that allows for creating a new session.
"""

from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QVBoxLayout, QMessageBox, QPushButton
from PyQt6.QtWidgets import QDialogButtonBox as BBox
from PyQt6.QtCore import QThreadPool

from model.patient import Patient
from gui.session.form import SessionFormLayout
from gui.session.worker import Worker
from gui.session.metric_selection import MetricSelectionDialog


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
        
        # Store selected metrics from stage 1
        self.selected_metrics = []
        self.session_form = None

        # Start with metric selection (Stage 1)
        self.show_metric_selection()

    def show_metric_selection(self):
        """Stage 1: Show metric selection dialog."""
        metric_dialog = MetricSelectionDialog(self)
        
        if metric_dialog.exec() == QDialog.DialogCode.Accepted:
            self.selected_metrics = metric_dialog.get_selected_metrics()
            self.show_session_form()
        else:
            # User cancelled metric selection, close the dialog
            self.reject()
    
    def show_session_form(self):
        """Stage 2: Show the session form with fields based on selected metrics."""
        self.setWindowTitle('New Session - Enter Recording Details')
        
        # Create the session form with selected metrics
        self.session_form = SessionFormLayout(parent=self, selected_metrics=self.selected_metrics)
        
        # Buttons in the dialog:
        buttons = (
            BBox.StandardButton.Cancel
        )
        self.button_box = QDialogButtonBox(buttons)
        
        # Add custom Submit button
        self.submit_button = QPushButton("Submit")
        self.submit_button.clicked.connect(self.create_session)
        self.submit_button.setDefault(True)
        self.button_box.addButton(self.submit_button, QDialogButtonBox.ButtonRole.AcceptRole)
        
        self.button_box.rejected.connect(self.reject)
        
        # Create layout
        layout = QVBoxLayout()
        
        # Add a header showing selected metrics
        from PyQt6.QtWidgets import QLabel
        metrics_text = ", ".join([
            metric.replace('_', ' ').title() for metric in self.selected_metrics
        ])
        header_label = QLabel(f"Selected Metrics: {metrics_text}")
        header_label.setStyleSheet("font-weight: bold; padding: 10px; background-color: #f0f0f0; border-radius: 5px;")
        layout.addWidget(header_label)
        
        layout.addLayout(self.session_form)
        layout.addWidget(self.button_box)
        
        self.setLayout(layout)
        
        # Show the dialog
        self.show()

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

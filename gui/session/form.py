"""
File containing the class for the form widget for creating / editing a session.
"""

from datetime import date
from typing import List, Tuple
from PyQt6.QtWidgets import (
    QFormLayout, QDateEdit, QPushButton, QHBoxLayout, QLabel,
    QFileDialog, QCheckBox,
)
from PyQt6.QtWidgets import QDialogButtonBox as BBox
from PyQt6.QtCore import QDir, QFileInfo


class SessionFormLayout(QFormLayout):
    """
    Form layout for a session.
    Dynamically shows input fields based on selected metrics.
    """

    def __init__(self, parent=None, selected_metrics=None):
        super().__init__(parent)
        self.parent_widget = parent  # for use in defining modals
        self.selected_metrics = selected_metrics or []

        self.session_date_field = QDateEdit()
        self.session_date_field.setDisplayFormat('yyyy-MM-dd')

        # Variables for the absolute file paths of the input files:
        # (currently only supports ONE input file of each type)
        self.current_file_path = ''
        self.current_diff_angle_path = ''  # camera from different angle
        self.current_therapist_input_path = ''

        # Initialize UI components but don't add them to layout yet
        self.browse_button = QPushButton('Browse')
        self.browse_button.clicked.connect(self.file_dialog)

        self.diff_angle_browse_button = QPushButton('Browse')
        self.diff_angle_browse_button.clicked.connect(
            self.diff_angle_file_dialog
        )

        self.therapist_input_browse_button = QPushButton('Browse')
        self.therapist_input_browse_button.clicked.connect(
            self.therapist_file_dialog
        )

        # The labels for previewing the NAMES of the files selected:
        self.file_label = QLabel()  # empty initially
        self.diff_angle_file_label = QLabel()
        self.therapist_file_label = QLabel()

        # Button for selecting the video processing algorithm:
        self.algo_choice_tickbox = QCheckBox()

        # Create layouts for file selection
        self.browse_layout = QHBoxLayout()
        self.browse_layout.addWidget(self.browse_button)
        self.browse_layout.addWidget(self.file_label)

        self.diff_angle_browse_layout = QHBoxLayout()
        self.diff_angle_browse_layout.addWidget(self.diff_angle_browse_button)
        self.diff_angle_browse_layout.addWidget(self.diff_angle_file_label)

        self.therapist_browse_layout = QHBoxLayout()
        self.therapist_browse_layout.addWidget(self.therapist_input_browse_button)
        self.therapist_browse_layout.addWidget(self.therapist_file_label)

        # Always add session date
        self.addRow("Session Date:", self.session_date_field)
        
        # Dynamically add fields based on selected metrics
        self._setup_dynamic_fields()
    
    def _setup_dynamic_fields(self):
        """Setup form fields based on selected metrics."""
        # Determine which fields are needed based on selected metrics
        needs_session_recording = any(metric in self.selected_metrics 
                                    for metric in ['body_language', 'eye_contact', 'speech'])
        needs_diff_angle = 'eye_contact' in self.selected_metrics
        needs_therapist_input = 'speech' in self.selected_metrics
        
        # Add session recording field if needed by any metric
        if needs_session_recording:
            self.addRow("Session Recording:", self.browse_layout)
            
        # Add different angle recording field if needed for eye contact
        if needs_diff_angle:
            self.addRow("Recording from Another Angle:", self.diff_angle_browse_layout)
            
        # Add therapist input field if needed for speech analysis
        if needs_therapist_input:
            self.addRow("Therapist Voice Input:", self.therapist_browse_layout)
            
        # Add algorithm choice specifically for eye contact analysis
        if 'eye_contact' in self.selected_metrics:
            self.addRow(
                "Use GazeNet Algorithm (Eye Contact):",
                self.algo_choice_tickbox
            )

        # Add submit button
        self.submit_button = QPushButton("Submit")
        self.submit_button.clicked.connect(self._on_submit)
        self.addRow("", self.submit_button)

        

    def _on_submit(self):
        """Handles submit button click."""
        if hasattr(self.parent_widget, 'create_session'):
            self.parent_widget.create_session()

    def get_session_date(self) -> date:
        return self.session_date_field.date().toPyDate()

    def get_file_path(self) -> str:
        return self.current_file_path  # absolute path

    def get_diff_angle_file_path(self) -> str:
        return self.current_diff_angle_path  # absolute path

    def get_therapist_file_path(self) -> str:
        return self.current_therapist_input_path  # absolute path

    def use_alternate_algo(self) -> bool:
        return self.algo_choice_tickbox.isChecked()

    def file_dialog(self):
        # Configure and open up a file browsing dialog:
        dialog = QFileDialog(self.parent_widget)
        dialog.setDirectory(QDir.current())
        dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        dialog.setNameFilter("Video files (*.mp4)")

        if dialog.exec():
            file_path = dialog.selectedFiles()[0]  # take first of a list
            if file_path:
                # Update current file path and UI:
                self.current_file_path = file_path
                self.file_label.setText(
                    QFileInfo(file_path).fileName()
                )
        else:
            pass  # fail, do nothing

    def diff_angle_file_dialog(self):
        # Configure and open up a file browsing dialog:
        dialog = QFileDialog(self.parent_widget)
        dialog.setDirectory(QDir.current())
        dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        dialog.setNameFilter("Video files (*.mp4)")

        if dialog.exec():
            file_path = dialog.selectedFiles()[0]  # take first of a list
            if file_path:
                # Update current file path and UI:
                self.current_diff_angle_path = file_path
                self.diff_angle_file_label.setText(
                    QFileInfo(file_path).fileName()
                )
        else:
            pass  # fail, do nothing

    def therapist_file_dialog(self):
        # Configure and open up a file browsing dialog:
        dialog = QFileDialog(self.parent_widget)
        dialog.setDirectory(QDir.current())
        dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        dialog.setNameFilters(
            {"Video files (*.mp4)", "Audio files (*.wav, *.mp3)"}
        )

        if dialog.exec():
            file_path = dialog.selectedFiles()[0]  # take first of a list
            if file_path:
                # Update current file path and UI:
                self.current_therapist_input_path = file_path
                self.therapist_file_label.setText(
                    QFileInfo(file_path).fileName()
                )
        else:
            pass  # fail, do nothing

    def validate_fields(self) -> Tuple[bool, List[str]]:
        """
        Validates form fields based on selected metrics.
        Returns a tuple containing a bool value signifying whether inputs are
        valid, and a list of error messages.
        """
        valid = True
        error_messages = []
        
        # Check requirements based on selected metrics
        for metric in self.selected_metrics:
            if metric == 'body_language':
                if not self.current_file_path:
                    valid = False
                    error_messages.append('Body Language analysis requires a session recording (video).')
                    
            elif metric == 'eye_contact':
                if not self.current_file_path:
                    valid = False
                    error_messages.append('Eye Contact analysis requires a session recording (video).')
                if not self.current_diff_angle_path:
                    valid = False
                    error_messages.append('Eye Contact analysis requires a recording from another angle (video).')
                    
            elif metric == 'speech':
                if not self.current_file_path:
                    valid = False
                    error_messages.append('Speech analysis requires a session recording (video).')
                if not self.current_therapist_input_path:
                    valid = False
                    error_messages.append('Speech analysis requires therapist voice input (audio/video).')
        
        # If no metrics selected (shouldn't happen), require at least one file
        if not self.selected_metrics:
            if not any([self.current_file_path, self.current_diff_angle_path, self.current_therapist_input_path]):
                valid = False
                error_messages.append('Please provide at least one recording file.')

        return (valid, error_messages)

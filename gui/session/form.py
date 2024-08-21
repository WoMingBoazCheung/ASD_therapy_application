"""
File containing the class for the form widget for creating / editing a session.
"""

from datetime import date
from PyQt6.QtWidgets import (
    QFormLayout, QDateEdit, QPushButton, QHBoxLayout, QLabel,
    QFileDialog, QCheckBox,
)
from PyQt6.QtCore import QDir, QFileInfo


class SessionFormLayout(QFormLayout):
    """
    Form layout for a session.
    Currently only supports input of 1 therapist input file, subject to
    expansion later.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_widget = parent  # for use in defining modals

        self.session_date_field = QDateEdit()
        self.session_date_field.setDisplayFormat('yyyy-MM-dd')

        # Variables for the absolute file paths of the input files:
        # (currently only supports ONE input file of each type)
        self.current_file_path = ''
        self.current_diff_angle_path = ''  # camera from different angle
        self.current_therapist_input_path = ''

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

        browse_layout = QHBoxLayout()
        browse_layout.addWidget(self.browse_button)
        browse_layout.addWidget(self.file_label)

        diff_angle_browse_layout = QHBoxLayout()
        diff_angle_browse_layout.addWidget(self.diff_angle_browse_button)
        diff_angle_browse_layout.addWidget(self.diff_angle_file_label)

        therapist_browse_layout = QHBoxLayout()
        therapist_browse_layout.addWidget(self.therapist_input_browse_button)
        therapist_browse_layout.addWidget(self.therapist_file_label)

        self.addRow("Session Date:", self.session_date_field)
        self.addRow("Session Recording:", browse_layout)
        self.addRow("Recording from Another Angle:", diff_angle_browse_layout)
        self.addRow("Therapist Voice Input:", therapist_browse_layout)
        self.addRow(
            "Use Alternative Video Processing Algorithm:",
            self.algo_choice_tickbox
        )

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

    def validate_fields(self) -> (bool, [str]):
        """
        Validates form fields.
        Returns a tuple containing a bool value signifying whether inputs are
        valid, and a list of error messages.
        """
        valid = True
        error_messages = []

        if not len(self.current_file_path) > 0:
            valid = False
            error_messages.append("Please provide a valid video recording.")

        if not len(self.current_diff_angle_path) > 0:
            valid = False
            error_messages.append(
                "Please provide a video recording from a different angle."
            )

        if not len(self.current_therapist_input_path) > 0:
            valid = False
            error_messages.append(
                (
                    "Please provide a therapist input file, "
                    "as this is required for the algorithm."
                )
            )

        return (valid, error_messages)

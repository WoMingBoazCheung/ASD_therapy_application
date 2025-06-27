"""
File containing the metric selection dialog for the first stage of creating a new session.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QCheckBox, QLabel, 
    QPushButton, QMessageBox, QGroupBox
)
from PyQt6.QtCore import Qt
from typing import List


class MetricSelectionDialog(QDialog):
    """
    Dialog for selecting which metrics to analyze in the therapy session.
    This is the first stage of the two-stage form for creating a new session.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Select Metrics to Analyze')
        self.setModal(True)
        
        # Store selected metrics
        self.selected_metrics = []
        
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Title and instructions
        title_label = QLabel("Select the metrics you want to analyze for this session:")
        title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title_label)
        
        # Create group box for metrics
        metrics_group = QGroupBox("Available Metrics")
        metrics_layout = QVBoxLayout()
        
        # Body Language checkbox with description
        self.body_language_cb = QCheckBox("Body Language Analysis")
        body_language_desc = QLabel("   • Analyzes patient body movements and gestures")
        body_language_desc.setStyleSheet("color: gray; font-size: 11px;")
        body_language_req = QLabel("   • Requires: Session recording (video)")
        body_language_req.setStyleSheet("color: #666; font-size: 10px; font-style: italic;")
        
        # Eye Contact checkbox with description
        self.eye_contact_cb = QCheckBox("Eye Contact Analysis")
        eye_contact_desc = QLabel("   • Measures mutual and joint attention spans")
        eye_contact_desc.setStyleSheet("color: gray; font-size: 11px;")
        eye_contact_req = QLabel("   • Requires: Session recording + Recording from different angle (two videos)")
        eye_contact_req.setStyleSheet("color: #666; font-size: 10px; font-style: italic;")
        eye_contact_note = QLabel("   • Note: Alternative video processing algorithm available")
        eye_contact_note.setStyleSheet("color: #666; font-size: 10px; font-style: italic;")
        
        # Speech checkbox with description
        self.speech_cb = QCheckBox("Speech Analysis")
        speech_desc = QLabel("   • Analyzes language complexity, response latency, and frequency")
        speech_desc.setStyleSheet("color: gray; font-size: 11px;")
        speech_req = QLabel("   • Requires: Therapist voice input + Session recording")
        speech_req.setStyleSheet("color: #666; font-size: 10px; font-style: italic;")
        
        # Add all elements to metrics layout
        metrics_layout.addWidget(self.body_language_cb)
        metrics_layout.addWidget(body_language_desc)
        metrics_layout.addWidget(body_language_req)
        metrics_layout.addSpacing(10)
        
        metrics_layout.addWidget(self.eye_contact_cb)
        metrics_layout.addWidget(eye_contact_desc)
        metrics_layout.addWidget(eye_contact_req)
        metrics_layout.addWidget(eye_contact_note)
        metrics_layout.addSpacing(10)
        
        metrics_layout.addWidget(self.speech_cb)
        metrics_layout.addWidget(speech_desc)
        metrics_layout.addWidget(speech_req)
        
        metrics_group.setLayout(metrics_layout)
        layout.addWidget(metrics_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        
        self.next_button = QPushButton("Next")
        self.next_button.clicked.connect(self.validate_and_accept)
        self.next_button.setDefault(True)
        
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.next_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
        # Set minimum size
        self.setMinimumSize(500, 400)
        
    def validate_and_accept(self):
        """Validate that at least one metric is selected before proceeding."""
        selected = []
        
        if self.body_language_cb.isChecked():
            selected.append('body_language')
            
        if self.eye_contact_cb.isChecked():
            selected.append('eye_contact')
            
        if self.speech_cb.isChecked():
            selected.append('speech')
            
        if not selected:
            QMessageBox.warning(
                self,
                'No Metrics Selected',
                'Please select at least one metric to analyze.',
                QMessageBox.StandardButton.Ok
            )
            return
            
        self.selected_metrics = selected
        self.accept()
        
    def get_selected_metrics(self) -> List[str]:
        """Return the list of selected metrics."""
        return self.selected_metrics

"""
File containing classes for the window that allows for viewing the result of
one single session.
"""

from PyQt6.QtWidgets import QWidget, QLabel, QGridLayout
from PyQt6.QtCore import Qt

from model.patient import Patient
from model.session import Session
from gui.session.graph import AudioTimelineFigure

L_ALIGNMENT_FLAG = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter


class SessionViewWindow(QWidget):
    """
    Free floating window for viewing data of a single session.
    """

    def __init__(self, patient: Patient, session: Session):
        super().__init__()

        # Data to display:
        self.patient = patient
        self.session = session

        self.setMinimumWidth(400)
        self.setWindowTitle(
            f"Session on {self.session.session_date} for {self.patient.alias}"
        )

        # Session Date Row:
        session_date_label = QLabel("Session Date: ")
        session_date_label.setAlignment(L_ALIGNMENT_FLAG)
        session_date = QLabel(f"{self.session.session_date}")

        # Session Duration Row:
        session_duration_label = QLabel("Session Duration: ")
        session_duration_label.setAlignment(L_ALIGNMENT_FLAG)
        session_duration = QLabel(f"{self.session.duration}")

        # Response Frequency Row:
        response_frequency_label = QLabel(
            "Verbal Response Frequency (times): "
        )
        response_frequency_label.setAlignment(L_ALIGNMENT_FLAG)
        response_frequency = QLabel(f"{self.session.response_frequency}")

        # Response Rate Row:
        response_rate_label = QLabel("Verbal Response Rate (times/hour): ")
        response_rate_label.setAlignment(L_ALIGNMENT_FLAG)
        response_rate = QLabel(f"{round(self.session.response_rate, 2)}")

        # Response Duration Row:
        response_duration_label = QLabel("Verbal Response Duration (sec): ")
        response_duration_label.setAlignment(L_ALIGNMENT_FLAG)
        response_duration = QLabel(
            f"{round(self.session.response_duration, 2)}"
        )

        # Response Duration Per Hour Row:
        response_duration_ph_label = QLabel(
            "Verbal Response Duration Per Hour (sec/hour): "
        )
        response_duration_ph_label.setAlignment(L_ALIGNMENT_FLAG)
        response_duration_ph = QLabel(
            f"{round(self.session.response_duration_per_hour, 2)}"
        )

        # Language Complexity Row:
        language_complexity_label = QLabel("Language Complexity: ")
        language_complexity_label.setAlignment(L_ALIGNMENT_FLAG)
        language_complexity = QLabel(f"{self.session.language_complexity}")

        # Mean Response Latency Row:
        mean_response_latency_label = QLabel(
            "Mean Verbal Response Latency (ms): "
        )
        mean_response_latency_label.setAlignment(L_ALIGNMENT_FLAG)
        mean_rl = self.session.get_mean_response_latency()
        mean_response_latency = QLabel(
            f"{round(mean_rl, 4)}" if mean_rl else 'N/A'
        )

        # Median Response Latency Row:
        median_response_latency_label = QLabel(
            "Median Verbal Response Latency (ms): "
        )
        median_response_latency_label.setAlignment(L_ALIGNMENT_FLAG)
        median_rl = self.session.get_median_response_latency()
        median_response_latency = QLabel(
            f"{round(median_rl, 4)}" if median_rl else 'N/A'
        )

        # Mutual Attention Span Row:
        mutual_attention_span_label = QLabel("Mutual Attention Span (sec): ")
        mutual_attention_span_label.setAlignment(L_ALIGNMENT_FLAG)
        mutual_attention_span = QLabel(
            f"{round(self.session.mutual_attention_span, 2)}"
        )

        # Mutual Attention Rate Row:
        mutual_attention_rate_label = QLabel(
            "Mutual Attention Rate (sec/hour): "
        )
        mutual_attention_rate_label.setAlignment(L_ALIGNMENT_FLAG)
        mutual_attention_rate = QLabel(
            f"{round(self.session.mutual_attention_rate, 2)}"
        )

        # Joint Attention Span Row:
        joint_attention_span_label = QLabel("Joint Attention Span (sec): ")
        joint_attention_span_label.setAlignment(L_ALIGNMENT_FLAG)
        joint_attention_span = QLabel(
            f"{round(self.session.joint_attention_span, 2)}"
        )

        # Joint Attention Rate Row:
        joint_attention_rate_label = QLabel(
            "Joint Attention Rate (sec/hour): "
        )
        joint_attention_rate_label.setAlignment(L_ALIGNMENT_FLAG)
        joint_attention_rate = QLabel(
            f"{round(self.session.joint_attention_rate, 2)}"
        )

        # Verbal Timeline Visualization Graph:
        verbal_timeline_graph = AudioTimelineFigure(
            self.session.audio_preprocessing_data
        )

        # Constructing the layout:
        layout = QGridLayout()

        layout.addWidget(session_date_label, 0, 0)
        layout.addWidget(session_date, 0, 1)

        layout.addWidget(session_duration_label, 1, 0)
        layout.addWidget(session_duration, 1, 1)

        layout.setRowMinimumHeight(2, 20)  # big spacing

        layout.addWidget(response_frequency_label, 3, 0)
        layout.addWidget(response_frequency, 3, 1)

        layout.addWidget(response_rate_label, 4, 0)
        layout.addWidget(response_rate, 4, 1)

        layout.setRowMinimumHeight(5, 10)  # small spacing

        layout.addWidget(response_duration_label, 6, 0)
        layout.addWidget(response_duration, 6, 1)

        layout.addWidget(response_duration_ph_label, 7, 0)
        layout.addWidget(response_duration_ph, 7, 1)

        layout.setRowMinimumHeight(8, 10)

        layout.addWidget(language_complexity_label, 9, 0)
        layout.addWidget(language_complexity, 9, 1)

        layout.setRowMinimumHeight(10, 10)

        layout.addWidget(mean_response_latency_label, 11, 0)
        layout.addWidget(mean_response_latency, 11, 1)

        layout.addWidget(median_response_latency_label, 12, 0)
        layout.addWidget(median_response_latency, 12, 1)

        layout.setRowMinimumHeight(13, 20)

        layout.addWidget(mutual_attention_span_label, 14, 0)
        layout.addWidget(mutual_attention_span, 14, 1)

        layout.addWidget(mutual_attention_rate_label, 15, 0)
        layout.addWidget(mutual_attention_rate, 15, 1)

        layout.addWidget(joint_attention_span_label, 16, 0)
        layout.addWidget(joint_attention_span, 16, 1)

        layout.addWidget(joint_attention_rate_label, 17, 0)
        layout.addWidget(joint_attention_rate, 17, 1)

        layout.setRowMinimumHeight(18, 20)

        layout.addWidget(verbal_timeline_graph, 19, 0, 1, 2)

        self.setLayout(layout)

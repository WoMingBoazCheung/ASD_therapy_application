"""
File containing classes for the window that allows for viewing the result of
one single session.
"""

from PyQt6.QtWidgets import QWidget, QLabel, QGridLayout
from PyQt6.QtCore import Qt

from model.patient import Patient
from model.session import Session
from gui.session.graph import AudioTimelineFigure
from gui.renderer.pose_renderder import PoseRenderer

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
        response_frequency = QLabel(f"{self.session.language_metrics.response_frequency if self.session.language_metrics else 'N/A'}")

        # Response Rate Row:
        response_rate_label = QLabel("Verbal Response Rate (times/hour): ")
        response_rate_label.setAlignment(L_ALIGNMENT_FLAG)
        response_rate = QLabel(f"{round(self.session.language_metrics.response_rate, 2) if self.session.language_metrics else 'N/A'}")

        # Response Duration Row:
        response_duration_label = QLabel("Verbal Response Duration (sec): ")
        response_duration_label.setAlignment(L_ALIGNMENT_FLAG)
        response_duration = QLabel(
            f"{round(self.session.language_metrics.response_duration, 2) if self.session.language_metrics else 'N/A'}"
        )

        # Response Duration Per Hour Row:
        response_duration_ph_label = QLabel(
            "Verbal Response Duration Per Hour (sec/hour): "
        )
        response_duration_ph_label.setAlignment(L_ALIGNMENT_FLAG)
        response_duration_ph = QLabel(
            f"{round(self.session.language_metrics.response_duration_per_hour, 2) if self.session.language_metrics else 'N/A'}"
        )

        # Language Complexity Row:
        language_complexity_label = QLabel("Language Complexity: ")
        language_complexity_label.setAlignment(L_ALIGNMENT_FLAG)
        language_complexity = QLabel(f"{self.session.language_metrics.language_complexity if self.session.language_metrics else 'N/A'}")

        # Mean Response Latency Row:
        mean_response_latency_label = QLabel(
            "Mean Verbal Response Latency (ms): "
        )
        mean_response_latency_label.setAlignment(L_ALIGNMENT_FLAG)
        mean_rl = self.session.language_metrics.get_mean_response_latency() if self.session.language_metrics else None
        mean_response_latency = QLabel(
            f"{round(mean_rl, 4)}" if mean_rl is not None else 'N/A'
        )

        # Median Response Latency Row:
        median_response_latency_label = QLabel(
            "Median Verbal Response Latency (ms): "
        )
        median_response_latency_label.setAlignment(L_ALIGNMENT_FLAG)
        median_rl = self.session.language_metrics.get_median_response_latency() if self.session.language_metrics else None
        median_response_latency = QLabel(
            f"{round(median_rl, 4)}" if median_rl is not None else 'N/A'
        )

        # Behavioral Metrics Section
        if self.session.behavioral_metrics:
            mutual_attention_span_label = QLabel("Mutual Attention Span (sec): ")
            mutual_attention_span_label.setAlignment(L_ALIGNMENT_FLAG)
            mutual_attention_span = QLabel(
                f"{round(self.session.behavioral_metrics.mutual_attention_span, 2)}"
            )

            mutual_attention_rate_label = QLabel(
                "Mutual Attention Rate (sec/hour): "
            )
            mutual_attention_rate_label.setAlignment(L_ALIGNMENT_FLAG)
            mutual_attention_rate = QLabel(
                f"{round(self.session.behavioral_metrics.mutual_attention_rate, 2)}"
            )

            joint_attention_span_label = QLabel("Joint Attention Span (sec): ")
            joint_attention_span_label.setAlignment(L_ALIGNMENT_FLAG)
            joint_attention_span = QLabel(
                f"{round(self.session.behavioral_metrics.joint_attention_span, 2)}"
            )

            joint_attention_rate_label = QLabel(
                "Joint Attention Rate (sec/hour): "
            )
            joint_attention_rate_label.setAlignment(L_ALIGNMENT_FLAG)
            joint_attention_rate = QLabel(
                f"{round(self.session.behavioral_metrics.joint_attention_rate, 2)}"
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

        row = 2
        if self.session.language_metrics:
            layout.setRowMinimumHeight(row, 20)  # big spacing
            row += 1
            layout.addWidget(response_frequency_label, row, 0)
            layout.addWidget(response_frequency, row, 1)
            row += 1

            layout.addWidget(response_rate_label, row, 0)
            layout.addWidget(response_rate, row, 1)
            row += 1

            layout.setRowMinimumHeight(row, 10)  # small spacing
            row += 1

            layout.addWidget(response_duration_label, row, 0)
            layout.addWidget(response_duration, row, 1)
            row += 1

            layout.addWidget(response_duration_ph_label, row, 0)
            layout.addWidget(response_duration_ph, row, 1)
            row += 1

            layout.setRowMinimumHeight(row, 10)
            row += 1

            layout.addWidget(language_complexity_label, row, 0)
            layout.addWidget(language_complexity, row, 1)
            row += 1

            layout.setRowMinimumHeight(row, 10)
            row += 1

            layout.addWidget(mean_response_latency_label, row, 0)
            layout.addWidget(mean_response_latency, row, 1)
            row += 1

            layout.addWidget(median_response_latency_label, row, 0)
            layout.addWidget(median_response_latency, row, 1)
            row += 1

        layout.setRowMinimumHeight(row, 20)
        row += 1

        if self.session.behavioral_metrics:
            layout.setRowMinimumHeight(row, 20)
            row += 1
            layout.addWidget(mutual_attention_span_label, row, 0)
            layout.addWidget(mutual_attention_span, row, 1)
            row += 1

            layout.addWidget(mutual_attention_rate_label, row, 0)
            layout.addWidget(mutual_attention_rate, row, 1)
            row += 1

            layout.addWidget(joint_attention_span_label, row, 0)
            layout.addWidget(joint_attention_span, row, 1)
            row += 1

            layout.addWidget(joint_attention_rate_label, row, 0)
            layout.addWidget(joint_attention_rate, row, 1)
            row += 1

        layout.setRowMinimumHeight(row, 20)
        row += 1

        if self.session.movement_metrics or self.session.repetitive_behavior_metrics or self.session.gesture_metrics:
            body_language_label = QLabel("<b>Body Language Metrics</b>")
            layout.addWidget(body_language_label, row, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
            row += 1

        if self.session.movement_metrics:
            mean_angular_velocity_label = QLabel("Mean Angular Velocity (deg/s): ")
            mean_angular_velocity_label.setAlignment(L_ALIGNMENT_FLAG)
            mean_angular_velocity = QLabel(f"{round(self.session.movement_metrics.mean_angular_velocity, 2)}")
            layout.addWidget(mean_angular_velocity_label, row, 0)
            layout.addWidget(mean_angular_velocity, row, 1)
            row += 1

            movement_smoothness_label = QLabel("Movement Smoothness (log jerk): ")
            movement_smoothness_label.setAlignment(L_ALIGNMENT_FLAG)
            movement_smoothness = QLabel(f"{round(self.session.movement_metrics.log_dimensionless_jerk, 2)}")
            layout.addWidget(movement_smoothness_label, row, 0)
            layout.addWidget(movement_smoothness, row, 1)
            row += 1
            layout.setRowMinimumHeight(row, 10)
            row+=1


        if self.session.repetitive_behavior_metrics:
            total_stimming_events_label = QLabel("Total Stimming Events: ")
            total_stimming_events_label.setAlignment(L_ALIGNMENT_FLAG)
            total_stimming_events = QLabel(f"{self.session.repetitive_behavior_metrics.total_stimming_events}")
            layout.addWidget(total_stimming_events_label, row, 0)
            layout.addWidget(total_stimming_events, row, 1)
            row += 1

            total_stimming_duration_label = QLabel("Total Stimming Duration (s): ")
            total_stimming_duration_label.setAlignment(L_ALIGNMENT_FLAG)
            total_stimming_duration = QLabel(f"{round(self.session.repetitive_behavior_metrics.total_stimming_duration, 2)}")
            layout.addWidget(total_stimming_duration_label, row, 0)
            layout.addWidget(total_stimming_duration, row, 1)
            row += 1
            layout.setRowMinimumHeight(row, 10)
            row+=1

        if self.session.gesture_metrics:
            pointing_event_count_label = QLabel("Pointing Events: ")
            pointing_event_count_label.setAlignment(L_ALIGNMENT_FLAG)
            pointing_event_count = QLabel(f"{self.session.gesture_metrics.pointing_event_count}")
            layout.addWidget(pointing_event_count_label, row, 0)
            layout.addWidget(pointing_event_count, row, 1)
            row += 1

            wave_count_label = QLabel("Wave Count: ")
            wave_count_label.setAlignment(L_ALIGNMENT_FLAG)
            wave_count = QLabel(f"{self.session.gesture_metrics.wave_count}")
            layout.addWidget(wave_count_label, row, 0)
            layout.addWidget(wave_count, row, 1)
            row += 1

            total_head_gestures_label = QLabel("Total Head Gestures: ")
            total_head_gestures_label.setAlignment(L_ALIGNMENT_FLAG)
            total_head_gestures = QLabel(f"{self.session.gesture_metrics.total_head_gestures}")
            layout.addWidget(total_head_gestures_label, row, 0)
            layout.addWidget(total_head_gestures, row, 1)
            row += 1

            hand_raise_count_label = QLabel("Hand Raise Count: ")
            hand_raise_count_label.setAlignment(L_ALIGNMENT_FLAG)
            hand_raise_count = QLabel(f"{self.session.gesture_metrics.hand_raise_count}")
            layout.addWidget(hand_raise_count_label, row, 0)
            layout.addWidget(hand_raise_count, row, 1)
            row += 1

        if self.session.autism_characteristic_score:
            autism_characteristic_score_label = QLabel("Autism Characteristic Score: ")
            autism_characteristic_score_label.setAlignment(L_ALIGNMENT_FLAG)
            autism_characteristic_score = QLabel(f"{round(self.session.autism_characteristic_score.score, 2)}")
            layout.addWidget(autism_characteristic_score_label, row, 0)
            layout.addWidget(autism_characteristic_score, row, 1)
            row += 1

        layout.setRowMinimumHeight(row, 20)
        row += 1

        if self.session.language_metrics:
            layout.addWidget(verbal_timeline_graph, row, 0, 1, 2)

        if self.session.session_df is not None:
            pose_renderer = PoseRenderer(self.session.session_df)
            layout.addWidget(pose_renderer, row, 0, 1, 2)
            row += 1

        self.setLayout(layout)

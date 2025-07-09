"""
File containing the dataclass for recording a therapy session.
"""

from dataclasses import dataclass
from datetime import date, timedelta
import statistics
from typing import Optional

from metric_collection.language.preprocessing import PResults
from model.metrics import GestureMetrics, MovementMetrics, RepetitiveBehaviorMetrics


@dataclass
class Session:
    """
    Dataclass for recording data from one therapy session, for ONE patient
    (for now).
    """
    # Metadata:
    session_date: date
    duration: timedelta

    # Audio Preprocessing Raw Data: (needed for visualization)
    audio_preprocessing_data: PResults

    # Audio (Language) Results:
    language_complexity: int  # aka number of unique words spoken

    response_latencies: list[int]  # all response latencies (ms) in a list

    response_frequency: int  # aka number of total words spoken
    response_rate: float  # response frequency per hour

    response_duration: float  # aka total speaking time (sec) of patient
    response_duration_per_hour: float

    # Visual (Behavioral) Results:
    mutual_attention_span: float  # (sec)
    mutual_attention_rate: float  # mutual attention span per hour

    joint_attention_span: float  # (sec)
    joint_attention_rate: float  # joint attention span per hour

    # Body Language Results:
    movement_metrics: Optional[MovementMetrics]
    repetitive_behavior_metrics: Optional[RepetitiveBehaviorMetrics]
    gesture_metrics: Optional[GestureMetrics]

    def get_mean_response_latency(self):
        if len(self.response_latencies) == 0:
            return None

        return statistics.mean(self.response_latencies)  # (ms)

    def get_median_response_latency(self):
        if len(self.response_latencies) == 0:
            return None

        return statistics.median(self.response_latencies)  # (ms)

"""
File containing the dataclass for recording a therapy session.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional

from metric_collection.language.preprocessing import PResults
from model.metrics import GestureMetrics, LanguageMetrics, MovementMetrics, RepetitiveBehaviorMetrics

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

    # Language Metrics:
    language_metrics: Optional[LanguageMetrics] = field(default=None)

    # Behavioral Metrics:
    behavioral_metrics: Optional[BehavioralMetrics] = field(default=None)

    # Body Language Results:
    movement_metrics: Optional[MovementMetrics] = field(default=None)
    repetitive_behavior_metrics: Optional[RepetitiveBehaviorMetrics] = field(default=None)
    gesture_metrics: Optional[GestureMetrics] = field(default=None)

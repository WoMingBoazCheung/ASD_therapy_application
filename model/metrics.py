from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import statistics

@dataclass
class BaseMetrics:
    """Base class for all metric measurements"""
    session_id: str
    participant_id: str
    duration_seconds: float

@dataclass
class LanguageMetrics(BaseMetrics):
    """Metrics related to language and speech patterns."""
    language_complexity: int
    response_latencies: List[int]
    response_frequency: int
    response_rate: float
    response_duration: float
    response_duration_per_hour: float

    def get_mean_response_latency(self) -> Optional[float]:
        """Calculate the mean response latency."""
        if not self.response_latencies:
            return None
        return statistics.mean(self.response_latencies)

    def get_median_response_latency(self) -> Optional[float]:
        """Calculate the median response latency."""
        if not self.response_latencies:
            return None
        return statistics.median(self.response_latencies)

@dataclass
class BehavioralMetrics(BaseMetrics):
    """Metrics related to social and interactive behaviors."""
    mutual_attention_span: float
    mutual_attention_rate: float
    joint_attention_span: float
    joint_attention_rate: float

@dataclass
class MovementMetrics(BaseMetrics):
    # Joint Angular Velocity - Speed of joint rotation (degrees/second)
    joint_angular_velocities: dict[str, float]  # joint_name -> velocity
    mean_angular_velocity: float
    max_angular_velocity: float
    
    # Joint Angular Acceleration - Rate of change in joint velocity
    joint_angular_accelerations: dict[str, float]  # joint_name -> acceleration
    mean_angular_acceleration: float
    max_angular_acceleration: float
    
    # Movement Smoothness - Jerk metrics to quantify fluidity of motion
    log_dimensionless_jerk: float  # Higher values indicate less smooth motion
    mean_jerk: float
    peak_jerk: float
    jerk_variance: float

@dataclass
class RepetitiveBehaviorMetrics(BaseMetrics):
    # Stimming Pattern Count - Frequency of specific repetitive movements
    stimming_pattern_counts: dict[str, int]  # pattern_type -> count
    total_stimming_events: int
    unique_stimming_patterns: int
    
    # Stimming Duration - Time spent in repetitive behavior episodes
    stimming_episode_durations: List[float]  # seconds for each episode
    total_stimming_duration: float
    mean_episode_duration: float
    longest_episode_duration: float
    
    # Inter-movement Interval - Time between repetitive movements
    inter_movement_intervals: List[float]  # seconds between movements
    mean_inter_movement_interval: float
    inter_movement_interval_variance: float

@dataclass
class InteractiveBehaviorMetrics(BaseMetrics):
    # Approach/Withdrawal Events - Count of movements toward/away from therapist
    approach_events: int
    withdrawal_events: int
    approach_withdrawal_ratio: float
    
    # Personal Space Violations - Time spent within defined proximity boundaries
    personal_space_violations: int
    time_in_personal_space: float  # seconds
    personal_space_violation_rate: float  # violations per minute
    
    # Turn-Taking Compliance - Response time to therapist's gestural cues
    therapist_cue_timestamps: List[datetime]
    response_timestamps: List[Optional[datetime]]  # None if no response
    response_times: List[float]  # seconds, only for responded cues
    mean_response_time: float
    response_rate: float  # percentage of cues that received responses
    missed_cues: int

@dataclass
class GestureMetrics(BaseMetrics):
    # Pointing Events - Count and duration of pointing gestures
    pointing_event_count: int
    pointing_durations: List[float]  # seconds for each pointing gesture
    total_pointing_duration: float
    mean_pointing_duration: float
    
    # Wave Detection Count - Frequency of waving gestures
    wave_count: int
    wave_timestamps: List[datetime]
    waves_per_minute: float
    
    # Head Nod/Shake Count - Non-verbal yes/no responses
    head_nod_count: int
    head_shake_count: int
    total_head_gestures: int
    nod_to_shake_ratio: float
    
    # Hand Raise Events - Attempts to gain attention
    hand_raise_count: int
    hand_raise_durations: List[float]  # seconds for each hand raise
    mean_hand_raise_duration: float
    attention_seeking_rate: float  # hand raises per minute

@dataclass
class AutismCharacteristicMetrics(BaseMetrics):
    """Metrics related to autism characteristics."""
    score: float

@dataclass
class ComprehensiveAutismMetrics:
    movement: MovementMetrics
    repetitive_behavior: RepetitiveBehaviorMetrics
    interactive_behavior: InteractiveBehaviorMetrics
    gestures: GestureMetrics
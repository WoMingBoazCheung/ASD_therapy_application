import numpy as np
from dataclasses import dataclass

@dataclass
class SessionPoseMetrics:
    """Data structure to hold pose estimation metrics for a session"""
    session_duration: float

    # Movement metrics
    joint_angular_velocity: np.ndarray  # degrees/second for each joint
    joint_angular_acceleration: np.ndarray  # degrees/second^2 for each joint
    movement_jerk: np.ndarray  # log dimensionless jerk values
    
    # Repetitive behavior metrics
    stimming_pattern_count: int
    stimming_duration: float  # total time in seconds
    inter_movement_intervals: np.ndarray  # time between repetitive movements
    
    # Interactive behavior metrics
    approach_events: int
    withdrawal_events: int
    personal_space_violations: float  # time spent in proximity (seconds)
    turn_taking_response_times: np.ndarray  # response times to therapist cues
    
    # Gesture metrics
    pointing_events: int
    pointing_duration: float
    wave_count: int
    head_nod_count: int
    head_shake_count: int
    hand_raise_events: int
    
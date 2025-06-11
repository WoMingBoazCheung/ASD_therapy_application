import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from metric_collection.body_language.utils import compute_base_metrics_attributes, compute_joint_angles, prepare_person_data
from model.metrics import RepetitiveBehaviorMetrics


def detect_repetitive_patterns(data: np.ndarray, timestamps: np.ndarray, 
                               min_cycle_duration: float = 0.2, threshold: float = 10.0) -> List[Tuple[float, float]]:
    """Detect episodes of repetitive behavior based on oscillations in data."""
    if len(data) < 2 or len(timestamps) < 2:
        return []
    
    # Compute differences to detect changes (proxy for velocity)
    diffs = np.diff(data)
    
    # Identify zero crossings or significant changes indicating a cycle
    zero_crossings = np.where(np.diff(np.sign(diffs)))[0]
    episodes = []
    current_start = None
    last_crossing_time = timestamps[0]
    
    for idx in zero_crossings:
        if idx + 1 < len(timestamps):
            cycle_duration = timestamps[idx + 1] - last_crossing_time
            cycle_amplitude = np.abs(diffs[idx]) if idx < len(diffs) else 0
            if cycle_duration >= min_cycle_duration and cycle_amplitude >= threshold:
                if current_start is None:
                    current_start = last_crossing_time
            else:
                if current_start is not None:
                    episodes.append((current_start, last_crossing_time))
                    current_start = None
            last_crossing_time = timestamps[idx + 1]
    
    if current_start is not None and last_crossing_time - current_start >= min_cycle_duration:
        episodes.append((current_start, last_crossing_time))
    
    return episodes


def compute_repetitive_metrics(angles: Dict[str, List[float]], timestamps: np.ndarray) -> Dict[str, any]:
    """Compute repetitive behavior metrics for specified joints."""
    stimming_pattern_counts = {}
    stimming_episodes = {}
    
    # Focus on upper body joints for typical stimming behaviors (e.g., hand flapping)
    target_joints = ['RElbow', 'LElbow', 'RWrist', 'LWrist']
    
    for joint in target_joints:
        if joint in angles:
            data = np.array(angles[joint])
            episodes = detect_repetitive_patterns(data, timestamps, min_cycle_duration=0.2, threshold=10.0)
            stimming_pattern_counts[joint] = len(episodes)
            stimming_episodes[joint] = episodes
    
    # Aggregate metrics
    total_stimming_events = sum(stimming_pattern_counts.values())
    unique_stimming_patterns = sum(1 for count in stimming_pattern_counts.values() if count > 0)
    
    # Compute episode durations
    stimming_episode_durations = []
    for joint_episodes in stimming_episodes.values():
        for start, end in joint_episodes:
            stimming_episode_durations.append(end - start)
    
    total_stimming_duration = sum(stimming_episode_durations) if stimming_episode_durations else 0.0
    mean_episode_duration = np.mean(stimming_episode_durations) if stimming_episode_durations else 0.0
    longest_episode_duration = max(stimming_episode_durations) if stimming_episode_durations else 0.0
    
    # Compute inter-movement intervals
    inter_movement_intervals = []
    all_episode_times = []
    for joint_episodes in stimming_episodes.values():
        for start, _ in joint_episodes:
            all_episode_times.append(start)
    
    if len(all_episode_times) > 1:
        all_episode_times.sort()
        inter_movement_intervals = np.diff(all_episode_times).tolist()
    
    mean_inter_movement_interval = np.mean(inter_movement_intervals) if inter_movement_intervals else 0.0
    inter_movement_interval_variance = np.var(inter_movement_intervals) if inter_movement_intervals else 0.0
    
    return {
        'stimming_pattern_counts': stimming_pattern_counts,
        'total_stimming_events': total_stimming_events,
        'unique_stimming_patterns': unique_stimming_patterns,
        'stimming_episode_durations': stimming_episode_durations,
        'total_stimming_duration': total_stimming_duration,
        'mean_episode_duration': mean_episode_duration,
        'longest_episode_duration': longest_episode_duration,
        'inter_movement_intervals': inter_movement_intervals,
        'mean_inter_movement_interval': mean_inter_movement_interval,
        'inter_movement_interval_variance': inter_movement_interval_variance
    }


def calculate_repetitive_behavior_metrics(df: pd.DataFrame, person_id: int, session_id: str) -> RepetitiveBehaviorMetrics:
    """Calculate repetitive behavior metrics for a specific person in a session."""
    # Prepare data
    person_df = prepare_person_data(df, person_id, session_id)
    timestamps = person_df['timestamp'].values
    
    # Compute base metrics attributes
    base_attrs = compute_base_metrics_attributes(person_df, person_id, session_id)
    
    # Define joints for angle calculation (focus on upper body for stimming)
    joints = {
        'RElbow': ('RShoulder', 'RElbow', 'RWrist'),
        'LElbow': ('LShoulder', 'LElbow', 'LWrist'),
        'RShoulder': ('Neck', 'RShoulder', 'RElbow'),
        'LShoulder': ('Neck', 'LShoulder', 'LElbow')
    }
    
    # Compute joint angles over time
    angles = compute_joint_angles(person_df, joints)
    
    # Compute repetitive behavior metrics
    metrics = compute_repetitive_metrics(angles, timestamps)
    
    return RepetitiveBehaviorMetrics(
        session_id=base_attrs['session_id'],
        participant_id=base_attrs['participant_id'],
        duration_seconds=base_attrs['duration_seconds'],
        stimming_pattern_counts=metrics['stimming_pattern_counts'],
        total_stimming_events=metrics['total_stimming_events'],
        unique_stimming_patterns=metrics['unique_stimming_patterns'],
        stimming_episode_durations=metrics['stimming_episode_durations'],
        total_stimming_duration=metrics['total_stimming_duration'],
        mean_episode_duration=metrics['mean_episode_duration'],
        longest_episode_duration=metrics['longest_episode_duration'],
        inter_movement_intervals=metrics['inter_movement_intervals'],
        mean_inter_movement_interval=metrics['mean_inter_movement_interval'],
        inter_movement_interval_variance=metrics['inter_movement_interval_variance']
    )
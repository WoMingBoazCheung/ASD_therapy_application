import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any
from metric_collection.body_language.utils import compute_base_metrics_attributes, compute_joint_angles, prepare_person_data
from model.metrics import GestureMetrics


def detect_gesture_episodes(data: np.ndarray, timestamps: np.ndarray, 
                            min_duration: float = 0.2, threshold: float = 10.0) -> List[Tuple[float, float]]:
    """Detect episodes of a gesture based on significant changes or conditions in data."""
    if len(data) < 2 or len(timestamps) < 2:
        return []
    
    # Identify where the condition is met (e.g., angle or position exceeds threshold)
    condition_met = data > threshold if threshold > 0 else data < threshold
    condition_changes = np.diff(condition_met.astype(int))
    start_indices = np.where(condition_changes == 1)[0]
    end_indices = np.where(condition_changes == -1)[0]
    
    # Handle edge cases where gesture starts or ends at boundaries
    if condition_met[0]:
        start_indices = np.insert(start_indices, 0, 0)
    if condition_met[-1]:
        end_indices = np.append(end_indices, len(data) - 1)
    
    episodes = []
    for start_idx, end_idx in zip(start_indices, end_indices):
        if start_idx + 1 < len(timestamps) and end_idx < len(timestamps):
            duration = timestamps[end_idx] - timestamps[start_idx]
            if duration >= min_duration:
                episodes.append((timestamps[start_idx], timestamps[end_idx]))
    
    return episodes


def detect_oscillatory_episodes(data: np.ndarray, timestamps: np.ndarray, 
                                min_cycle_duration: float = 0.2, amplitude_threshold: float = 5.0) -> List[Tuple[float, float]]:
    """Detect episodes of oscillatory behavior (e.g., waving or head shaking) based on zero crossings or peaks."""
    if len(data) < 2 or len(timestamps) < 2:
        return []
    
    diffs = np.diff(data)
    zero_crossings = np.where(np.diff(np.sign(diffs)))[0]
    episodes = []
    current_start = None
    last_crossing_time = timestamps[0]
    
    for idx in zero_crossings:
        if idx + 1 < len(timestamps):
            cycle_duration = timestamps[idx + 1] - last_crossing_time
            cycle_amplitude = np.abs(diffs[idx]) if idx < len(diffs) else 0
            if cycle_duration >= min_cycle_duration and cycle_amplitude >= amplitude_threshold:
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


def compute_pointing_metrics(angles: Dict[str, List[float]], timestamps: np.ndarray) -> Dict[str, Any]:
    """Compute metrics for pointing gestures based on arm angles."""
    pointing_pattern_counts = {}
    pointing_episodes = {}
    
    target_joints = ['RElbow', 'LElbow']
    for joint in target_joints:
        if joint in angles:
            data = np.array(angles[joint])
            episodes = detect_gesture_episodes(data, timestamps, min_duration=0.2, threshold=160.0)
            pointing_pattern_counts[joint] = len(episodes)
            pointing_episodes[joint] = episodes
    
    total_pointing_events = sum(pointing_pattern_counts.values())
    pointing_episode_durations = []
    for joint_episodes in pointing_episodes.values():
        for start, end in joint_episodes:
            pointing_episode_durations.append(end - start)
    
    total_pointing_duration = sum(pointing_episode_durations) if pointing_episode_durations else 0.0
    mean_pointing_duration = np.mean(pointing_episode_durations) if pointing_episode_durations else 0.0
    
    return {
        'pointing_event_count': total_pointing_events,
        'pointing_durations': pointing_episode_durations,
        'total_pointing_duration': total_pointing_duration,
        'mean_pointing_duration': mean_pointing_duration
    }


def compute_wave_metrics(positions: Dict[str, List[float]], timestamps: np.ndarray) -> Dict[str, Any]:
    """Compute metrics for waving gestures based on wrist positions."""
    wave_pattern_counts = {}
    wave_episodes = {}
    
    target_joints = ['RWrist_x', 'LWrist_x']
    for joint in target_joints:
        if joint in positions:
            data = np.array(positions[joint])
            episodes = detect_oscillatory_episodes(data, timestamps, min_cycle_duration=0.2, amplitude_threshold=5.0)
            wave_pattern_counts[joint] = len(episodes)
            wave_episodes[joint] = episodes
    
    total_wave_events = sum(wave_pattern_counts.values())
    wave_timestamps = []
    for joint_episodes in wave_episodes.values():
        for start, _ in joint_episodes:
            wave_timestamps.append(start)
    
    return {
        'wave_count': total_wave_events,
        'wave_timestamps': wave_timestamps
    }


def compute_head_gesture_metrics(positions: Dict[str, List[float]], timestamps: np.ndarray) -> Dict[str, Any]:
    """Compute metrics for head nodding and shaking based on nose position."""
    head_nod_episodes = detect_oscillatory_episodes(
        np.array(positions.get('Nose_y', [])), timestamps, min_cycle_duration=0.2, amplitude_threshold=3.0
    )
    head_shake_episodes = detect_oscillatory_episodes(
        np.array(positions.get('Nose_x', [])), timestamps, min_cycle_duration=0.2, amplitude_threshold=3.0
    )
    
    head_nod_count = len(head_nod_episodes)
    head_shake_count = len(head_shake_episodes)
    
    return {
        'head_nod_count': head_nod_count,
        'head_shake_count': head_shake_count
    }


def compute_hand_raise_metrics(positions: Dict[str, List[float]], timestamps: np.ndarray) -> Dict[str, Any]:
    """Compute metrics for hand raising based on wrist and nose positions."""
    hand_raise_episodes_r = []
    hand_raise_episodes_l = []
    
    if 'RWrist_y' in positions and 'Nose_y' in positions:
        r_diff = np.array(positions['Nose_y']) - np.array(positions['RWrist_y'])
        hand_raise_episodes_r = detect_gesture_episodes(r_diff, timestamps, min_duration=0.2, threshold=0.0)
    if 'LWrist_y' in positions and 'Nose_y' in positions:
        l_diff = np.array(positions['Nose_y']) - np.array(positions['LWrist_y'])
        hand_raise_episodes_l = detect_gesture_episodes(l_diff, timestamps, min_duration=0.2, threshold=0.0)
    
    total_hand_raise_events = len(hand_raise_episodes_r) + len(hand_raise_episodes_l)
    hand_raise_durations = []
    for start, end in hand_raise_episodes_r + hand_raise_episodes_l:
        hand_raise_durations.append(end - start)
    
    mean_hand_raise_duration = np.mean(hand_raise_durations) if hand_raise_durations else 0.0
    
    return {
        'hand_raise_count': total_hand_raise_events,
        'hand_raise_durations': hand_raise_durations,
        'mean_hand_raise_duration': mean_hand_raise_duration
    }

def compute_positions(df: pd.DataFrame, keypoints: List[str]) -> Dict[str, List[float]]:
    """Extract positions over time for specified keypoints."""
    positions = {}
    for kp in keypoints:
        for coord in ['x', 'y']:
            key = f'{kp}_{coord}'
            positions[key] = df[f'{kp}_{coord}'].values.tolist()
    return positions


def find_gesture_metrics(df: pd.DataFrame, person_id: int, session_id: str) -> GestureMetrics:
    """Find gesture metrics for a specific person in a session."""
    # Prepare data for the specific person and session
    person_df = prepare_person_data(df, person_id, session_id)
    timestamps = person_df['timestamp'].values
    
    # Compute base metrics attributes
    base_attrs = compute_base_metrics_attributes(person_df, person_id, session_id)
    total_time_minutes = base_attrs['duration_seconds'] / 60.0 if base_attrs['duration_seconds'] > 0 else 0.0
    
    # Define joints for angle calculations (for pointing)
    joints = {
        'RElbow': ('RShoulder', 'RElbow', 'RWrist'),
        'LElbow': ('LShoulder', 'LElbow', 'LWrist')
    }
    
    # Define keypoints for position tracking (for waving, head gestures, hand raising)
    keypoints = ['Nose', 'RWrist', 'LWrist']
    
    # Compute joint angles and positions over time
    angles = compute_joint_angles(person_df, joints)
    positions = compute_positions(person_df, keypoints)
    
    # Compute metrics for each gesture type
    pointing_metrics = compute_pointing_metrics(angles, timestamps)
    wave_metrics = compute_wave_metrics(positions, timestamps)
    head_metrics = compute_head_gesture_metrics(positions, timestamps)
    hand_raise_metrics = compute_hand_raise_metrics(positions, timestamps)
    
    # Return GestureMetrics object with computed values
    return GestureMetrics(
        session_id=base_attrs['session_id'],
        participant_id=base_attrs['participant_id'],
        duration_seconds=base_attrs['duration_seconds'],
        pointing_event_count=pointing_metrics['pointing_event_count'],
        pointing_durations=pointing_metrics['pointing_durations'],
        total_pointing_duration=pointing_metrics['total_pointing_duration'],
        mean_pointing_duration=pointing_metrics['mean_pointing_duration'],
        wave_count=wave_metrics['wave_count'],
        wave_timestamps=wave_metrics['wave_timestamps'],
        waves_per_minute=wave_metrics['wave_count'] / total_time_minutes if total_time_minutes > 0 else 0.0,
        head_nod_count=head_metrics['head_nod_count'],
        head_shake_count=head_metrics['head_shake_count'],
        total_head_gestures=head_metrics['head_nod_count'] + head_metrics['head_shake_count'],
        nod_to_shake_ratio=(head_metrics['head_nod_count'] / head_metrics['head_shake_count']
                            if head_metrics['head_shake_count'] > 0 else 0.0),
        hand_raise_count=hand_raise_metrics['hand_raise_count'],
        hand_raise_durations=hand_raise_metrics['hand_raise_durations'],
        mean_hand_raise_duration=hand_raise_metrics['mean_hand_raise_duration'],
        attention_seeking_rate=(hand_raise_metrics['hand_raise_count'] / total_time_minutes
                                if total_time_minutes > 0 else 0.0)
    )
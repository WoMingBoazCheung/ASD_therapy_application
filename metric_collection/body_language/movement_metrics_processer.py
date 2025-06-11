import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from model.metrics import MovementMetrics
from metric_collection.body_language.utils import compute_joint_angles, prepare_person_data


def compute_derivative(values: np.ndarray, time_diffs: np.ndarray) -> np.ndarray:
    """Compute derivative of values with respect to time."""
    if len(values) < 2 or len(time_diffs) == 0:
        return np.array([])
    value_diffs = np.diff(values)
    return np.divide(value_diffs, time_diffs, out=np.zeros_like(value_diffs), where=time_diffs != 0)


def compute_stats(values_dict: Dict[str, float]) -> Tuple[float, float]:
    """Compute mean and max from dictionary values."""
    values = list(values_dict.values())
    if not values:
        return 0.0, 0.0
    return float(np.mean(values)), float(np.max(values))


def compute_angular_velocities(angles: Dict[str, List[float]], timestamps: np.ndarray) -> Dict[str, float]:
    """Compute mean angular velocity for each joint."""
    time_diffs = np.diff(timestamps)
    velocities = {}
    for joint, angle_values in angles.items():
        vel = compute_derivative(np.array(angle_values), time_diffs)
        velocities[joint] = float(np.mean(np.abs(vel))) if len(vel) > 0 else 0.0
    return velocities


def compute_angular_accelerations(angles: Dict[str, List[float]], timestamps: np.ndarray) -> Dict[str, float]:
    """Compute mean angular acceleration for each joint."""
    time_diffs = np.diff(timestamps)
    accelerations = {}
    for joint, angle_values in angles.items():
        vel = compute_derivative(np.array(angle_values), time_diffs)
        if len(vel) > 1 and len(time_diffs) > 1:
            accel = compute_derivative(vel, time_diffs[:-1])
            accelerations[joint] = float(np.mean(np.abs(accel))) if len(accel) > 0 else 0.0
        else:
            accelerations[joint] = 0.0
    return accelerations


def compute_position_derivatives(df: pd.DataFrame, keypoint: str) -> Dict[str, np.ndarray]:
    """Compute velocity, acceleration, and jerk for a specific keypoint."""
    positions_x = df[f'{keypoint}_x'].values
    positions_y = df[f'{keypoint}_y'].values
    timestamps = df['timestamp'].values
    time_diffs = np.diff(timestamps)
    
    vel_x = compute_derivative(positions_x, time_diffs)
    vel_y = compute_derivative(positions_y, time_diffs)
    acc_x = compute_derivative(vel_x, time_diffs[:-1]) if len(vel_x) > 1 else np.array([])
    acc_y = compute_derivative(vel_y, time_diffs[:-1]) if len(vel_y) > 1 else np.array([])
    jerk_x = compute_derivative(acc_x, time_diffs[:-2]) if len(acc_x) > 1 else np.array([])
    jerk_y = compute_derivative(acc_y, time_diffs[:-2]) if len(acc_y) > 1 else np.array([])
    
    return {
        'velocity_x': vel_x, 'velocity_y': vel_y,
        'acceleration_x': acc_x, 'acceleration_y': acc_y,
        'jerk_x': jerk_x, 'jerk_y': jerk_y
    }


def compute_jerk_metrics(derivatives: Dict[str, np.ndarray]) -> Dict[str, float]:
    """Compute jerk-related metrics (mean, peak, variance)."""
    jerk_x = derivatives['jerk_x']
    jerk_y = derivatives['jerk_y']
    if len(jerk_x) == 0 or len(jerk_y) == 0:
        return {'mean_jerk': 0.0, 'peak_jerk': 0.0, 'jerk_variance': 0.0}
    jerk_magnitude = np.sqrt(jerk_x**2 + jerk_y**2)
    return {
        'mean_jerk': float(np.mean(jerk_magnitude)),
        'peak_jerk': float(np.max(jerk_magnitude)),
        'jerk_variance': float(np.var(jerk_magnitude))
    }


def compute_log_dimensionless_jerk(derivatives: Dict[str, np.ndarray], duration: float, mean_jerk: float) -> float:
    """Compute log dimensionless jerk for smoothness assessment."""
    vel_x = derivatives['velocity_x']
    vel_y = derivatives['velocity_y']
    if len(vel_x) == 0 or len(vel_y) == 0 or duration <= 0 or mean_jerk <= 0:
        return 0.0
    velocity_magnitude = np.sqrt(vel_x**2 + vel_y**2)
    peak_velocity = np.max(velocity_magnitude) if len(velocity_magnitude) > 0 else 1.0
    if peak_velocity <= 0:
        return 0.0
    dimensionless_jerk = mean_jerk * (duration**3) / (peak_velocity**2)
    return float(np.log(dimensionless_jerk)) if dimensionless_jerk > 0 else 0.0


def compute_base_metrics_attributes(df: pd.DataFrame, person_id: int, session_id: str) -> Dict[str, any]:
    """Compute attributes for BaseMetrics (timestamp, duration, etc.)."""
    timestamps = df['timestamp'].values
    first_timestamp = timestamps[0] if len(timestamps) > 0 else 0.0
    duration = (timestamps[-1] - timestamps[0]) if len(timestamps) > 1 else 0.0
    return {
        'session_id': session_id,
        'participant_id': str(person_id),  # Assuming person_id maps to participant_id
        'duration_seconds': float(duration)
    }


def calculate_movement_metrics(df: pd.DataFrame, person_id: int, session_id: str) -> MovementMetrics:
    """Calculate all movement metrics for a specific person in a session."""
    # Prepare data
    person_df = prepare_person_data(df, person_id, session_id)
    timestamps = person_df['timestamp'].values
    
    # Compute base metrics attributes
    base_attrs = compute_base_metrics_attributes(person_df, person_id, session_id)
    
    # Define joints and corresponding keypoints
    joints = {
        'RElbow': ('RShoulder', 'RElbow', 'RWrist'),
        'LElbow': ('LShoulder', 'LElbow', 'LWrist'),
        'RKnee': ('RHip', 'RKnee', 'RAnkle'),
        'LKnee': ('LHip', 'LKnee', 'LAnkle'),
        'RShoulder': ('Neck', 'RShoulder', 'RElbow'),
        'LShoulder': ('Neck', 'LShoulder', 'LElbow'),
        'RHip': ('MidHip', 'RHip', 'RKnee'),
        'LHip': ('MidHip', 'LHip', 'LKnee')
    }
    
    # Compute joint angles over time
    angles = compute_joint_angles(person_df, joints)
    
    # Compute angular velocities and accelerations
    joint_angular_velocities = compute_angular_velocities(angles, timestamps)
    joint_angular_accelerations = compute_angular_accelerations(angles, timestamps)
    
    # Compute aggregate stats for angular metrics
    mean_angular_velocity, max_angular_velocity = compute_stats(joint_angular_velocities)
    mean_angular_acceleration, max_angular_acceleration = compute_stats(joint_angular_accelerations)
    
    # Compute jerk metrics using a representative keypoint (Nose)
    keypoint_for_jerk = 'Nose'
    derivatives = compute_position_derivatives(person_df, keypoint_for_jerk)
    jerk_metrics = compute_jerk_metrics(derivatives)
    
    # Compute log dimensionless jerk
    duration = base_attrs['duration_seconds']
    log_dimensionless_jerk = compute_log_dimensionless_jerk(derivatives, duration, jerk_metrics['mean_jerk'])
    
    return MovementMetrics(
        session_id=base_attrs['session_id'],
        participant_id=base_attrs['participant_id'],
        duration_seconds=base_attrs['duration_seconds'],
        joint_angular_velocities=joint_angular_velocities,
        mean_angular_velocity=mean_angular_velocity,
        max_angular_velocity=max_angular_velocity,
        joint_angular_accelerations=joint_angular_accelerations,
        mean_angular_acceleration=mean_angular_acceleration,
        max_angular_acceleration=max_angular_acceleration,
        log_dimensionless_jerk=log_dimensionless_jerk,
        mean_jerk=jerk_metrics['mean_jerk'],
        peak_jerk=jerk_metrics['peak_jerk'],
        jerk_variance=jerk_metrics['jerk_variance']
    )

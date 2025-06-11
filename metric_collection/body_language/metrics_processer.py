import numpy as np
import pandas as pd
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

# Base class for metrics
@dataclass
class BaseMetrics:
    """Base class for all metric measurements"""
    timestamp: datetime
    session_id: str
    participant_id: str
    duration_seconds: float


# Movement metrics class inheriting from BaseMetrics
@dataclass
class MovementMetrics(BaseMetrics):
    # Joint Angular Velocity - Speed of joint rotation (degrees/second)
    joint_angular_velocities: Dict[str, float]  # joint_name -> velocity
    mean_angular_velocity: float
    max_angular_velocity: float
    
    # Joint Angular Acceleration - Rate of change in joint velocity
    joint_angular_accelerations: Dict[str, float]  # joint_name -> acceleration
    mean_angular_acceleration: float
    max_angular_acceleration: float
    
    # Movement Smoothness - Jerk metrics to quantify fluidity of motion
    log_dimensionless_jerk: float  # Higher values indicate less smooth motion
    mean_jerk: float
    peak_jerk: float
    jerk_variance: float


# Helper function to compute angle between three points (in degrees)
def compute_angle(p1: Tuple[float, float], p2: Tuple[float, float], p3: Tuple[float, float]) -> float:
    """Compute angle at p2 using points p1-p2-p3."""
    vec1 = np.array([p1[0] - p2[0], p1[1] - p2[1]])
    vec2 = np.array([p3[0] - p2[0], p3[1] - p2[1]])
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    cos_angle = np.clip(dot_product / (norm1 * norm2), -1.0, 1.0)
    angle = np.arccos(cos_angle)
    return np.degrees(angle)


# Helper function to check if keypoints are valid
def are_keypoints_valid(row: pd.Series, keypoints: Tuple[str, str, str]) -> bool:
    """Check if all keypoints for a joint are valid."""
    return all(row[f'{kp}_valid'] for kp in keypoints)


# Helper function to extract keypoint positions
def get_keypoint_positions(row: pd.Series, keypoint: str) -> Optional[Tuple[float, float]]:
    """Extract keypoint position if valid."""
    if row[f'{keypoint}_valid']:
        return (row[f'{keypoint}_x'], row[f'{keypoint}_y'])
    return None


# Helper function to compute joint angle for a single frame
def compute_joint_angle(row: pd.Series, joint_keypoints: Tuple[str, str, str]) -> float:
    """Compute angle for a specific joint in a frame."""
    if not are_keypoints_valid(row, joint_keypoints):
        return 0.0
    p1_name, p2_name, p3_name = joint_keypoints
    p1 = get_keypoint_positions(row, p1_name)
    p2 = get_keypoint_positions(row, p2_name)
    p3 = get_keypoint_positions(row, p3_name)
    if p1 and p2 and p3:
        return compute_angle(p1, p2, p3)
    return 0.0


# Helper function to compute angles across all frames for multiple joints
def compute_joint_angles(df: pd.DataFrame, joints: Dict[str, Tuple[str, str, str]]) -> Dict[str, List[float]]:
    """Compute angles for all joints across all frames."""
    angles = {joint: [] for joint in joints}
    for _, row in df.iterrows():
        for joint, keypoints in joints.items():
            angle = compute_joint_angle(row, keypoints)
            angles[joint].append(angle)
    return angles


# Helper function to compute derivative (velocity, acceleration, etc.)
def compute_derivative(values: np.ndarray, time_diffs: np.ndarray) -> np.ndarray:
    """Compute derivative of values with respect to time."""
    if len(values) < 2 or len(time_diffs) == 0:
        return np.array([])
    value_diffs = np.diff(values)
    return np.divide(value_diffs, time_diffs, out=np.zeros_like(value_diffs), where=time_diffs != 0)


# Helper function to compute mean and max statistics from dictionary values
def compute_stats(values_dict: Dict[str, float]) -> Tuple[float, float]:
    """Compute mean and max from dictionary values."""
    values = list(values_dict.values())
    if not values:
        return 0.0, 0.0
    return float(np.mean(values)), float(np.max(values))


# Helper function to compute angular velocities for all joints
def compute_angular_velocities(angles: Dict[str, List[float]], timestamps: np.ndarray) -> Dict[str, float]:
    """Compute mean angular velocity for each joint."""
    time_diffs = np.diff(timestamps)
    velocities = {}
    for joint, angle_values in angles.items():
        vel = compute_derivative(np.array(angle_values), time_diffs)
        velocities[joint] = float(np.mean(np.abs(vel))) if len(vel) > 0 else 0.0
    return velocities


# Helper function to compute angular accelerations for all joints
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


# Helper function to compute position derivatives (velocity, acceleration, jerk) for a keypoint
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


# Helper function to compute jerk metrics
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


# Helper function to compute log dimensionless jerk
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


# Helper function to prepare and validate data
def prepare_person_data(df: pd.DataFrame, person_id: int, session_id: str) -> pd.DataFrame:
    """Filter and sort data for a specific person and session, with validation."""
    person_df = df[(df['person_id'] == person_id) & (df['session_id'] == session_id)].sort_values('timestamp')
    if len(person_df) < 2:
        raise ValueError("Not enough frames to compute movement metrics (need at least 2 frames).")
    return person_df


# Helper function to compute base metrics attributes
def compute_base_metrics_attributes(df: pd.DataFrame, person_id: int, session_id: str) -> Dict[str, any]:
    """Compute attributes for BaseMetrics (timestamp, duration, etc.)."""
    timestamps = df['timestamp'].values
    first_timestamp = timestamps[0] if len(timestamps) > 0 else 0.0
    # Convert float timestamp to datetime (assuming it's seconds since a reference point)
    # Using a base date (e.g., Unix epoch or a custom base) plus seconds
    base_date = datetime(1970, 1, 1)  # Placeholder base date (Unix epoch)
    computed_timestamp = base_date + timedelta(seconds=first_timestamp)
    duration = (timestamps[-1] - timestamps[0]) if len(timestamps) > 1 else 0.0
    return {
        'timestamp': computed_timestamp,
        'session_id': session_id,
        'participant_id': str(person_id),  # Assuming person_id maps to participant_id
        'duration_seconds': float(duration)
    }


# Main function to calculate MovementMetrics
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
        timestamp=base_attrs['timestamp'],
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

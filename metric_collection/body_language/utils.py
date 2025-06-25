import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional

KEYPOINT_NAMES = [
        'Nose', 'Neck', 'RShoulder', 'RElbow', 'RWrist',
        'LShoulder', 'LElbow', 'LWrist', 'MidHip', 'RHip',
        'RKnee', 'RAnkle', 'LHip', 'LKnee', 'LAnkle',
        'REye', 'LEye', 'REar', 'LEar', 'LBigToe',
        'LSmallToe', 'LHeel', 'RBigToe', 'RSmallToe', 'RHeel'
    ]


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
    duration = (timestamps[-1] - timestamps[0]) if len(timestamps) > 1 else 0.0
    return {
        'timestamp': float(first_timestamp),  # Seconds since video start
        'session_id': session_id,
        'participant_id': str(person_id),  # Mapping person_id to participant_id as string
        'duration_seconds': float(duration)
    }
# Data loading and processing functions
from typing import List, Tuple
import numpy as np
import pandas as pd

from model.pose_metrics import PoseMetrics
from therapy_scorer.heuristic_scorer import ASDHeuristicScorer

def load_and_process_csv(csv_file_path: str) -> List[Tuple[str, PoseMetrics]]:
    """
    Load CSV data and convert to PoseMetrics format
    
    Args:
        csv_file_path: Path to the CSV file
        
    Returns:
        List of (session_id, PoseMetrics) tuples
    """
    df = pd.read_csv(csv_file_path)
    processed_sessions = []
    
    for _, row in df.iterrows():
        metrics = csv_row_to_pose_metrics(row)
        processed_sessions.append((row['session_id'], metrics))
    
    return processed_sessions

def csv_row_to_pose_metrics(row: pd.Series) -> PoseMetrics:
    """
    Convert a CSV row to PoseMetrics object
    
    Args:
        row: Pandas Series representing one row from the CSV
        
    Returns:
        PoseMetrics object
    """
    # Extract joint angular velocities (8 joints)
    velocity_columns = [
        'movement_metrics_joint_angular_velocities_RElbow',
        'movement_metrics_joint_angular_velocities_LElbow', 
        'movement_metrics_joint_angular_velocities_RKnee',
        'movement_metrics_joint_angular_velocities_LKnee',
        'movement_metrics_joint_angular_velocities_RShoulder',
        'movement_metrics_joint_angular_velocities_LShoulder',
        'movement_metrics_joint_angular_velocities_RHip',
        'movement_metrics_joint_angular_velocities_LHip'
    ]
    joint_velocities = np.array([row[col] for col in velocity_columns])
    
    # Extract joint angular accelerations (8 joints)
    acceleration_columns = [
        'movement_metrics_joint_angular_accelerations_RElbow',
        'movement_metrics_joint_angular_accelerations_LElbow',
        'movement_metrics_joint_angular_accelerations_RKnee', 
        'movement_metrics_joint_angular_accelerations_LKnee',
        'movement_metrics_joint_angular_accelerations_RShoulder',
        'movement_metrics_joint_angular_accelerations_LShoulder',
        'movement_metrics_joint_angular_accelerations_RHip',
        'movement_metrics_joint_angular_accelerations_LHip'
    ]
    joint_accelerations = np.array([row[col] for col in acceleration_columns])
    
    # Extract movement jerk metrics
    # Use the log_dimensionless_jerk as primary jerk measure, supplemented by mean and peak
    jerk_values = np.array([
        row['movement_metrics_log_dimensionless_jerk'],
        row['movement_metrics_mean_jerk'], 
        row['movement_metrics_peak_jerk']
    ])
    
    # Extract repetitive behavior metrics
    total_stimming_events = row['repetitive_behavior_metrics_total_stimming_events']
    total_stimming_duration = row['repetitive_behavior_metrics_total_stimming_duration']
    
    # Create inter-movement intervals array from available data
    # Use mean and variance to approximate the distribution
    mean_interval = row['repetitive_behavior_metrics_mean_inter_movement_interval']
    interval_variance = row['repetitive_behavior_metrics_inter_movement_interval_variance']
    interval_count = int(row['repetitive_behavior_metrics_inter_movement_intervals_count'])
    
    if interval_count > 0 and not np.isnan(mean_interval) and not np.isnan(interval_variance):
        # Generate approximate intervals using normal distribution
        std_dev = np.sqrt(interval_variance) if interval_variance > 0 else 0.1
        inter_movement_intervals = np.random.normal(mean_interval, std_dev, interval_count)
        inter_movement_intervals = np.maximum(inter_movement_intervals, 0.1)  # Ensure positive values
    else:
        inter_movement_intervals = np.array([])
    
    # Extract gesture metrics
    pointing_events = int(row['gesture_metrics_pointing_event_count'])
    pointing_duration = row['gesture_metrics_total_pointing_duration']
    wave_count = int(row['gesture_metrics_wave_count'])
    head_nod_count = int(row['gesture_metrics_head_nod_count'])
    head_shake_count = int(row['gesture_metrics_head_shake_count'])
    hand_raise_count = int(row['gesture_metrics_hand_raise_count'])
    
    # Extract interactive behavior metrics (these need to be derived or estimated)
    # Since direct approach/withdrawal events aren't in the CSV, we'll estimate from available data
    session_duration = row['movement_metrics_duration_seconds']
    
    # Estimate interactive behaviors based on gesture activity and movement patterns
    # This is a simplification - in real implementation, these would come from pose tracking
    total_gestures = pointing_events + wave_count + head_nod_count + head_shake_count + hand_raise_count
    
    # Simple heuristic: more gestures suggest more approach behaviors
    approach_events = max(1, int(total_gestures * 0.6))
    withdrawal_events = max(0, int(total_gestures * 0.4))
    
    # Estimate personal space violations based on gesture frequency
    gesture_rate = total_gestures / (session_duration / 60)  # gestures per minute
    personal_space_violations = min(session_duration * 0.3, gesture_rate * 2)  # rough estimate
    
    # Estimate turn-taking response times based on movement smoothness
    # Less smooth movements might correlate with slower responses
    mean_jerk = row['movement_metrics_mean_jerk']
    estimated_response_times = np.array([max(1.0, mean_jerk / 10000)])  # rough approximation
    
    return PoseMetrics(
        joint_angular_velocity=joint_velocities,
        joint_angular_acceleration=joint_accelerations,
        movement_jerk=jerk_values,
        stimming_pattern_count=total_stimming_events,
        stimming_duration=total_stimming_duration,
        inter_movement_intervals=inter_movement_intervals,
        approach_events=approach_events,
        withdrawal_events=withdrawal_events,
        personal_space_violations=personal_space_violations,
        turn_taking_response_times=estimated_response_times,
        pointing_events=pointing_events,
        pointing_duration=pointing_duration,
        wave_count=wave_count,
        head_nod_count=head_nod_count,
        head_shake_count=head_shake_count,
        hand_raise_events=hand_raise_count,
        session_duration=session_duration
    )

def process_csv_and_score(csv_file_path: str, age_months: int = 60) -> pd.DataFrame:
    """
    Process CSV file and calculate ASD scores for all sessions
    
    Args:
        csv_file_path: Path to the CSV file
        age_months: Child's age in months for normalization
        
    Returns:
        DataFrame with session IDs and their corresponding scores
    """
    # Load and process data
    sessions = load_and_process_csv(csv_file_path)
    
    # Initialize scorer
    scorer = ASDHeuristicScorer(age_months=age_months, use_age_normalization=True)
    
    # Score all sessions
    results = []
    for session_id, metrics in sessions:
        overall_score, breakdown = scorer.calculate_overall_score(metrics)
        
        result = {
            'session_id': session_id,
            'overall_score': overall_score,
            'movement_score': breakdown['category_scores']['movement'],
            'repetitive_score': breakdown['category_scores']['repetitive_behaviors'],
            'interactive_score': breakdown['category_scores']['interactive_behaviors'],
            'gesture_score': breakdown['category_scores']['gestures'],
            'age_factor': breakdown['age_factor']
        }
        results.append(result)
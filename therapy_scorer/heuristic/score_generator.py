import pandas as pd
import numpy as np
import re

from therapy_scorer.heuristic.scorer import ASDHeuristicScorer
from model.session_pose_metrics import SessionPoseMetrics

def parse_duration(duration_str):
    """Parses the duration string from the CSV file."""
    if not isinstance(duration_str, str):
        return 0.0
    
    time_match = re.match(r'(\d+) days (\d{2}):(\d{2}):(\d+(?:\.\d+)?)', duration_str)
    if time_match:
        days, hours, minutes, seconds = time_match.groups()
        total_seconds = (int(days) * 86400 + 
            int(hours) * 3600 + 
            int(minutes) * 60 + 
            float(seconds))
        return total_seconds
    
    return 0.0

def get_value(row, column_name, dtype=float, default=0.0):
    """Safely get and convert a value from a pandas Series."""
    val = row.get(column_name)
    if pd.isna(val):
        return default
    try:
        return dtype(val)
    except (ValueError, TypeError):
        return default

def heuristic_label_to_session_CSV(input_csv):
    """Main function to score sessions from a CSV file."""
    scorer = ASDHeuristicScorer()
    try:
        data = pd.read_csv(input_csv)
    except FileNotFoundError:
        print("Error: test.csv not found.")
        return

    print(f"Processing {len(data)} rows from test.csv...")

    score_list = []

    for index, row in data.iterrows():
        try:
            duration_in_seconds = parse_duration(row.get('duration', '0'))

            joint_velocities = [
                get_value(row, 'movement_metrics_joint_angular_velocities_RElbow'),
                get_value(row, 'movement_metrics_joint_angular_velocities_LElbow'),
                get_value(row, 'movement_metrics_joint_angular_velocities_RKnee'),
                get_value(row, 'movement_metrics_joint_angular_velocities_LKnee'),
                get_value(row, 'movement_metrics_joint_angular_velocities_RShoulder'),
                get_value(row, 'movement_metrics_joint_angular_velocities_LShoulder'),
                get_value(row, 'movement_metrics_joint_angular_velocities_RHip'),
                get_value(row, 'movement_metrics_joint_angular_velocities_LHip')
            ]
            
            joint_accelerations = [
                get_value(row, 'movement_metrics_joint_angular_accelerations_RElbow'),
                get_value(row, 'movement_metrics_joint_angular_accelerations_LElbow'),
                get_value(row, 'movement_metrics_joint_angular_accelerations_RKnee'),
                get_value(row, 'movement_metrics_joint_angular_accelerations_LKnee'),
                get_value(row, 'movement_metrics_joint_angular_accelerations_RShoulder'),
                get_value(row, 'movement_metrics_joint_angular_accelerations_LShoulder'),
                get_value(row, 'movement_metrics_joint_angular_accelerations_RHip'),
                get_value(row, 'movement_metrics_joint_angular_accelerations_LHip')
            ]
            

            pose_metrics = SessionPoseMetrics(
                session_duration=duration_in_seconds,
                joint_angular_velocity=np.array(joint_velocities, dtype=float),
                joint_angular_acceleration=np.array(joint_accelerations, dtype=float),
                movement_jerk=np.array([get_value(row, 'movement_metrics_log_dimensionless_jerk')], dtype=float),
                stimming_pattern_count=get_value(row, 'repetitive_behavior_metrics_total_stimming_events', dtype=int),
                stimming_duration=get_value(row, 'repetitive_behavior_metrics_total_stimming_duration'),
                inter_movement_intervals=np.array([get_value(row, 'repetitive_behavior_metrics_mean_inter_movement_interval')], dtype=float),
                approach_events=get_value(row, 'interactive_behavior_metrics_approach_count', dtype=int),
                withdrawal_events=get_value(row, 'interactive_behavior_metrics_withdrawal_count', dtype=int),
                personal_space_violations=get_value(row, 'interactive_behavior_metrics_personal_space_violation_duration'),
                turn_taking_response_times=np.array([get_value(row, 'interactive_behavior_metrics_mean_response_time')], dtype=float),
                pointing_events=get_value(row, 'gesture_metrics_pointing_event_count', dtype=int),
                pointing_duration=get_value(row, 'gesture_metrics_total_pointing_duration'),
                wave_count=get_value(row, 'gesture_metrics_wave_count', dtype=int),
                head_nod_count=get_value(row, 'gesture_metrics_head_nod_count', dtype=int),
                head_shake_count=get_value(row, 'gesture_metrics_head_shake_count', dtype=int),
                hand_raise_events=get_value(row, 'gesture_metrics_hand_raise_count', dtype=int)
            )
            
            overall_score, _ = scorer.calculate_overall_score(pose_metrics)
            score_list.append(overall_score)
            print(f"Score for session {row['session_id']}: {overall_score:.4f}")
        except Exception as e:
            print(f"Skipping row {index} due to an unexpected error: {e}")

    return score_list

if __name__ == '__main__':
    print(heuristic_label_to_session_CSV("/Users/boazcheung/asd_therapy_project/csv_output/test.csv"))
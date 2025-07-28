import numpy as np
from typing import Dict, Tuple


from model.session_pose_metrics import SessionPoseMetrics
import therapy_scorer.heuristic.constants as constants

class ASDHeuristicScorer:
    """
    Heuristic-based scoring system for autism assessment using pose estimation metrics.
    """
    def __init__(self):
        """
        Initialize the heuristic scorer with age-based normalization parameters
        

        Args:
            age_months: Chin ild's age in months for developmental normalization
            use_age_normalization: Whether to apply age-based adjustments
        """
        self.movement_weights = constants.MOVEMENT_WEIGHTS
        self.behavior_weights = constants.BEHAVIOR_WEIGHTS
            
    def score_movement_metrics(self, metrics: SessionPoseMetrics) -> Tuple[float, Dict[str, float]]:
        scores = {}
        
        velocity_mean = np.mean(metrics.joint_angular_velocity)
        velocity_score = min(1.0, velocity_mean / constants.VELOCITY_UPPER_THRESHOLD)
        scores['velocity'] = velocity_score
        
        accel_mean = np.mean(np.abs(metrics.joint_angular_acceleration))
        accel_score = min(1.0, accel_mean / constants.ACCELERATION_UPPER_THRESHOLD)
        scores['acceleration'] = accel_score
        
        jerk_mean = np.mean(metrics.movement_jerk)
        jerk_normalized = (jerk_mean + constants.JERK_NORMALIZATION_ADDEND) / constants.JERK_NORMALIZATION_DIVISOR
        smoothness_score = max(0, min(1.0, jerk_normalized))
        scores['smoothness'] = smoothness_score
        
        overall_score = (
            scores['velocity'] * self.movement_weights['velocity'] +
            scores['acceleration'] * self.movement_weights['acceleration'] +
            scores['smoothness'] * self.movement_weights['smoothness']
        )
        
        return overall_score, scores
    
    def score_repetitive_behaviors(self, metrics: SessionPoseMetrics) -> Tuple[float, Dict[str, float]]:
        scores = {}
        session_minutes = metrics.session_duration / 60.0
        
        stimming_rate = metrics.stimming_pattern_count / session_minutes
        stimming_count_score = min(1.0, stimming_rate / constants.STIMMING_RATE_THRESHOLD)
        scores['stimming_count'] = stimming_count_score
        
        stimming_percentage = metrics.stimming_duration / metrics.session_duration
        stimming_duration_score = min(1.0, stimming_percentage / constants.STIMMING_DURATION_THRESHOLD)
        scores['stimming_duration'] = stimming_duration_score
        
        if len(metrics.inter_movement_intervals) > 1:
            interval_cv = np.std(metrics.inter_movement_intervals) / np.mean(metrics.inter_movement_intervals)
            regularity_score = max(0, 1.0 - (interval_cv / constants.REGULARITY_SCORE_DIVISOR))
        else:
            regularity_score = 0.0
        scores['regularity'] = regularity_score
        
        overall_score = np.mean(list(scores.values()))
        
        return overall_score, scores
    
    def score_interactive_behaviors(self, metrics: SessionPoseMetrics) -> Tuple[float, Dict[str, float]]:
        scores = {}
        session_minutes = metrics.session_duration / 60.0
        
        total_interactive_events = metrics.approach_events + metrics.withdrawal_events
        if total_interactive_events > 0:
            withdrawal_ratio = metrics.withdrawal_events / total_interactive_events
            approach_withdraw_score = withdrawal_ratio
        else:
            approach_withdraw_score = constants.APPROACH_WITHDRAW_NEUTRAL_SCORE
        scores['approach_withdraw'] = approach_withdraw_score
        
        space_violation_percentage = metrics.personal_space_violations / metrics.session_duration
        if space_violation_percentage < constants.PERSONAL_SPACE_LITTLE_PROXIMITY_THRESHOLD:
            space_score = constants.PERSONAL_SPACE_LITTLE_PROXIMITY_SCORE
        elif space_violation_percentage > constants.PERSONAL_SPACE_EXCESSIVE_PROXIMITY_THRESHOLD:
            space_score = constants.PERSONAL_SPACE_EXCESSIVE_PROXIMITY_SCORE
        else:
            space_score = constants.PERSONAL_SPACE_TYPICAL_PROXIMITY_SCORE
        scores['personal_space'] = space_score
        
        if len(metrics.turn_taking_response_times) > 0:
            mean_response_time = np.mean(metrics.turn_taking_response_times)
            response_score = min(1.0, mean_response_time / constants.TURN_TAKING_RESPONSE_TIME_THRESHOLD)
        else:
            response_score = constants.TURN_TAKING_NEUTRAL_SCORE
        scores['turn_taking'] = response_score
        
        overall_score = np.mean(list(scores.values()))
        
        return overall_score, scores
    
    def score_gesture_metrics(self, metrics: SessionPoseMetrics) -> Tuple[float, Dict[str, float]]:
        scores = {}
        session_minutes = metrics.session_duration / 60.0
        
        pointing_rate = metrics.pointing_events / session_minutes
        pointing_score = max(0, 1.0 - (pointing_rate / constants.POINTING_RATE_THRESHOLD))
        scores['pointing'] = pointing_score
        
        wave_rate = metrics.wave_count / session_minutes
        wave_score = max(0, 1.0 - (wave_rate / constants.WAVE_RATE_THRESHOLD))
        scores['waving'] = wave_score
        
        total_head_gestures = metrics.head_nod_count + metrics.head_shake_count
        head_gesture_rate = total_head_gestures / session_minutes
        head_gesture_score = max(0, 1.0 - (head_gesture_rate / constants.HEAD_GESTURE_RATE_THRESHOLD))
        scores['head_gestures'] = head_gesture_score
        
        hand_raise_rate = metrics.hand_raise_events / session_minutes
        hand_raise_score = max(0, 1.0 - (hand_raise_rate / constants.HAND_RAISE_RATE_THRESHOLD))
        scores['hand_raises'] = hand_raise_score
        
        overall_score = np.mean(list(scores.values()))
        
        return overall_score, scores
    
    def calculate_overall_score(self, metrics: SessionPoseMetrics) -> Tuple[float, Dict[str, any]]:
        movement_score, movement_details = self.score_movement_metrics(metrics)
        repetitive_score, repetitive_details = self.score_repetitive_behaviors(metrics)
        interactive_score, interactive_details = self.score_interactive_behaviors(metrics)
        gesture_score, gesture_details = self.score_gesture_metrics(metrics)
        
        overall_score = (
            movement_score * self.behavior_weights['movement'] +
            repetitive_score * self.behavior_weights['repetitive'] +
            interactive_score * self.behavior_weights['interactive'] +
            gesture_score * self.behavior_weights['gestures']
        )
        
        detailed_breakdown = {
            'overall_score': overall_score,
            'category_scores': {
                'movement': movement_score,
                'repetitive_behaviors': repetitive_score,
                'interactive_behaviors': interactive_score,
                'gestures': gesture_score
            },
            'detailed_scores': {
                'movement': movement_details,
                'repetitive_behaviors': repetitive_details,
                'interactive_behaviors': interactive_details,
                'gestures': gesture_details
            }
        }
        
        return overall_score, detailed_breakdown
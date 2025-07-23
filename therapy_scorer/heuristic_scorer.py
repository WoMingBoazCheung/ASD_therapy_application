import numpy as np
from typing import Dict, Tuple

from model.pose_metrics import PoseMetrics

class ASDHeuristicScorer:
    """
    Heuristic-based scoring system for autism assessment using pose estimation metrics.
    """
    
    def __init__(self, age_months: int = 60, use_age_normalization: bool = True):
        """
        Initialize the heuristic scorer with age-based normalization parameters
        
        Args:
            age_months: Child's age in months for developmental normalization
            use_age_normalization: Whether to apply age-based adjustments
        """
        self.age_months = age_months
        self.use_age_normalization = use_age_normalization
        self.age_factor = self._calculate_age_factor()
        
        # Research-based thresholds and weights
        self.movement_weights = {
            'velocity': 0.3,
            'acceleration': 0.3,
            'smoothness': 0.4
        }
        
        self.behavior_weights = {
            'movement': 0.25,
            'repetitive': 0.30,
            'interactive': 0.25,
            'gestures': 0.20
        }
        
    def _calculate_age_factor(self) -> float:
        """Calculate age normalization factor based on typical motor development"""
        if not self.use_age_normalization:
            return 1.0
        
        # Normalize based on typical motor development curve (simplified model)
        # Younger children naturally have less smooth movements
        baseline_age = 60  # 5 years as baseline
        if self.age_months < 36:  # Under 3 years
            return 0.7  # Lower expectations for smoothness
        elif self.age_months < 60:  # 3-5 years
            return 0.8 + (self.age_months - 36) / 120  # Gradual increase
        else:  # 5+ years
            return 1.0
            
    def score_movement_metrics(self, metrics: PoseMetrics) -> Tuple[float, Dict[str, float]]:
        """
        Score movement-related metrics based on Cook et al. and Miller et al. findings
        
        Returns:
            Tuple of (overall_movement_score, detailed_scores)
        """
        scores = {}
        
        # Joint Angular Velocity Scoring (Cook et al. - higher velocity in autism)
        velocity_mean = np.mean(metrics.joint_angular_velocity)
        velocity_std = np.std(metrics.joint_angular_velocity)
        # Normalize to 0-1 scale, higher values indicate more ASD-like patterns
        velocity_score = min(1.0, velocity_mean / 180.0)  # 180 deg/s as upper threshold
        scores['velocity'] = velocity_score
        
        # Joint Angular Acceleration Scoring (Cook et al. - higher acceleration in autism)
        accel_mean = np.mean(np.abs(metrics.joint_angular_acceleration))
        accel_score = min(1.0, accel_mean / 360.0)  # 360 deg/s^2 as upper threshold
        scores['acceleration'] = accel_score
        
        # Movement Smoothness Scoring (Miller et al. - higher jerk in autism)
        jerk_mean = np.mean(metrics.movement_jerk)
        # Log dimensionless jerk typically ranges from -6 to 0, higher values = less smooth
        jerk_normalized = (jerk_mean + 6) / 6  # Normalize to 0-1
        smoothness_score = max(0, min(1.0, jerk_normalized))
        scores['smoothness'] = smoothness_score
        
        # Apply age normalization
        for key in scores:
            scores[key] *= self.age_factor
            
        # Calculate weighted overall movement score
        overall_score = (
            scores['velocity'] * self.movement_weights['velocity'] +
            scores['acceleration'] * self.movement_weights['acceleration'] +
            scores['smoothness'] * self.movement_weights['smoothness']
        )
        
        return overall_score, scores
    
    def score_repetitive_behaviors(self, metrics: PoseMetrics) -> Tuple[float, Dict[str, float]]:
        """
        Score repetitive behavior metrics
        """
        scores = {}
        session_minutes = metrics.session_duration / 60.0
        
        # Stimming Pattern Count (frequency per minute)
        stimming_rate = metrics.stimming_pattern_count / session_minutes
        # Typical threshold: >2 repetitive patterns per minute may indicate ASD
        stimming_count_score = min(1.0, stimming_rate / 5.0)  # Cap at 5 per minute
        scores['stimming_count'] = stimming_count_score
        
        # Stimming Duration (percentage of session time)
        stimming_percentage = metrics.stimming_duration / metrics.session_duration
        # >20% of session time in repetitive behaviors is concerning
        stimming_duration_score = min(1.0, stimming_percentage / 0.3)  # Cap at 30%
        scores['stimming_duration'] = stimming_duration_score
        
        # Inter-movement Interval Regularity
        if len(metrics.inter_movement_intervals) > 1:
            # Higher regularity (lower coefficient of variation) indicates stereotyped behavior
            interval_cv = np.std(metrics.inter_movement_intervals) / np.mean(metrics.inter_movement_intervals)
            # Lower CV = more regular = higher ASD indication
            regularity_score = max(0, 1.0 - (interval_cv / 2.0))  # Inverse relationship
        else:
            regularity_score = 0.0
        scores['regularity'] = regularity_score
        
        # Overall repetitive behavior score
        overall_score = np.mean(list(scores.values()))
        
        return overall_score, scores
    
    def score_interactive_behaviors(self, metrics: PoseMetrics) -> Tuple[float, Dict[str, float]]:
        """
        Score interactive behavior metrics based on Budman (2019) findings
        """
        scores = {}
        session_minutes = metrics.session_duration / 60.0
        
        # Approach/Withdrawal Ratio
        total_interactive_events = metrics.approach_events + metrics.withdrawal_events
        if total_interactive_events > 0:
            withdrawal_ratio = metrics.withdrawal_events / total_interactive_events
            # Higher withdrawal ratio indicates social avoidance
            approach_withdraw_score = withdrawal_ratio
        else:
            approach_withdraw_score = 0.5  # Neutral if no events
        scores['approach_withdraw'] = approach_withdraw_score
        
        # Personal Space Violations
        space_violation_percentage = metrics.personal_space_violations / metrics.session_duration
        # Unusual proximity patterns (either too much or too little) may indicate ASD
        if space_violation_percentage < 0.05:  # Very little proximity
            space_score = 0.7  # Moderate ASD indication
        elif space_violation_percentage > 0.4:  # Excessive proximity
            space_score = 0.8  # Higher ASD indication
        else:
            space_score = 0.2  # Typical proximity
        scores['personal_space'] = space_score
        
        # Turn-taking Response Times
        if len(metrics.turn_taking_response_times) > 0:
            mean_response_time = np.mean(metrics.turn_taking_response_times)
            # Longer response times may indicate processing differences
            response_score = min(1.0, mean_response_time / 5.0)  # 5 seconds as threshold
        else:
            response_score = 0.5  # Neutral if no data
        scores['turn_taking'] = response_score
        
        # Overall interactive behavior score
        overall_score = np.mean(list(scores.values()))
        
        return overall_score, scores
    
    def score_gesture_metrics(self, metrics: PoseMetrics) -> Tuple[float, Dict[str, float]]:
        """
        Score gesture-related metrics based on Wang et al. and typical developmental patterns
        """
        scores = {}
        session_minutes = metrics.session_duration / 60.0
        
        # Pointing Behavior (Wang et al. - reduced pointing in autism)
        pointing_rate = metrics.pointing_events / session_minutes
        # Typical children point frequently, reduced pointing indicates ASD
        pointing_score = max(0, 1.0 - (pointing_rate / 3.0))  # Inverse: less pointing = higher score
        scores['pointing'] = pointing_score
        
        # Wave Detection (social gestures)
        wave_rate = metrics.wave_count / session_minutes
        # Reduced social gestures in autism
        wave_score = max(0, 1.0 - (wave_rate / 2.0))  # Inverse relationship
        scores['waving'] = wave_score
        
        # Non-verbal Communication (head nods/shakes)
        total_head_gestures = metrics.head_nod_count + metrics.head_shake_count
        head_gesture_rate = total_head_gestures / session_minutes
        # Reduced non-verbal communication in autism
        head_gesture_score = max(0, 1.0 - (head_gesture_rate / 4.0))  # Inverse relationship
        scores['head_gestures'] = head_gesture_score
        
        # Attention-seeking (hand raises)
        hand_raise_rate = metrics.hand_raise_events / session_minutes
        # May be reduced in autism due to social communication differences
        hand_raise_score = max(0, 1.0 - (hand_raise_rate / 1.5))  # Inverse relationship
        scores['hand_raises'] = hand_raise_score
        
        # Overall gesture score
        overall_score = np.mean(list(scores.values()))
        
        return overall_score, scores
    
    def calculate_overall_score(self, metrics: PoseMetrics) -> Tuple[float, Dict[str, any]]:
        """
        Calculate the overall ASD indication score combining all metric categories
        
        Returns:
            Tuple of (overall_score, detailed_breakdown)
        """
        # Score each category
        movement_score, movement_details = self.score_movement_metrics(metrics)
        repetitive_score, repetitive_details = self.score_repetitive_behaviors(metrics)
        interactive_score, interactive_details = self.score_interactive_behaviors(metrics)
        gesture_score, gesture_details = self.score_gesture_metrics(metrics)
        
        # Calculate weighted overall score
        overall_score = (
            movement_score * self.behavior_weights['movement'] +
            repetitive_score * self.behavior_weights['repetitive'] +
            interactive_score * self.behavior_weights['interactive'] +
            gesture_score * self.behavior_weights['gestures']
        )
        
        # Compile detailed breakdown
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
            },
            'age_factor': self.age_factor,
            'age_months': self.age_months
        }
        
        return overall_score, detailed_breakdown

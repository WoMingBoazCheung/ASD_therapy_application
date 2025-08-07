"""
This file contains constants and parameters for the ASD Heuristic Scorer.
Storing these values here makes them easy to adjust and maintain.
"""

TRAINING_SET_PATH = '/Users/boazcheung/asd_therapy_project/csv_output/test_full.csv'
COMPARISON_SET_PATH = '/Users/boazcheung/asd_therapy_project/labeling_session_pairs/backend/csv_output/session_comparisons_from_django.csv'

# --- Age Normalization ---
BASELINE_AGE_MONTHS = 60  # 5 years as a baseline for motor development

# Age-based factors to normalize scores for younger children
AGE_NORMALIZATION_FACTORS = {
    "under_3_years": 0.7,  # Lower expectations for smoothness
    "3_to_5_years_base": 0.8,
    "3_to_5_years_factor": 120.0
}

# --- Scoring Weights ---

# Weights for combining different movement metrics
MOVEMENT_WEIGHTS = {
    'velocity': 0.3,
    'acceleration': 0.3,
    'smoothness': 0.4
}

# Weights for combining different behavioral categories into an overall score
BEHAVIOR_WEIGHTS = {
    'movement': 0.25,
    'repetitive': 0.30,
    'interactive': 0.25,
    'gestures': 0.20
}

# --- Metric Thresholds and Scoring Parameters ---

# Movement Metrics
VELOCITY_UPPER_THRESHOLD = 180.0  # degrees/second
ACCELERATION_UPPER_THRESHOLD = 360.0  # degrees/second^2
JERK_NORMALIZATION_ADDEND = 6.0
JERK_NORMALIZATION_DIVISOR = 6.0

# Repetitive Behavior Metrics
STIMMING_RATE_THRESHOLD = 5.0  # patterns per minute
STIMMING_DURATION_THRESHOLD = 0.3  # 30% of session time
REGULARITY_SCORE_DIVISOR = 2.0

# Interactive Behavior Metrics
APPROACH_WITHDRAW_NEUTRAL_SCORE = 0.5
PERSONAL_SPACE_LITTLE_PROXIMITY_THRESHOLD = 0.05
PERSONAL_SPACE_EXCESSIVE_PROXIMITY_THRESHOLD = 0.4
PERSONAL_SPACE_LITTLE_PROXIMITY_SCORE = 0.7
PERSONAL_SPACE_EXCESSIVE_PROXIMITY_SCORE = 0.8
PERSONAL_SPACE_TYPICAL_PROXIMITY_SCORE = 0.2
TURN_TAKING_RESPONSE_TIME_THRESHOLD = 5.0  # seconds
TURN_TAKING_NEUTRAL_SCORE = 0.5

# Gesture Metrics
POINTING_RATE_THRESHOLD = 3.0  # events per minute
WAVE_RATE_THRESHOLD = 2.0  # events per minute
HEAD_GESTURE_RATE_THRESHOLD = 4.0  # events per minute
HAND_RAISE_RATE_THRESHOLD = 1.5  # events per minute

import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
import numpy as np
import torch
from datetime import datetime

from model.metrics import MovementMetrics, RepetitiveBehaviorMetrics, GestureMetrics, AutismCharacteristicMetrics
from metric_collection.body_language.autism_characteristic_score import get_autism_characteristic_score

class TestAutismCharacteristicScore(unittest.TestCase):

    def setUp(self):
        """Set up mock data for the tests."""
        self.base_args = {
            "session_id": "test_session_01",
            "participant_id": "test_participant_01",
            "duration_seconds": 60.0
        }

        self.movement_metrics = MovementMetrics(
            joint_angular_velocities={"RShoulder": 10.5, "LShoulder": 12.1},
            mean_angular_velocity=11.3,
            max_angular_velocity=12.1,
            joint_angular_accelerations={"RShoulder": 2.1, "LShoulder": 1.8},
            mean_angular_acceleration=1.95,
            max_angular_acceleration=2.1,
            log_dimensionless_jerk=1.5,
            mean_jerk=1.2,
            peak_jerk=1.8,
            jerk_variance=0.3,
            **self.base_args
        )

        self.repetitive_behavior_metrics = RepetitiveBehaviorMetrics(
            stimming_pattern_counts={"rocking": 5, "hand_flapping": 10},
            total_stimming_events=15,
            unique_stimming_patterns=2,
            stimming_episode_durations=[2.0, 3.0, 1.5],
            total_stimming_duration=6.5,
            mean_episode_duration=2.16,
            longest_episode_duration=3.0,
            inter_movement_intervals=[0.5, 0.8, 0.6],
            mean_inter_movement_interval=0.63,
            inter_movement_interval_variance=0.02,
            **self.base_args
        )

        self.gesture_metrics = GestureMetrics(
            pointing_event_count=3,
            pointing_durations=[1.0, 1.2],
            total_pointing_duration=2.2,
            mean_pointing_duration=1.1,
            wave_count=2,
            wave_timestamps=[datetime.now()],
            waves_per_minute=2.0,
            head_nod_count=5,
            head_shake_count=1,
            total_head_gestures=6,
            nod_to_shake_ratio=5.0,
            hand_raise_count=4,
            hand_raise_durations=[0.8, 0.9],
            mean_hand_raise_duration=0.85,
            attention_seeking_rate=4.0,
            **self.base_args
        )

        self.body_language_metrics = [self.movement_metrics, self.repetitive_behavior_metrics, self.gesture_metrics]

    @patch('metric_collection.body_language.autism_characteristic_score.joblib.load')
    @patch('metric_collection.body_language.autism_characteristic_score.torch.load')
    @patch('metric_collection.body_language.autism_characteristic_score.BaseScoringModel')
    def test_get_autism_characteristic_score_success(self, mock_model_class, mock_torch_load, mock_joblib_load):
        """Test the successful calculation of the therapy progression score."""
        # Arrange: Configure mocks
        mock_model_instance = MagicMock()
        # The model's forward pass is what gets called, so we mock that.
        mock_model_instance.return_value = torch.tensor([0.75])
        mock_model_class.return_value = mock_model_instance

        mock_scaler = MagicMock()
        # Define the features the mock scaler expects
        mock_scaler.feature_names_in_ = np.array(['movement_metrics_mean_angular_velocity', 'repetitive_behavior_metrics_total_stimming_events', 'gesture_metrics_wave_count'])
        mock_scaler.transform.return_value = np.array([[0.5, 0.6, 0.7]]) # Mock scaled data
        mock_joblib_load.return_value = mock_scaler

        # Act: Call the function
        result = get_autism_characteristic_score(self.body_language_metrics)

        # Assert: Check the results
        self.assertIsInstance(result, AutismCharacteristicMetrics)
        self.assertEqual(result.session_id, self.base_args["session_id"])
        self.assertEqual(result.participant_id, self.base_args["participant_id"])
        self.assertAlmostEqual(result.score, 0.75, places=5)

        # Assert that the scaler was called with a DataFrame containing the correct features
        self.assertEqual(mock_scaler.transform.call_count, 1)
        call_args, _ = mock_scaler.transform.call_args
        input_df = call_args[0]
        self.assertIsInstance(input_df, pd.DataFrame)
        # Check that the columns expected by the scaler were present in the dataframe passed to it
        self.assertTrue(set(mock_scaler.feature_names_in_).issubset(set(input_df.columns)))
        self.assertEqual(input_df['movement_metrics_mean_angular_velocity'].iloc[0], 11.3)

if __name__ == '__main__':
    unittest.main()

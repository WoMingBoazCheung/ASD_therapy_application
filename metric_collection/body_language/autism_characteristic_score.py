import torch
import joblib
import pandas as pd
import numpy as np
from dataclasses import asdict

from therapy_scorer.ml_models.base_model import BaseScoringModel
from model.metrics import AutismCharacteristicMetrics, BaseMetrics, MovementMetrics, RepetitiveBehaviorMetrics, GestureMetrics

def get_autism_characteristic_score(body_language_metrics: list):
    """
        Calculates the autism characteristic score based on pre-calculated metrics.

        @param body_language_metrics: A list of metric dataclass objects.
        @return A AutismCharacteristicMetrics object, or None if scoring fails.
    """
    try:
        if not body_language_metrics:
            return None

        # Step 1: Create a flat feature dictionary with correct, prefixed names
        flat_features = {}
        base_info = None

        # Map class types to the string prefixes used during model training
        class_to_prefix_map = {
            MovementMetrics: "movement_metrics",
            RepetitiveBehaviorMetrics: "repetitive_behavior_metrics",
            GestureMetrics: "gesture_metrics",
        }

        for metric_obj in body_language_metrics:
            if not metric_obj:
                continue

            # Get the correct prefix (e.g., "movement_metrics")
            prefix = class_to_prefix_map.get(type(metric_obj))
            if not prefix:
                continue

            # Extract base info from the first valid metric object
            if isinstance(metric_obj, BaseMetrics) and not base_info:
                base_info = {
                    "session_id": metric_obj.session_id,
                    "participant_id": metric_obj.participant_id,
                    "duration_seconds": metric_obj.duration_seconds,
                }

            # Convert dataclass to dict and process its fields
            metric_dict = asdict(metric_obj)
            for key, value in metric_dict.items():
                feature_name = f"{prefix}_{key}"
                if isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        if isinstance(sub_value, (int, float)):
                            flat_features[f"{feature_name}_{sub_key}"] = sub_value
                elif isinstance(value, list):
                    # The model expects the count of items for list-based features
                    flat_features[f"{feature_name}_count"] = len(value)
                elif isinstance(value, (int, float)):
                    flat_features[feature_name] = value
                elif isinstance(value, str) and ("id" in key):
                    flat_features[feature_name] = value

        if not base_info:
            print("Error: Could not find base metric information.")
            return None

        # Add top-level fields that the model might expect
        flat_features['duration'] = base_info['duration_seconds']
        flat_features['session_id'] = base_info['session_id']

        features_df = pd.DataFrame([flat_features])

        # Step 2: Load model and scaler
        reward_model = BaseScoringModel(input_dim=54)
        model_path = "saved_models/final_preference_model.pt"
        scaler_path = "saved_models/base_model_scaler.pkl"
        reward_model.load_state_dict(torch.load(model_path))
        reward_model.eval()
        scaler = joblib.load(scaler_path)

        # Step 3: Prepare features for prediction using the scaler's expected features
        if hasattr(scaler, 'feature_names_in_'):
            # Ensure all required columns are present, filling missing ones with 0
            for col in scaler.feature_names_in_:
                if col not in features_df.columns:
                    features_df[col] = 0
            # Order the columns as the scaler expects
            ordered_features_df = features_df[scaler.feature_names_in_]
        else:
            raise RuntimeError("Scaler is missing 'feature_names_in_'. Cannot guarantee correct feature order.")

        # Scale features
        scaled_features = scaler.transform(ordered_features_df)
        features_tensor = torch.tensor(scaled_features, dtype=torch.float32)

        # Step 4: Get score
        with torch.no_grad():
            score = reward_model(features_tensor).item()

            return AutismCharacteristicMetrics(score=score, **base_info)

    except ImportError as e:
        print(f"Could not import dependencies for autism characteristic score: {e}")
        return None
    except KeyError as e:
        print(f"A required metric is missing for the autism characteristic score: {e}")
        return None
    except Exception as e:
        print(f"Could not calculate autism characteristic score: {e}")
        return None

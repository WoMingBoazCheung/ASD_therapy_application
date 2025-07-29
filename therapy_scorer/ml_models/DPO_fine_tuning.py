from trl import DPOTrainer, DPOConfig
import torch
import joblib
import pandas as pd
import numpy as np

# Assume you have your base model architecture
from therapy_scorer.constants import TRAINING_SET_PATH
from therapy_scorer.ml_models.base_model import BaseScoringModel
from therapy_scorer.ml_models.preference_dataset import PreferenceDataset

INPUT_DIM = 57


base_model_path = "saved_models/base_model.pt"
reward_model = BaseScoringModel(input_dim=57)
reward_model.load_state_dict(torch.load(base_model_path))

scaler = joblib.load("saved_models/base_model_scaler.pkl")

features_df = pd.read_csv(TRAINING_SET_PATH)
numeric_cols = features_df.select_dtypes(include=np.number).columns

normalized_numeric = scaler.transform(features_df[numeric_cols])
features_df[numeric_cols] = normalized_numeric

feature_map = {
    row["session_id"]: row[numeric_cols].values
    for _, row in features_df.iterrows()
}

prefs = pd.read_csv("preferences.csv")

dpo_dataset = PreferenceDataset(prefs, feature_map)

dpo_config = DPOConfig(
    beta=0.1,
    learning_rate=1e-4,
    per_device_train_batch_size=16,
    num_train_epochs=5,
)

trainer = DPOTrainer(
    model=reward_model,
    ref_model=reward_model,
    config=dpo_config,
    train_dataset=dpo_dataset,
)

trainer.train()

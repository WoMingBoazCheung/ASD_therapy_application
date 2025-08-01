import torch
import joblib
import pandas as pd
import numpy as np
from torch.utils.data import DataLoader
from torch.optim import Adam
import torch.nn as nn

# Assume you have your base model architecture
from therapy_scorer.constants import COMPARISON_SET_PATH, TRAINING_SET_PATH
from therapy_scorer.ml_models.base_model import BaseScoringModel
from therapy_scorer.ml_models.preference_dataset import PreferenceDataset

INPUT_DIM = 56
LEARNING_RATE = 1e-4
BATCH_SIZE = 16
NUM_EPOCHS = 5


def train_preference_model():
    """
    Fine-tunes a scoring model using preference ranking loss (Bradley-Terry).
    """
    base_model_path = "saved_models/base_model.pt"
    model = BaseScoringModel(input_dim=INPUT_DIM)
    model.load_state_dict(torch.load(base_model_path))
    model.train()

    scaler = joblib.load("saved_models/base_model_scaler.pkl")

    features_df = pd.read_csv(TRAINING_SET_PATH)
    numeric_cols = features_df.select_dtypes(include=np.number).columns

    # Normalize features
    normalized_numeric = scaler.transform(features_df[numeric_cols])
    features_df[numeric_cols] = normalized_numeric

    feature_map = {
        row["session_id"]: row[numeric_cols].values.astype(np.float32)
        for _, row in features_df.iterrows()
    }

    prefs = pd.read_csv(COMPARISON_SET_PATH)
    dataset = PreferenceDataset(prefs, feature_map)
    dataloader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

    optimizer = Adam(model.parameters(), lr=LEARNING_RATE)
    # Loss function based on Bradley-Terry model: P(A > B) = sigmoid(score(A) - score(B))
    # This is equivalent to BCEWithLogitsLoss where logits are score_A - score_B
    loss_fn = nn.BCEWithLogitsLoss()

    for epoch in range(NUM_EPOCHS):
        total_loss = 0
        for batch in dataloader:
            optimizer.zero_grad()
            item_A, item_B, labels = batch

            # The dataset label is 1 if A is preferred, 0 if B is preferred.
            # We want to predict the probability of A being preferred.
            score_A = model(item_A)
            score_B = model(item_B)

            score_diff = score_A - score_B

            # BCEWithLogitsLoss expects logits and targets.
            # Here, the logit is the score difference, and the target is the preference label.
            loss = loss_fn(score_diff, labels.float())

            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        avg_loss = total_loss / len(dataloader)
        print(f"Epoch {epoch + 1}/{NUM_EPOCHS}, Loss: {avg_loss:.4f}")

    # Save the fine-tuned model
    torch.save(model.state_dict(), "saved_models/preference_tuned_model.pt")
    print("Fine-tuned model saved to saved_models/preference_tuned_model.pt")


if __name__ == "__main__":
    train_preference_model()

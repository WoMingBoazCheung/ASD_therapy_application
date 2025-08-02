import torch
import joblib
import pandas as pd
import numpy as np
from torch.utils.data import DataLoader

import logging

# Your imports
from therapy_scorer.constants import COMPARISON_SET_PATH, TRAINING_SET_PATH
from therapy_scorer.ml_models.base_model import BaseScoringModel
from therapy_scorer.ml_models.preference_dataset import PreferenceDataset
from therapy_scorer.ml_models.preference_ranking_trainer import PreferenceRankingTrainer

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

INPUT_DIM = 56

# Main training script
def main():
    # Load base model
    base_model_path = "saved_models/base_model.pt"
    reward_model = BaseScoringModel(input_dim=INPUT_DIM)
    reward_model.load_state_dict(torch.load(base_model_path))
    
    # Load scaler
    scaler = joblib.load("saved_models/base_model_scaler.pkl")
    
    # Load and preprocess features
    features_df = pd.read_csv(TRAINING_SET_PATH)

    numeric_cols = [col for col in features_df.columns if 'id' not in col.lower()]

    numeric_df = features_df[numeric_cols]

    numeric_df = numeric_df.fillna(0)

    normalized_numeric_df = scaler.transform(numeric_df)

    features_df[numeric_cols] = normalized_numeric_df

    
    feature_map = {
        row["session_id"]: row[numeric_cols].values
        for _, row in features_df.iterrows()
    }


    # Load preferences
    prefs = pd.read_csv(COMPARISON_SET_PATH)
    
    # Create dataset
    preference_dataset = PreferenceDataset(prefs, feature_map)
    
    train_size = int(0.8 * len(preference_dataset))
    val_size = len(preference_dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(
        preference_dataset, [train_size, val_size]
    )
    
    # Create data loaders
    train_dataloader = DataLoader(
        train_dataset, 
        batch_size=16, 
        shuffle=True, 
        num_workers=0  # Set to 0 if you have issues with multiprocessing
    )
    
    val_dataloader = DataLoader(
        val_dataset,
        batch_size=16,
        shuffle=False,
        num_workers=0
    )
    
    # Create trainer
    trainer = PreferenceRankingTrainer(
        model=reward_model,
        learning_rate=1e-4,
        beta=0.1  # Temperature parameter - equivalent to DPO's beta
    )
    
    # Train the model
    training_history = trainer.train(
        train_dataloader=train_dataloader,
        val_dataloader=val_dataloader,
        num_epochs=5
    )
    
    # Save final model
    trainer.save_model("saved_models/final_preference_model.pt")
    
    # Print training summary
    logger.info("\nTraining Summary:")
    logger.info(f"Final train loss: {training_history['train_losses'][-1]:.4f}")
    if training_history['val_losses']:
        logger.info(f"Final val loss: {training_history['val_losses'][-1]:.4f}")
        logger.info(f"Final val accuracy: {training_history['val_accuracies'][-1]:.4f}")
    
    return trainer, training_history

if __name__ == "__main__":
    trainer, history = main()
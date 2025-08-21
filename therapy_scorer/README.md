# Therapy Scorer ML Model Training

This document provides instructions on how to train the base model and fine-tune it for the therapy scorer project.

## Data

The data is from https://github.com/Li-Jicheng/MMASD-A-Multimodal-Dataset-for-Autism-Intervention-Analysis.

## Prerequisites

Ensure you have all the necessary Python libraries installed.

## Training Steps

### 1. Create a Directory for Saved Models

The training scripts will save the trained models to a `saved_models` directory. Create this directory before running the training scripts:

```bash
mkdir saved_models
```

### 2. Train the Base Model

The first step is to train the base model. This is done by running the `train_base.py` script. This script will train a model on the heuristic labels and save the model and a scaler to the `saved_models` directory.

```bash
python -m therapy_scorer.ml_models.train_base
```

### 3. Fine-tune the Model

After the base model is trained, you can fine-tune it using the `fine_tuning.py` script. This script loads the base model and fine-tunes it on the preference data. The final fine-tuned model will be saved in the `saved_models` directory.

```bash
python -m therapy_scorer.ml_models.fine_tuning
```

## Model Artifacts

After running both training scripts, the `saved_models` directory will contain the following files:

*   `base_model.pt`: The trained base model.
*   `base_model_scaler.pkl`: The scaler used to preprocess the data for the base model.
*   `final_preference_model.pt`: The fine-tuned model.

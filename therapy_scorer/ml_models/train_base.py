import joblib
import numpy as np
from sklearn.discriminant_analysis import StandardScaler
import torch
import pandas as pd
from sklearn.model_selection import train_test_split
from torch.utils.data import TensorDataset, DataLoader

from therapy_scorer.constants import TRAINING_SET_PATH
from therapy_scorer.heuristic.score_generator import heuristic_label_to_session_CSV
from therapy_scorer.ml_models.base_model import BaseScoringModel

# Hyperparameters
BATCH_SIZE = 32
EPOCHS = 50
LR = 1e-3


features_df = pd.read_csv(TRAINING_SET_PATH)

numeric_df = features_df.select_dtypes(include=np.number)

numeric_cols = [col for col in numeric_df.columns if 'id' not in col.lower()]

numeric_df = numeric_df[numeric_cols]

X = numeric_df.values
y = np.array(heuristic_label_to_session_CSV(TRAINING_SET_PATH), dtype=np.float32)

scaler = StandardScaler()
X = scaler.fit_transform(X)

joblib.dump(scaler, "saved_models/base_model_scaler.pkl")

X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

train_dataset = TensorDataset(torch.tensor(X_train, dtype=torch.float32),
                               torch.tensor(y_train, dtype=torch.float32))
val_dataset = TensorDataset(torch.tensor(X_val, dtype=torch.float32),
                             torch.tensor(y_val, dtype=torch.float32))
train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE)

# Model
model = BaseScoringModel(input_dim=X.shape[1])
optimizer = torch.optim.Adam(model.parameters(), lr=LR)
loss_fn = torch.nn.MSELoss()

# Training loop
for epoch in range(EPOCHS):
    model.train()
    total_loss = 0
    for xb, yb in train_loader:
        pred = model(xb)
        loss = loss_fn(pred, yb)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        total_loss += loss.item()

    model.eval()
    with torch.no_grad():
        val_loss = sum(loss_fn(model(xb), yb).item() for xb, yb in val_loader)

    print(f"Epoch {epoch+1}: Train Loss = {total_loss:.4f}, Val Loss = {val_loss:.4f}")

torch.save(model.state_dict(), "saved_models/base_model.pt")
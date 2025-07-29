from torch.utils.data import Dataset

import torch

class PreferenceDataset(Dataset):
    def __init__(self, prefs, feature_map):
        self.pairs = []
        for _, row in prefs.iterrows():
            A = torch.tensor(feature_map[row["session_A_id"]], dtype=torch.float32)
            B = torch.tensor(feature_map[row["session_B_id"]], dtype=torch.float32)
            label = 0 if row["preferred"] == "A" else 1
            self.pairs.append((A, B, label))

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, idx):
        return self.pairs[idx]
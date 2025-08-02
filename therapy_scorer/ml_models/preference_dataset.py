from torch.utils.data import Dataset

import torch

class PreferenceDataset(Dataset):
    def __init__(self, prefs, feature_map):
        self.pairs = []
        
        for _, row in prefs.iterrows():
            session_1_features = feature_map[row["session_id_1"]]
            session_2_features = feature_map[row["session_id_2"]]
            
            # Convert to tensors
            features_1 = torch.tensor(session_1_features, dtype=torch.float32)
            features_2 = torch.tensor(session_2_features, dtype=torch.float32)
            
            # Determine which is preferred and which is rejected
            if row["preferred"] == 1:
                # session_id_1 is preferred
                preferred_features = features_1
                rejected_features = features_2
            elif row["preferred"] == 2:
                # session_id_2 is preferred
                preferred_features = features_2
                rejected_features = features_1
            else:
                # Skip invalid preference values
                print(f"Warning: Invalid preference value {row['preferred']} for row {row.name}")
                continue
            
            self.pairs.append({
                'preferred': preferred_features,
                'rejected': rejected_features,
                'session_1': row["session_id_1"],
                'session_2': row["session_id_2"],
                'original_preference': row["preferred"]
            })
    
    def __len__(self):
        return len(self.pairs)
    
    def __getitem__(self, idx):
        return self.pairs[idx]
    

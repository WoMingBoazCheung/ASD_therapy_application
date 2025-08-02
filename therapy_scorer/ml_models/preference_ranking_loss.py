import torch
import torch.nn as nn

class PreferenceRankingLoss(nn.Module):
    """
    Bradley-Terry based preference ranking loss for numerical scoring models
    """
    def __init__(self, beta=1.0):
        super().__init__()
        self.beta = beta
        
    def forward(self, model, x_preferred, x_rejected):
        """
        Compute preference ranking loss
        
        Args:
            model: The scoring model
            x_preferred: Features of preferred items [batch_size, feature_dim]
            x_rejected: Features of rejected items [batch_size, feature_dim]
        """
        score_preferred = model(x_preferred)
        score_rejected = model(x_rejected)
        
        # Bradley-Terry logit difference with temperature scaling
        logit_diff = self.beta * (score_preferred - score_rejected)
        
        # Negative log-sigmoid for numerical stability
        loss = -torch.nn.functional.logsigmoid(logit_diff)
        
        return loss.mean()
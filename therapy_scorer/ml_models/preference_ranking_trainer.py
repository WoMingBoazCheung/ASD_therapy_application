import logging
import torch
from torch.optim import Adam
from torch.optim.lr_scheduler import ReduceLROnPlateau

from therapy_scorer.ml_models.preference_ranking_loss import PreferenceRankingLoss

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PreferenceRankingTrainer:
    """
    Trainer for preference ranking using Bradley-Terry loss
    """
    def __init__(self, model, learning_rate=1e-4, beta=0.1, device=None):
        self.model = model
        self.device = device or torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)
        
        # Optimizer
        self.optimizer = Adam(self.model.parameters(), lr=learning_rate)
        
        # Loss function
        self.criterion = PreferenceRankingLoss(beta=beta)
        
        # Learning rate scheduler
        self.scheduler = ReduceLROnPlateau(
            self.optimizer, mode='min', factor=0.8, patience=3, verbose=True
        )
        
        # Training history
        self.train_losses = []
        self.val_losses = []
        self.val_accuracies = []
        
    def train_epoch(self, dataloader):
        """Train for one epoch"""
        self.model.train()
        total_loss = 0
        num_batches = 0
        
        for batch_idx, batch in enumerate(dataloader):
            # Get batch data
            x_preferred = batch['preferred'].to(self.device)
            x_rejected = batch['rejected'].to(self.device)
            
            # Zero gradients
            self.optimizer.zero_grad()
            
            # Compute loss
            loss = self.criterion(self.model, x_preferred, x_rejected)
            
            # Backward pass
            loss.backward()
            
            # Gradient clipping for stability
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            
            # Optimizer step
            self.optimizer.step()
            
            total_loss += loss.item()
            num_batches += 1
            
            if batch_idx % 10 == 0:
                logger.info(f'Batch {batch_idx}/{len(dataloader)}, Loss: {loss.item():.4f}')
        
        avg_loss = total_loss / num_batches
        self.train_losses.append(avg_loss)
        return avg_loss
    
    def evaluate(self, dataloader):
        """Evaluate the model"""
        self.model.eval()
        total_loss = 0
        correct_preferences = 0
        total_preferences = 0
        
        with torch.no_grad():
            for batch in dataloader:
                x_preferred = batch['preferred'].to(self.device)
                x_rejected = batch['rejected'].to(self.device)
                
                # Compute loss
                loss = self.criterion(self.model, x_preferred, x_rejected)
                total_loss += loss.item()
                
                # Compute accuracy (how often preferred > rejected)
                score_preferred = self.model(x_preferred)
                score_rejected = self.model(x_rejected)
                
                correct = (score_preferred > score_rejected).sum().item()
                correct_preferences += correct
                total_preferences += len(x_preferred)
        
        avg_loss = total_loss / len(dataloader)
        accuracy = correct_preferences / total_preferences if total_preferences > 0 else 0
        
        self.val_losses.append(avg_loss)
        self.val_accuracies.append(accuracy)
        
        return {'loss': avg_loss, 'accuracy': accuracy}
    
    def train(self, train_dataloader, val_dataloader=None, num_epochs=5):
        """
        Full training loop
        """
        logger.info(f"Starting training for {num_epochs} epochs")
        logger.info(f"Device: {self.device}")
        logger.info(f"Model parameters: {sum(p.numel() for p in self.model.parameters())}")
        
        best_val_loss = float('inf')
        patience_counter = 0
        max_patience = 5
        
        for epoch in range(num_epochs):
            logger.info(f"\nEpoch {epoch + 1}/{num_epochs}")
            
            # Training
            train_loss = self.train_epoch(train_dataloader)
            logger.info(f"Train Loss: {train_loss:.4f}")
            
            # Validation
            if val_dataloader is not None:
                val_metrics = self.evaluate(val_dataloader)
                val_loss = val_metrics['loss']
                val_accuracy = val_metrics['accuracy']
                
                logger.info(f"Val Loss: {val_loss:.4f}, Val Accuracy: {val_accuracy:.4f}")
                
                # Learning rate scheduling
                self.scheduler.step(val_loss)
                
                # Early stopping
                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    patience_counter = 0
                    # Save best model
                    self.save_model("saved_models/best_preference_model.pt")
                    logger.info("New best model saved!")
                else:
                    patience_counter += 1
                    if patience_counter >= max_patience:
                        logger.info(f"Early stopping after {epoch + 1} epochs")
                        break
            
            # Save checkpoint every 5 epochs
            if (epoch + 1) % 5 == 0:
                self.save_model(f"saved_models/preference_model_epoch_{epoch + 1}.pt")
        
        logger.info("Training completed!")
        return {
            'train_losses': self.train_losses,
            'val_losses': self.val_losses,
            'val_accuracies': self.val_accuracies
        }
    
    def save_model(self, path):
        """Save model state dict"""
        torch.save(self.model.state_dict(), path)
        logger.info(f"Model saved to {path}")
    
    def load_model(self, path):
        """Load model state dict"""
        self.model.load_state_dict(torch.load(path, map_location=self.device))
        logger.info(f"Model loaded from {path}")
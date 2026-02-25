"""
Multi-Modal Transformer: Fuses image and tabular data for infrastructure prediction.
Cutting-edge architecture combining vision and structured data.
"""

import numpy as np
import pandas as pd
from typing import Tuple, Dict, Optional
import logging
from .ft_transformer_model import FTTransformer

logger = logging.getLogger(__name__)


class ImageEncoder:
    """Encode image embeddings (placeholder for ViT/DINOv2)."""
    
    def __init__(self, embedding_dim: int = 32):
        self.embedding_dim = embedding_dim
        self.W_image = np.random.randn(4, embedding_dim) * 0.01  # 4 condition scores
    
    def encode(self, image_features: Dict[str, float]) -> np.ndarray:
        """
        Encode image condition scores to embedding.
        
        Input: {
            'crack_score': float,
            'corrosion_score': float,
            'spalling_score': float,
            'anomaly_score': float
        }
        """
        features = np.array([
            image_features.get('crack_score', 0.0),
            image_features.get('corrosion_score', 0.0),
            image_features.get('spalling_score', 0.0),
            image_features.get('anomaly_score', 0.0)
        ]).reshape(1, -1)
        
        embedding = np.matmul(features, self.W_image)
        return embedding


class FusionLayer:
    """Fuse image and tabular embeddings."""
    
    def __init__(self, embedding_dim: int = 32):
        self.embedding_dim = embedding_dim
        self.W_fusion = np.random.randn(embedding_dim * 2, embedding_dim) * 0.01
        self.b_fusion = np.zeros((1, embedding_dim))
    
    def fuse(self, tabular_embedding: np.ndarray, image_embedding: np.ndarray) -> np.ndarray:
        """Concatenate and project embeddings."""
        combined = np.hstack([tabular_embedding, image_embedding])
        fused = np.matmul(combined, self.W_fusion) + self.b_fusion
        return fused


class MultiModalTransformer:
    """
    Multi-Modal Transformer for infrastructure maintenance prediction.
    Combines tabular features + image condition scores.
    """
    
    def __init__(
        self,
        embedding_dim: int = 32,
        num_layers: int = 3,
        num_heads: int = 4,
        learning_rate: float = 0.001
    ):
        self.embedding_dim = embedding_dim
        self.num_layers = num_layers
        self.num_heads = num_heads
        self.learning_rate = learning_rate
        
        # Components
        self.tabular_encoder = FTTransformer(
            embedding_dim=embedding_dim,
            num_layers=num_layers,
            num_heads=num_heads,
            learning_rate=learning_rate
        )
        self.image_encoder = ImageEncoder(embedding_dim)
        self.fusion_layer = FusionLayer(embedding_dim)
        
        # Output layer
        self.W_out = np.random.randn(embedding_dim, 1) * 0.01
        self.b_out = 0.0
        
        self.is_fitted = False
    
    def fit(
        self,
        X_tabular: pd.DataFrame,
        X_image: list,  # List of dicts with image features
        y: pd.Series,
        categorical_cols: list = None,
        epochs: int = 50,
        batch_size: int = 32
    ):
        """
        Train multi-modal model.
        
        Args:
            X_tabular: Tabular features DataFrame
            X_image: List of image feature dicts
            y: Target (Days_Until_Maintenance)
            categorical_cols: Categorical column names
        """
        if categorical_cols is None:
            categorical_cols = []
        
        # Fit tabular encoder
        self.tabular_encoder.fit(X_tabular, categorical_cols, epochs=epochs, batch_size=batch_size)
        
        # Transform tabular features
        X_tabular_transformed = self.tabular_encoder.tokenizer.transform(X_tabular)
        
        # Encode image features
        X_image_encoded = np.array([
            self.image_encoder.encode(img_feat).flatten()
            for img_feat in X_image
        ])
        
        # Fuse modalities
        X_fused = np.array([
            self.fusion_layer.fuse(
                X_tabular_transformed[i:i+1],
                X_image_encoded[i:i+1]
            ).flatten()
            for i in range(len(X_tabular))
        ])
        
        # Train output layer
        best_loss = float('inf')
        for epoch in range(epochs):
            train_loss = 0
            num_batches = len(X_fused) // batch_size
            
            for i in range(num_batches):
                start_idx = i * batch_size
                end_idx = start_idx + batch_size
                
                X_batch = X_fused[start_idx:end_idx]
                y_batch = y.iloc[start_idx:end_idx].values
                
                # Forward pass
                predictions = np.matmul(X_batch, self.W_out) + self.b_out
                
                # MSE loss
                loss = np.mean((predictions - y_batch.reshape(-1, 1)) ** 2)
                train_loss += loss
                
                # Gradient update
                grad = 2 * (predictions - y_batch.reshape(-1, 1)) / batch_size
                self.W_out -= self.learning_rate * np.matmul(X_batch.T, grad)
                self.b_out -= self.learning_rate * np.mean(grad)
            
            avg_loss = train_loss / num_batches
            if (epoch + 1) % 10 == 0:
                logger.info(f"Epoch {epoch+1}/{epochs} - Loss: {avg_loss:.4f}")
            
            best_loss = min(best_loss, avg_loss)
        
        self.is_fitted = True
        logger.info("Multi-Modal Transformer training completed")
    
    def predict(
        self,
        X_tabular: pd.DataFrame,
        X_image: list
    ) -> np.ndarray:
        """Make predictions with multi-modal input."""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction")
        
        # Transform tabular
        X_tabular_transformed = self.tabular_encoder.tokenizer.transform(X_tabular)
        
        # Encode image
        X_image_encoded = np.array([
            self.image_encoder.encode(img_feat).flatten()
            for img_feat in X_image
        ])
        
        # Fuse
        X_fused = np.array([
            self.fusion_layer.fuse(
                X_tabular_transformed[i:i+1],
                X_image_encoded[i:i+1]
            ).flatten()
            for i in range(len(X_tabular))
        ])
        
        # Predict
        predictions = np.matmul(X_fused, self.W_out) + self.b_out
        return predictions.flatten()
    
    def predict_with_risk_trend(
        self,
        X_tabular: pd.DataFrame,
        X_image: list,
        previous_predictions: Optional[np.ndarray] = None
    ) -> Dict:
        """
        Make predictions with risk trend analysis.
        
        Returns: {
            'days_until_maintenance': array,
            'lower_bound': array,
            'upper_bound': array,
            'risk_trend': array ('increasing', 'stable', 'decreasing')
        }
        """
        predictions = self.predict(X_tabular, X_image)
        
        # Uncertainty bounds
        uncertainty = np.abs(predictions) * 0.15
        lower_bound = np.maximum(predictions - uncertainty, 5)
        upper_bound = predictions + uncertainty
        
        # Risk trend
        risk_trend = np.array(['stable'] * len(predictions))
        if previous_predictions is not None:
            diff = predictions - previous_predictions
            risk_trend[diff > 5] = 'decreasing'  # Maintenance window shrinking
            risk_trend[diff < -5] = 'increasing'  # Maintenance window expanding
        
        return {
            'days_until_maintenance': predictions,
            'lower_bound': lower_bound,
            'upper_bound': upper_bound,
            'risk_trend': risk_trend
        }

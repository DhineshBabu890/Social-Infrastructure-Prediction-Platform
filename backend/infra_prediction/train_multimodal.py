"""
Training script for FT-Transformer and Multi-Modal models.
Replaces XGBoost/LightGBM with state-of-the-art transformer architecture.
"""

import pandas as pd
import numpy as np
import logging
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from src.ft_transformer_model import FTTransformer
from src.multimodal_model import MultiModalTransformer
from src.dataset_schema import DatasetMigration, FeatureEngineeringPipeline
from sklearn.model_selection import train_test_split

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('training_multimodal.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def load_and_prepare_data(dataset_path: str) -> tuple:
    """Load and prepare dataset for training."""
    logger.info(f"Loading dataset from {dataset_path}")
    
    df = pd.read_csv(dataset_path)
    logger.info(f"Loaded {len(df)} records with {len(df.columns)} columns")
    
    # Ensure image columns exist
    df = DatasetMigration.add_image_columns(df)
    df = DatasetMigration.add_model_feature_columns(df)
    
    # Feature engineering
    df = FeatureEngineeringPipeline.engineer_features(df)
    
    # Prepare features and target
    feature_cols = [
        'Construction_Year', 'Design_Life_Years', 'Length_Meters', 'Width_Meters',
        'Current_Condition_Index', 'Surface_Condition_Rating', 'Structural_Rating',
        'Annual_Traffic_Volume', 'Average_Daily_Traffic', 'Heavy_Vehicle_Percentage',
        'Rainfall_Annual_mm', 'Coastal_Proximity_km', 'Infrastructure_Age',
        'Remaining_Design_Life', 'Load_Capacity_Remaining', 'Days_Since_Inspection',
        'Days_Since_Last_Maintenance', 'Monsoon_Factor', 'Regional_Quality_Index',
        'Average_Maintenance_Interval', 'Flood_Events_Last_Year', 'Cyclone_Exposure',
        'Composite_Condition_Score', 'Image_Risk_Multiplier', 'Maintenance_Urgency_Index'
    ]
    
    # Filter to available columns
    available_cols = [col for col in feature_cols if col in df.columns]
    
    X = df[available_cols].fillna(0)
    y = df['Days_Until_Maintenance'].fillna(15)
    
    logger.info(f"Features: {len(available_cols)}, Target: Days_Until_Maintenance")
    logger.info(f"Feature columns: {available_cols}")
    
    return X, y, df


def train_ft_transformer(X: pd.DataFrame, y: pd.Series, output_path: str = "models/ft_transformer.pkl"):
    """Train FT-Transformer model."""
    logger.info("=" * 80)
    logger.info("Training FT-Transformer Model")
    logger.info("=" * 80)
    
    # Identify categorical columns
    categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
    
    # Initialize model
    model = FTTransformer(
        embedding_dim=32,
        num_layers=3,
        num_heads=4,
        learning_rate=0.001
    )
    
    # Train
    logger.info("Starting training...")
    model.fit(
        X, y,
        categorical_cols=categorical_cols,
        epochs=50,
        batch_size=16,
        validation_split=0.2
    )
    
    # Evaluate
    predictions = model.predict(X)
    mse = np.mean((predictions - y.values) ** 2)
    rmse = np.sqrt(mse)
    mae = np.mean(np.abs(predictions - y.values))
    
    logger.info(f"Training Results:")
    logger.info(f"  MSE: {mse:.4f}")
    logger.info(f"  RMSE: {rmse:.4f}")
    logger.info(f"  MAE: {mae:.4f}")
    
    # Save model
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    model.save(output_path)
    logger.info(f"Model saved to {output_path}")
    
    return model


def train_multimodal_model(
    X: pd.DataFrame,
    y: pd.Series,
    df: pd.DataFrame,
    output_path: str = "models/multimodal_model.pkl"
):
    """Train Multi-Modal Transformer model."""
    logger.info("=" * 80)
    logger.info("Training Multi-Modal Transformer Model")
    logger.info("=" * 80)
    
    # Prepare image features
    image_features_list = []
    for idx, row in df.iterrows():
        image_feat = {
            'crack_score': row.get('Crack_Severity', 0) / 100,
            'corrosion_score': row.get('Corrosion_Index', 0) / 100,
            'spalling_score': 0.0,  # Not yet extracted
            'anomaly_score': row.get('Anomaly_Score', 0) / 100
        }
        image_features_list.append(image_feat)
    
    # Identify categorical columns
    categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
    
    # Initialize model
    model = MultiModalTransformer(
        embedding_dim=32,
        num_layers=3,
        num_heads=4,
        learning_rate=0.001
    )
    
    # Train
    logger.info("Starting multi-modal training...")
    model.fit(
        X, image_features_list, y,
        categorical_cols=categorical_cols,
        epochs=50,
        batch_size=16
    )
    
    # Evaluate
    predictions = model.predict(X, image_features_list)
    mse = np.mean((predictions - y.values) ** 2)
    rmse = np.sqrt(mse)
    mae = np.mean(np.abs(predictions - y.values))
    
    logger.info(f"Multi-Modal Training Results:")
    logger.info(f"  MSE: {mse:.4f}")
    logger.info(f"  RMSE: {rmse:.4f}")
    logger.info(f"  MAE: {mae:.4f}")
    
    # Save model
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    import joblib
    joblib.dump(model, output_path)
    logger.info(f"Multi-modal model saved to {output_path}")
    
    return model


def main():
    """Main training pipeline."""
    logger.info("Starting Multi-Modal Model Training Pipeline")
    logger.info("=" * 80)
    
    # Configuration
    dataset_path = "data/processed/enhanced_training_data.csv"
    ft_transformer_path = "models/ft_transformer.pkl"
    multimodal_path = "models/multimodal_model.pkl"
    
    # Load and prepare data
    X, y, df = load_and_prepare_data(dataset_path)
    
    logger.info(f"Dataset shape: {X.shape}")
    logger.info(f"Target shape: {y.shape}")
    logger.info(f"Target statistics:")
    logger.info(f"  Mean: {y.mean():.2f}")
    logger.info(f"  Std: {y.std():.2f}")
    logger.info(f"  Min: {y.min():.2f}")
    logger.info(f"  Max: {y.max():.2f}")
    
    # Train FT-Transformer
    ft_model = train_ft_transformer(X, y, ft_transformer_path)
    
    # Train Multi-Modal Model
    mm_model = train_multimodal_model(X, y, df, multimodal_path)
    
    logger.info("=" * 80)
    logger.info("Training Pipeline Completed Successfully")
    logger.info("=" * 80)
    logger.info(f"FT-Transformer model: {ft_transformer_path}")
    logger.info(f"Multi-Modal model: {multimodal_path}")
    
    return ft_model, mm_model


if __name__ == "__main__":
    main()

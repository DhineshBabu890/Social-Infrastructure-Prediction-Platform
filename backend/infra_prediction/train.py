"""
Main Training Script for Tamil Nadu Infrastructure Prediction System
Complete end-to-end training pipeline
"""

import os
import sys
import argparse
import logging
from datetime import datetime
import warnings

# Add source directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
import numpy as np
import joblib

from src.data_loader import DataLoader, SyntheticDataGenerator
from src.preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.model_training import ModelTrainer
from src.model_interpretation import ModelExplainer
from src.utils import load_config, save_json, Timer

warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('training.log')
    ]
)
logger = logging.getLogger(__name__)


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Train Infrastructure Maintenance Prediction Models'
    )
    
    parser.add_argument(
        '--data-path', type=str, default=None,
        help='Path to training data CSV (generates synthetic if not provided)'
    )
    parser.add_argument(
        '--use-hybrid', action='store_true',
        help='Use hybrid dataset (real + synthetic data)'
    )
    parser.add_argument(
        '--hybrid-path', type=str, default='data/processed/hybrid_dataset.csv',
        help='Path to hybrid dataset (default: data/processed/hybrid_dataset.csv)'
    )
    parser.add_argument(
        '--samples', type=int, default=1500,
        help='Number of synthetic samples to generate (default: 1500)'
    )
    parser.add_argument(
        '--optimize', action='store_true',
        help='Run hyperparameter optimization (takes longer)'
    )
    parser.add_argument(
        '--n-trials', type=int, default=50,
        help='Number of Optuna optimization trials (default: 50)'
    )
    parser.add_argument(
        '--output-dir', type=str, default='models',
        help='Output directory for models (default: models)'
    )
    parser.add_argument(
        '--skip-shap', action='store_true',
        help='Skip SHAP analysis (faster training)'
    )
    
    return parser.parse_args()


def main():
    """Main training pipeline"""
    args = parse_args()
    
    print("\n" + "="*70)
    print("  TAMIL NADU INFRASTRUCTURE PREDICTION MODEL TRAINING")
    print("  Version 1.0.0")
    print("="*70 + "\n")
    
    start_time = datetime.now()
    
    # Create output directories
    os.makedirs(args.output_dir, exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('results/shap_plots', exist_ok=True)
    
    # =========================================================================
    # PHASE 1: DATA LOADING
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 1: DATA LOADING")
    print("-"*50)
    
    with Timer("Data Loading"):
        if args.use_hybrid and os.path.exists(args.hybrid_path):
            # Load hybrid dataset (real + synthetic)
            logger.info(f"Loading hybrid dataset from {args.hybrid_path}")
            loader = DataLoader()
            df = loader.load_csv(args.hybrid_path)
            
            # Print data source distribution
            if 'Data_Source' in df.columns:
                print("\n  Data Source Distribution:")
                source_counts = df['Data_Source'].value_counts()
                for source, count in source_counts.items():
                    print(f"    - {source}: {count} ({count/len(df)*100:.1f}%)")
            
        elif args.data_path and os.path.exists(args.data_path):
            # Load existing data
            logger.info(f"Loading data from {args.data_path}")
            loader = DataLoader()
            df = loader.load_csv(args.data_path)
        else:
            # Generate synthetic data
            logger.info(f"Generating {args.samples} synthetic infrastructure records...")
            generator = SyntheticDataGenerator(random_state=42)
            df = generator.generate_bridge_data(n_samples=args.samples)
            
            # Save synthetic data
            df.to_csv('data/processed/training_data.csv', index=False)
            logger.info("[OK] Synthetic data saved to data/processed/training_data.csv")
    
    # Print data summary
    loader = DataLoader()
    loader.data = df
    loader.print_data_summary()
    
    # =========================================================================
    # PHASE 2: PREPROCESSING
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 2: DATA PREPROCESSING")
    print("-"*50)
    
    with Timer("Preprocessing"):
        preprocessor = DataPreprocessor()
        preprocessor.fit(df)
        
        # Handle missing values and clean data
        df_clean = preprocessor.handle_missing_values(df, strategy='smart')
        df_clean = preprocessor.remove_duplicates(df_clean)
        df_clean = preprocessor.handle_outliers(df_clean, method='clip')
        
        logger.info(f"[OK] Data cleaned: {len(df_clean)} records")
    
    # =========================================================================
    # PHASE 3: FEATURE ENGINEERING
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 3: FEATURE ENGINEERING")
    print("-"*50)
    
    with Timer("Feature Engineering"):
        engineer = FeatureEngineer(current_year=2025)
        df_features = engineer.engineer_all_features(df_clean)
        
        # Print feature groups
        feature_groups = engineer.get_feature_groups()
        print("\nFeature Groups:")
        for group, features in feature_groups.items():
            print(f"  {group}: {len(features)} features")
    
    # =========================================================================
    # PHASE 4: DATA PREPARATION
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 4: DATA PREPARATION")
    print("-"*50)
    
    with Timer("Data Preparation"):
        # Define target and feature columns
        target_col = 'Days_Until_Maintenance'
        exclude_cols = [
            target_col, 'Bridge_ID', 'Last_Inspection_Date', 'Last_Maintenance_Date',
            'District', 'Age_Category', 'Condition_Category', 'Traffic_Category',
            'Rainfall_Category', 'Capacity_Category', 'Risk_Category'
        ]
        
        # Get feature columns (only numeric)
        feature_cols = [
            col for col in df_features.columns 
            if col not in exclude_cols and df_features[col].dtype in ['int64', 'float64']
        ]
        
        X = df_features[feature_cols]
        y = df_features[target_col]
        
        logger.info(f"[OK] Features: {len(feature_cols)}")
        logger.info(f"[OK] Target: {target_col}")
        logger.info(f"[OK] Samples: {len(X)}")
        
        # Save feature names
        joblib.dump(feature_cols, os.path.join(args.output_dir, 'feature_names.pkl'))
    
    # =========================================================================
    # PHASE 5: MODEL TRAINING
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 5: MODEL TRAINING")
    print("-"*50)
    
    trainer = ModelTrainer(random_state=42)
    
    # Split data
    X_train, X_val, X_test, y_train, y_val, y_test = trainer.split_data(X, y)
    
    # Train LightGBM
    print("\n--- Training LightGBM ---")
    with Timer("LightGBM Training"):
        lgb_model = trainer.train_lightgbm(
            X_train, y_train, X_val, y_val,
            n_trials=args.n_trials if args.optimize else 10,
            optimize=args.optimize
        )
    
    # Train XGBoost
    print("\n--- Training XGBoost ---")
    with Timer("XGBoost Training"):
        xgb_model = trainer.train_xgboost(
            X_train, y_train, X_val, y_val,
            n_trials=args.n_trials // 2 if args.optimize else 5,
            optimize=args.optimize
        )
    
    # Train Random Forest
    print("\n--- Training Random Forest ---")
    with Timer("Random Forest Training"):
        rf_model = trainer.train_random_forest(X_train, y_train)
    
    # =========================================================================
    # PHASE 6: MODEL EVALUATION
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 6: MODEL EVALUATION")
    print("-"*50)
    
    with Timer("Model Evaluation"):
        # Evaluate all models
        print("\n")
        lgb_metrics = trainer.evaluate_model(lgb_model, X_test, y_test, 'LightGBM')
        xgb_metrics = trainer.evaluate_model(xgb_model, X_test, y_test, 'XGBoost')
        rf_metrics = trainer.evaluate_model(rf_model, X_test, y_test, 'RandomForest')
        
        # Compare models
        comparison = trainer.compare_models()
    
    # Cross-validation
    print("\n--- Cross-Validation ---")
    with Timer("Cross-Validation"):
        cv_lgb = trainer.cross_validate(lgb_model, X, y, 'LightGBM', n_folds=5)
    
    # =========================================================================
    # PHASE 7: FEATURE IMPORTANCE
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 7: FEATURE IMPORTANCE")
    print("-"*50)
    
    print("\nTop 15 Most Important Features (LightGBM):")
    importance = trainer.get_feature_importance('lightgbm', top_n=15)
    print(importance.to_string(index=False))
    
    # =========================================================================
    # PHASE 8: SHAP ANALYSIS
    # =========================================================================
    if not args.skip_shap:
        print("\n" + "-"*50)
        print("PHASE 8: SHAP ANALYSIS")
        print("-"*50)
        
        with Timer("SHAP Analysis"):
            # Sample data for SHAP (for performance)
            shap_sample_size = min(500, len(X_test))
            X_shap = X_test.iloc[:shap_sample_size]
            
            explainer = ModelExplainer(lgb_model, X_shap, feature_names=list(X.columns))
            
            # Generate all plots
            explainer.generate_all_plots(output_dir='results/shap_plots/')
            
            # Print sample explanation
            explainer.print_explanation(0, lgb_model.predict(X_shap.iloc[[0]])[0])
            
            # Save explainer
            joblib.dump(explainer, os.path.join(args.output_dir, 'explainer.pkl'))
    else:
        logger.info("SHAP analysis skipped (--skip-shap flag)")
    
    # =========================================================================
    # PHASE 9: SAVE MODELS
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 9: SAVING MODELS")
    print("-"*50)
    
    with Timer("Saving Models"):
        trainer.save_models(args.output_dir)
        
        # Save preprocessor
        preprocessor.save_preprocessor(os.path.join(args.output_dir, 'preprocessor.pkl'))
        
        # Save training metadata
        metadata = {
            'training_date': datetime.now().isoformat(),
            'samples': len(df),
            'features': len(feature_cols),
            'feature_names': feature_cols,
            'metrics': trainer.metrics,
            'best_params': trainer.best_params,
            'cv_scores': trainer.cv_scores
        }
        save_json(metadata, os.path.join(args.output_dir, 'training_metadata.json'))
    
    # =========================================================================
    # SUMMARY
    # =========================================================================
    print("\n" + "="*70)
    print("  TRAINING COMPLETE")
    print("="*70)
    
    elapsed_time = (datetime.now() - start_time).total_seconds()
    
    print(f"\n  Total Training Time: {elapsed_time:.1f} seconds")
    print(f"\n  Best Model: LightGBM")
    print(f"    - R² Score: {lgb_metrics['r2_score']:.4f}")
    print(f"    - RMSE: {lgb_metrics['rmse']:.2f} days")
    print(f"    - MAE: {lgb_metrics['mae']:.2f} days")
    
    print(f"\n  Models saved to: {args.output_dir}/")
    print(f"  SHAP plots saved to: results/shap_plots/")
    
    # Performance targets check
    print("\n  Performance Targets:")
    r2_target = 0.82
    rmse_target = 25
    
    r2_met = lgb_metrics['r2_score'] >= r2_target
    rmse_met = lgb_metrics['rmse'] <= rmse_target
    
    print(f"    R² >= {r2_target}: {'[OK] PASSED' if r2_met else '[FAIL] NEEDS IMPROVEMENT'}")
    print(f"    RMSE <= {rmse_target} days: {'[OK] PASSED' if rmse_met else '[FAIL] NEEDS IMPROVEMENT'}")
    
    print("\n" + "="*70)
    print("  Ready to run API: python -m uvicorn api.app:app --reload")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()

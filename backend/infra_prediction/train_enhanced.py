"""
Enhanced Training Script for Tamil Nadu Infrastructure Prediction System
Includes advanced optimization, larger datasets, and ensemble methods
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
from sklearn.model_selection import train_test_split
from sklearn.ensemble import StackingRegressor, VotingRegressor
from sklearn.linear_model import Ridge
import lightgbm as lgb
import xgboost as xgb
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor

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
        logging.FileHandler('training_enhanced.log')
    ]
)
logger = logging.getLogger(__name__)


class EnhancedDataGenerator:
    """Enhanced synthetic data generator with more realistic patterns"""
    
    def __init__(self, random_state=42):
        self.random_state = random_state
        self.base_generator = SyntheticDataGenerator(random_state=random_state)
        np.random.seed(random_state)
    
    def generate_enhanced_dataset(self, n_samples=5000):
        """Generate larger, more diverse dataset"""
        logger.info(f"Generating enhanced dataset with {n_samples} samples...")
        
        # Generate base data
        df = self.base_generator.generate_bridge_data(n_samples=n_samples)
        
        # Add more realistic variations
        df = self._add_seasonal_patterns(df)
        df = self._add_regional_variations(df)
        df = self._add_maintenance_history(df)
        df = self._add_weather_events(df)
        
        logger.info(f"[OK] Enhanced dataset generated: {len(df)} samples")
        return df
    
    def _add_seasonal_patterns(self, df):
        """Add seasonal maintenance patterns"""
        # Monsoon season affects maintenance timing
        df['Monsoon_Factor'] = np.random.choice([0.8, 1.0, 1.2], size=len(df), p=[0.3, 0.4, 0.3])
        return df
    
    def _add_regional_variations(self, df):
        """Add regional infrastructure quality variations"""
        # Different regions have different maintenance standards
        df['Regional_Quality_Index'] = np.random.uniform(0.7, 1.0, size=len(df))
        return df
    
    def _add_maintenance_history(self, df):
        """Add maintenance history features"""
        df['Previous_Maintenance_Count'] = np.random.poisson(lam=3, size=len(df))
        df['Average_Maintenance_Interval'] = np.random.uniform(180, 540, size=len(df))
        return df
    
    def _add_weather_events(self, df):
        """Add extreme weather event impacts"""
        df['Flood_Events_Last_Year'] = np.random.poisson(lam=0.5, size=len(df))
        df['Cyclone_Exposure'] = np.random.choice([0, 1], size=len(df), p=[0.85, 0.15])
        return df


class AdvancedFeatureEngineer:
    """Advanced feature engineering on top of base features"""
    
    def __init__(self, base_engineer):
        self.base_engineer = base_engineer
    
    def create_advanced_features(self, df):
        """Create advanced interaction and polynomial features"""
        logger.info("Creating advanced features...")
        
        # Start with base features
        df_features = self.base_engineer.engineer_all_features(df)
        
        # Add interaction features
        if 'Infrastructure_Age' in df_features.columns and 'Traffic_Intensity' in df_features.columns:
            df_features['Age_Traffic_Interaction'] = (
                df_features['Infrastructure_Age'] * df_features['Traffic_Intensity']
            )
        
        if 'Condition_Risk' in df_features.columns and 'Environmental_Stress_Score' in df_features.columns:
            df_features['Condition_Environment_Risk'] = (
                df_features['Condition_Risk'] * df_features['Environmental_Stress_Score']
            )
        
        # Add polynomial features for key variables
        if 'Infrastructure_Age' in df_features.columns:
            df_features['Age_Squared'] = df_features['Infrastructure_Age'] ** 2
            df_features['Age_Cubed'] = df_features['Infrastructure_Age'] ** 3
        
        if 'Current_Condition_Index' in df_features.columns:
            df_features['Condition_Squared'] = df_features['Current_Condition_Index'] ** 2
        
        # Add ratio features
        if 'Days_Since_Maintenance' in df_features.columns and 'Infrastructure_Age' in df_features.columns:
            df_features['Maintenance_Age_Ratio'] = (
                df_features['Days_Since_Maintenance'] / (df_features['Infrastructure_Age'] + 1)
            )
        
        logger.info(f"[OK] Advanced features created: {len(df_features.columns)} total features")
        return df_features


class EnsembleModelTrainer:
    """Train ensemble models for better performance"""
    
    def __init__(self, random_state=42):
        self.random_state = random_state
        self.models = {}
        self.ensemble_model = None
    
    def train_ensemble(self, X_train, y_train, X_val, y_val, optimize=True, n_trials=100):
        """Train ensemble of models"""
        logger.info("Training ensemble models...")
        
        # Initialize base trainer
        base_trainer = ModelTrainer(random_state=self.random_state)
        
        # Train individual models with optimization
        logger.info("Training LightGBM...")
        lgb_model = base_trainer.train_lightgbm(
            X_train, y_train, X_val, y_val,
            n_trials=n_trials if optimize else 10,
            optimize=optimize
        )
        self.models['lightgbm'] = lgb_model
        
        logger.info("Training XGBoost...")
        xgb_model = base_trainer.train_xgboost(
            X_train, y_train, X_val, y_val,
            n_trials=n_trials // 2 if optimize else 5,
            optimize=optimize
        )
        self.models['xgboost'] = xgb_model
        
        logger.info("Training Random Forest...")
        rf_model = base_trainer.train_random_forest(X_train, y_train)
        self.models['random_forest'] = rf_model
        
        logger.info("Training Gradient Boosting...")
        gb_model = GradientBoostingRegressor(
            n_estimators=200,
            max_depth=8,
            learning_rate=0.05,
            random_state=self.random_state
        )
        gb_model.fit(X_train, y_train)
        self.models['gradient_boosting'] = gb_model
        
        # Create voting ensemble
        logger.info("Creating voting ensemble...")
        self.ensemble_model = VotingRegressor(
            estimators=[
                ('lgb', lgb_model),
                ('xgb', xgb_model),
                ('rf', rf_model),
                ('gb', gb_model)
            ],
            weights=[0.4, 0.3, 0.15, 0.15]  # LightGBM gets highest weight
        )
        self.ensemble_model.fit(X_train, y_train)
        
        logger.info("[OK] Ensemble model trained")
        return base_trainer
    
    def evaluate_all_models(self, X_test, y_test):
        """Evaluate all models including ensemble"""
        from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
        
        results = {}
        
        for name, model in self.models.items():
            y_pred = model.predict(X_test)
            results[name] = {
                'r2_score': r2_score(y_test, y_pred),
                'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
                'mae': mean_absolute_error(y_test, y_pred)
            }
        
        # Evaluate ensemble
        y_pred_ensemble = self.ensemble_model.predict(X_test)
        results['ensemble'] = {
            'r2_score': r2_score(y_test, y_pred_ensemble),
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred_ensemble)),
            'mae': mean_absolute_error(y_test, y_pred_ensemble)
        }
        
        return results


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Enhanced Training for Infrastructure Maintenance Prediction'
    )
    
    parser.add_argument(
        '--samples', type=int, default=5000,
        help='Number of samples to generate (default: 5000)'
    )
    parser.add_argument(
        '--optimize', action='store_true',
        help='Run hyperparameter optimization (recommended)'
    )
    parser.add_argument(
        '--n-trials', type=int, default=100,
        help='Number of Optuna optimization trials (default: 100)'
    )
    parser.add_argument(
        '--use-ensemble', action='store_true',
        help='Train ensemble model (recommended for best performance)'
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
    """Enhanced training pipeline"""
    args = parse_args()
    
    print("\n" + "="*70)
    print("  ENHANCED TAMIL NADU INFRASTRUCTURE PREDICTION MODEL")
    print("  Version 2.0.0 - Advanced Training Pipeline")
    print("="*70 + "\n")
    
    start_time = datetime.now()
    
    # Create output directories
    os.makedirs(args.output_dir, exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('results/shap_plots', exist_ok=True)
    
    # =========================================================================
    # PHASE 1: ENHANCED DATA GENERATION
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 1: ENHANCED DATA GENERATION")
    print("-"*50)
    
    with Timer("Enhanced Data Generation"):
        generator = EnhancedDataGenerator(random_state=42)
        df = generator.generate_enhanced_dataset(n_samples=args.samples)
        
        # Save enhanced data
        df.to_csv('data/processed/enhanced_training_data.csv', index=False)
        logger.info("[OK] Enhanced data saved")
    
    # Print data summary
    loader = DataLoader()
    loader.data = df
    loader.print_data_summary()
    
    # =========================================================================
    # PHASE 2: ADVANCED PREPROCESSING
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 2: ADVANCED PREPROCESSING")
    print("-"*50)
    
    with Timer("Preprocessing"):
        preprocessor = DataPreprocessor()
        preprocessor.fit(df)
        
        df_clean = preprocessor.handle_missing_values(df, strategy='smart')
        df_clean = preprocessor.remove_duplicates(df_clean)
        df_clean = preprocessor.handle_outliers(df_clean, method='clip')
        
        logger.info(f"[OK] Data cleaned: {len(df_clean)} records")
    
    # =========================================================================
    # PHASE 3: ADVANCED FEATURE ENGINEERING
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 3: ADVANCED FEATURE ENGINEERING")
    print("-"*50)
    
    with Timer("Advanced Feature Engineering"):
        base_engineer = FeatureEngineer(current_year=2025)
        advanced_engineer = AdvancedFeatureEngineer(base_engineer)
        df_features = advanced_engineer.create_advanced_features(df_clean)
        
        # Print feature count
        print(f"\n  Total Features Created: {len(df_features.columns)}")
    
    # =========================================================================
    # PHASE 4: DATA PREPARATION
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 4: DATA PREPARATION")
    print("-"*50)
    
    with Timer("Data Preparation"):
        target_col = 'Days_Until_Maintenance'
        exclude_cols = [
            target_col, 'Bridge_ID', 'Last_Inspection_Date', 'Last_Maintenance_Date',
            'District', 'Age_Category', 'Condition_Category', 'Traffic_Category',
            'Rainfall_Category', 'Capacity_Category', 'Risk_Category'
        ]
        
        feature_cols = [
            col for col in df_features.columns 
            if col not in exclude_cols and df_features[col].dtype in ['int64', 'float64']
        ]
        
        X = df_features[feature_cols]
        y = df_features[target_col]
        
        logger.info(f"[OK] Features: {len(feature_cols)}")
        logger.info(f"[OK] Samples: {len(X)}")
        
        # Save feature names
        joblib.dump(feature_cols, os.path.join(args.output_dir, 'feature_names_enhanced.pkl'))
    
    # =========================================================================
    # PHASE 5: ENHANCED MODEL TRAINING
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 5: ENHANCED MODEL TRAINING")
    print("-"*50)
    
    # Split data
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=0.15, random_state=42
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=0.176, random_state=42  # 0.176 * 0.85 ≈ 0.15
    )
    
    print(f"\n  Training samples: {len(X_train)}")
    print(f"  Validation samples: {len(X_val)}")
    print(f"  Test samples: {len(X_test)}")
    
    if args.use_ensemble:
        # Train ensemble
        with Timer("Ensemble Training"):
            ensemble_trainer = EnsembleModelTrainer(random_state=42)
            base_trainer = ensemble_trainer.train_ensemble(
                X_train, y_train, X_val, y_val,
                optimize=args.optimize,
                n_trials=args.n_trials
            )
        
        # Evaluate all models
        print("\n" + "-"*50)
        print("PHASE 6: MODEL EVALUATION")
        print("-"*50)
        
        results = ensemble_trainer.evaluate_all_models(X_test, y_test)
        
        print("\n  Model Performance Comparison:")
        print("  " + "-"*60)
        print(f"  {'Model':<20} {'R² Score':<12} {'RMSE':<12} {'MAE':<12}")
        print("  " + "-"*60)
        
        for model_name, metrics in results.items():
            print(f"  {model_name:<20} {metrics['r2_score']:<12.4f} "
                  f"{metrics['rmse']:<12.2f} {metrics['mae']:<12.2f}")
        
        print("  " + "-"*60)
        
        # Save ensemble model
        best_model = ensemble_trainer.ensemble_model
        best_model_name = 'ensemble'
        best_metrics = results['ensemble']
        
        joblib.dump(best_model, os.path.join(args.output_dir, 'ensemble_model.pkl'))
        joblib.dump(ensemble_trainer.models['lightgbm'], 
                   os.path.join(args.output_dir, 'lightgbm_model_enhanced.pkl'))
        
    else:
        # Train single best model
        with Timer("Model Training"):
            trainer = ModelTrainer(random_state=42)
            best_model = trainer.train_lightgbm(
                X_train, y_train, X_val, y_val,
                n_trials=args.n_trials if args.optimize else 10,
                optimize=args.optimize
            )
        
        # Evaluate
        print("\n" + "-"*50)
        print("PHASE 6: MODEL EVALUATION")
        print("-"*50)
        
        best_metrics = trainer.evaluate_model(best_model, X_test, y_test, 'LightGBM')
        best_model_name = 'lightgbm'
        
        joblib.dump(best_model, os.path.join(args.output_dir, 'lightgbm_model_enhanced.pkl'))
    
    # =========================================================================
    # PHASE 7: SHAP ANALYSIS
    # =========================================================================
    if not args.skip_shap:
        print("\n" + "-"*50)
        print("PHASE 7: SHAP ANALYSIS")
        print("-"*50)
        
        with Timer("SHAP Analysis"):
            shap_sample_size = min(500, len(X_test))
            X_shap = X_test.iloc[:shap_sample_size]
            
            # Use LightGBM model for SHAP (works best)
            shap_model = ensemble_trainer.models['lightgbm'] if args.use_ensemble else best_model
            
            explainer = ModelExplainer(shap_model, X_shap, feature_names=list(X.columns))
            explainer.generate_all_plots(output_dir='results/shap_plots/')
            
            joblib.dump(explainer, os.path.join(args.output_dir, 'explainer_enhanced.pkl'))
    
    # =========================================================================
    # PHASE 8: SAVE ARTIFACTS
    # =========================================================================
    print("\n" + "-"*50)
    print("PHASE 8: SAVING ARTIFACTS")
    print("-"*50)
    
    with Timer("Saving Artifacts"):
        preprocessor.save_preprocessor(os.path.join(args.output_dir, 'preprocessor_enhanced.pkl'))
        
        metadata = {
            'training_date': datetime.now().isoformat(),
            'version': '2.0.0',
            'samples': len(df),
            'features': len(feature_cols),
            'feature_names': feature_cols,
            'best_model': best_model_name,
            'metrics': {
                'r2_score': float(best_metrics['r2_score']),
                'rmse': float(best_metrics['rmse']),
                'mae': float(best_metrics['mae'])
            },
            'optimization': {
                'enabled': args.optimize,
                'n_trials': args.n_trials if args.optimize else 'N/A'
            },
            'ensemble': args.use_ensemble
        }
        save_json(metadata, os.path.join(args.output_dir, 'training_metadata_enhanced.json'))
    
    # =========================================================================
    # SUMMARY
    # =========================================================================
    print("\n" + "="*70)
    print("  ENHANCED TRAINING COMPLETE")
    print("="*70)
    
    elapsed_time = (datetime.now() - start_time).total_seconds()
    
    print(f"\n  Total Training Time: {elapsed_time:.1f} seconds ({elapsed_time/60:.1f} minutes)")
    print(f"\n  Best Model: {best_model_name.upper()}")
    print(f"    - R² Score: {best_metrics['r2_score']:.4f}")
    print(f"    - RMSE: {best_metrics['rmse']:.2f} days")
    print(f"    - MAE: {best_metrics['mae']:.2f} days")
    
    print(f"\n  Dataset Size: {len(df):,} samples")
    print(f"  Features: {len(feature_cols)} features")
    
    # Performance targets check
    print("\n  Performance Targets:")
    r2_target = 0.82
    rmse_target = 25
    mae_target = 18
    
    r2_met = best_metrics['r2_score'] >= r2_target
    rmse_met = best_metrics['rmse'] <= rmse_target
    mae_met = best_metrics['mae'] <= mae_target
    
    print(f"    R² >= {r2_target}: {'[OK] PASSED' if r2_met else '[!] NEEDS IMPROVEMENT'} "
          f"({best_metrics['r2_score']:.4f})")
    print(f"    RMSE <= {rmse_target} days: {'[OK] PASSED' if rmse_met else '[!] NEEDS IMPROVEMENT'} "
          f"({best_metrics['rmse']:.2f})")
    print(f"    MAE <= {mae_target} days: {'[OK] PASSED' if mae_met else '[!] NEEDS IMPROVEMENT'} "
          f"({best_metrics['mae']:.2f})")
    
    if r2_met and rmse_met and mae_met:
        print("\n  [SUCCESS] All performance targets met!")
    else:
        print("\n  [INFO] Consider running with --optimize and --use-ensemble for better results")
    
    print(f"\n  Models saved to: {args.output_dir}/")
    print(f"  SHAP plots saved to: results/shap_plots/")
    
    print("\n" + "="*70)
    print("  Ready to deploy! Update API to use enhanced models.")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()

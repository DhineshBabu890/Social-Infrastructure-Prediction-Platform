"""
Model Training Module for Tamil Nadu Infrastructure Prediction System
Implements LightGBM, XGBoost, Random Forest, and Ensemble models
with hyperparameter optimization using Optuna
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.metrics import (
    mean_squared_error, mean_absolute_error, r2_score,
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
import lightgbm as lgb
import xgboost as xgb
import optuna
from optuna.samplers import TPESampler
import joblib
import os
import logging
import warnings

warnings.filterwarnings('ignore')
optuna.logging.set_verbosity(optuna.logging.WARNING)
logger = logging.getLogger(__name__)


class ModelTrainer:
    """
    Training and optimization of multiple ML models for infrastructure prediction
    
    Supports:
    - LightGBM (primary model)
    - XGBoost (secondary model)
    - Random Forest (baseline)
    - Ensemble methods
    - Hyperparameter optimization with Optuna
    """
    
    def __init__(self, config: Dict = None, random_state: int = 42):
        """
        Initialize ModelTrainer
        
        Args:
            config: Configuration dictionary
            random_state: Random seed for reproducibility
        """
        self.config = config or {}
        self.random_state = random_state
        self.models = {}
        self.best_params = {}
        self.metrics = {}
        self.feature_importance = {}
        self.cv_scores = {}
        
    def split_data(self, X: pd.DataFrame, y: pd.Series,
                   test_size: float = 0.15, val_size: float = 0.15) -> Tuple:
        """
        Split data into train, validation, and test sets
        
        Args:
            X: Features DataFrame
            y: Target Series
            test_size: Proportion for test set
            val_size: Proportion for validation set
            
        Returns:
            Tuple of (X_train, X_val, X_test, y_train, y_val, y_test)
        """
        # First split: (train + val) vs test
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=test_size, random_state=self.random_state
        )
        
        # Second split: train vs validation
        val_ratio = val_size / (1 - test_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_ratio, random_state=self.random_state
        )
        
        logger.info(f"[OK] Data split:")
        logger.info(f"  Train: {len(X_train)} samples ({len(X_train)/(len(X))*100:.1f}%)")
        logger.info(f"  Validation: {len(X_val)} samples ({len(X_val)/(len(X))*100:.1f}%)")
        logger.info(f"  Test: {len(X_test)} samples ({len(X_test)/(len(X))*100:.1f}%)")
        
        return X_train, X_val, X_test, y_train, y_val, y_test
    
    def train_lightgbm(self, X_train: pd.DataFrame, y_train: pd.Series,
                       X_val: pd.DataFrame, y_val: pd.Series,
                       n_trials: int = 50, optimize: bool = True) -> lgb.LGBMRegressor:
        """
        Train LightGBM model with optional hyperparameter optimization
        
        Args:
            X_train: Training features
            y_train: Training target
            X_val: Validation features
            y_val: Validation target
            n_trials: Number of Optuna trials
            optimize: Whether to run hyperparameter optimization
            
        Returns:
            Trained LightGBM model
        """
        logger.info("Training LightGBM model...")
        
        if optimize:
            def objective(trial):
                params = {
                    'num_leaves': trial.suggest_int('num_leaves', 20, 150),
                    'max_depth': trial.suggest_int('max_depth', 3, 12),
                    'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.1, log=True),
                    'min_child_samples': trial.suggest_int('min_child_samples', 5, 50),
                    'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                    'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                    'reg_alpha': trial.suggest_float('reg_alpha', 0.0, 10.0),
                    'reg_lambda': trial.suggest_float('reg_lambda', 0.0, 10.0),
                }
                
                model = lgb.LGBMRegressor(
                    n_estimators=1000,
                    random_state=self.random_state,
                    verbose=-1,
                    **params
                )
                
                model.fit(
                    X_train, y_train,
                    eval_set=[(X_val, y_val)],
                    callbacks=[lgb.early_stopping(50, verbose=False)]
                )
                
                y_pred = model.predict(X_val)
                rmse = np.sqrt(mean_squared_error(y_val, y_pred))
                return rmse
            
            # Run optimization
            study = optuna.create_study(
                direction='minimize',
                sampler=TPESampler(seed=self.random_state)
            )
            study.optimize(objective, n_trials=n_trials, show_progress_bar=True)
            
            best_params = study.best_params
            logger.info(f"[OK] Best RMSE: {study.best_value:.4f}")
            logger.info(f"[OK] Best params: {best_params}")
            
        else:
            best_params = {
                'num_leaves': 50,
                'max_depth': 8,
                'learning_rate': 0.05,
                'min_child_samples': 20,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'reg_alpha': 1.0,
                'reg_lambda': 1.0
            }
        
        # Train final model
        final_model = lgb.LGBMRegressor(
            n_estimators=1000,
            random_state=self.random_state,
            verbose=-1,
            **best_params
        )
        
        final_model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            callbacks=[lgb.early_stopping(50, verbose=False)]
        )
        
        self.models['lightgbm'] = final_model
        self.best_params['lightgbm'] = best_params
        
        # Store feature importance
        self.feature_importance['lightgbm'] = pd.DataFrame({
            'feature': X_train.columns,
            'importance': final_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        logger.info("[OK] LightGBM training complete")
        return final_model
    
    def train_xgboost(self, X_train: pd.DataFrame, y_train: pd.Series,
                      X_val: pd.DataFrame, y_val: pd.Series,
                      n_trials: int = 30, optimize: bool = True) -> xgb.XGBRegressor:
        """
        Train XGBoost model with optional hyperparameter optimization
        
        Args:
            X_train: Training features
            y_train: Training target
            X_val: Validation features
            y_val: Validation target
            n_trials: Number of Optuna trials
            optimize: Whether to run hyperparameter optimization
            
        Returns:
            Trained XGBoost model
        """
        logger.info("Training XGBoost model...")
        
        if optimize:
            def objective(trial):
                params = {
                    'max_depth': trial.suggest_int('max_depth', 3, 10),
                    'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.1, log=True),
                    'n_estimators': trial.suggest_int('n_estimators', 100, 500),
                    'min_child_weight': trial.suggest_int('min_child_weight', 1, 10),
                    'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                    'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                    'gamma': trial.suggest_float('gamma', 0, 5),
                    'reg_alpha': trial.suggest_float('reg_alpha', 0, 10),
                    'reg_lambda': trial.suggest_float('reg_lambda', 0, 10)
                }
                
                model = xgb.XGBRegressor(
                    random_state=self.random_state,
                    verbosity=0,
                    **params
                )
                
                model.fit(
                    X_train, y_train,
                    eval_set=[(X_val, y_val)],
                    verbose=False
                )
                
                y_pred = model.predict(X_val)
                rmse = np.sqrt(mean_squared_error(y_val, y_pred))
                return rmse
            
            study = optuna.create_study(
                direction='minimize',
                sampler=TPESampler(seed=self.random_state)
            )
            study.optimize(objective, n_trials=n_trials, show_progress_bar=True)
            
            best_params = study.best_params
            logger.info(f"[OK] Best RMSE: {study.best_value:.4f}")
            
        else:
            best_params = {
                'max_depth': 6,
                'learning_rate': 0.05,
                'n_estimators': 200,
                'min_child_weight': 3,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'gamma': 0.1,
                'reg_alpha': 1.0,
                'reg_lambda': 1.0
            }
        
        final_model = xgb.XGBRegressor(
            random_state=self.random_state,
            verbosity=0,
            **best_params
        )
        
        final_model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            verbose=False
        )
        
        self.models['xgboost'] = final_model
        self.best_params['xgboost'] = best_params
        
        self.feature_importance['xgboost'] = pd.DataFrame({
            'feature': X_train.columns,
            'importance': final_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        logger.info("[OK] XGBoost training complete")
        return final_model
    
    def train_random_forest(self, X_train: pd.DataFrame, y_train: pd.Series,
                            n_estimators: int = 200, max_depth: int = 15) -> RandomForestRegressor:
        """
        Train Random Forest baseline model
        
        Args:
            X_train: Training features
            y_train: Training target
            n_estimators: Number of trees
            max_depth: Maximum tree depth
            
        Returns:
            Trained Random Forest model
        """
        logger.info("Training Random Forest model...")
        
        model = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=self.random_state,
            n_jobs=-1
        )
        
        model.fit(X_train, y_train)
        
        self.models['random_forest'] = model
        self.best_params['random_forest'] = {
            'n_estimators': n_estimators,
            'max_depth': max_depth
        }
        
        self.feature_importance['random_forest'] = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        logger.info("[OK] Random Forest training complete")
        return model
    
    def evaluate_model(self, model, X_test: pd.DataFrame, y_test: pd.Series,
                       model_name: str) -> Dict[str, float]:
        """
        Evaluate model performance on test set
        
        Args:
            model: Trained model
            X_test: Test features
            y_test: Test target
            model_name: Name of the model
            
        Returns:
            Dictionary of evaluation metrics
        """
        y_pred = model.predict(X_test)
        
        metrics = {
            'r2_score': r2_score(y_test, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
            'mae': mean_absolute_error(y_test, y_pred),
            'mape': np.mean(np.abs((y_test - y_pred) / np.maximum(y_test, 1))) * 100
        }
        
        self.metrics[model_name] = metrics
        
        # Print results
        print(f"\n{'='*50}")
        print(f"  {model_name.upper()} EVALUATION")
        print(f"{'='*50}")
        print(f"  R² Score:  {metrics['r2_score']:.4f}")
        print(f"  RMSE:      {metrics['rmse']:.2f} days")
        print(f"  MAE:       {metrics['mae']:.2f} days")
        print(f"  MAPE:      {metrics['mape']:.2f}%")
        print(f"{'='*50}")
        
        return metrics
    
    def cross_validate(self, model, X: pd.DataFrame, y: pd.Series,
                       model_name: str, n_folds: int = 5) -> Dict[str, float]:
        """
        Perform k-fold cross-validation
        
        Args:
            model: Model to validate
            X: Features
            y: Target
            model_name: Name of the model
            n_folds: Number of CV folds
            
        Returns:
            Dictionary of CV metrics
        """
        logger.info(f"Running {n_folds}-fold cross-validation for {model_name}...")
        
        kf = KFold(n_splits=n_folds, shuffle=True, random_state=self.random_state)
        
        scores = {
            'r2': [],
            'rmse': [],
            'mae': []
        }
        
        for fold, (train_idx, val_idx) in enumerate(kf.split(X)):
            X_train_fold = X.iloc[train_idx]
            X_val_fold = X.iloc[val_idx]
            y_train_fold = y.iloc[train_idx]
            y_val_fold = y.iloc[val_idx]
            
            # Clone and fit model
            if hasattr(model, 'get_params'):
                model_clone = model.__class__(**model.get_params())
            else:
                model_clone = model
            
            model_clone.fit(X_train_fold, y_train_fold)
            y_pred = model_clone.predict(X_val_fold)
            
            scores['r2'].append(r2_score(y_val_fold, y_pred))
            scores['rmse'].append(np.sqrt(mean_squared_error(y_val_fold, y_pred)))
            scores['mae'].append(mean_absolute_error(y_val_fold, y_pred))
        
        cv_results = {
            'r2_mean': np.mean(scores['r2']),
            'r2_std': np.std(scores['r2']),
            'rmse_mean': np.mean(scores['rmse']),
            'rmse_std': np.std(scores['rmse']),
            'mae_mean': np.mean(scores['mae']),
            'mae_std': np.std(scores['mae'])
        }
        
        self.cv_scores[model_name] = cv_results
        
        print(f"\n{model_name} Cross-Validation Results ({n_folds} folds):")
        print(f"  R²:   {cv_results['r2_mean']:.4f} ± {cv_results['r2_std']:.4f}")
        print(f"  RMSE: {cv_results['rmse_mean']:.2f} ± {cv_results['rmse_std']:.2f}")
        print(f"  MAE:  {cv_results['mae_mean']:.2f} ± {cv_results['mae_std']:.2f}")
        
        return cv_results
    
    def create_ensemble_predictor(self, weights: Dict[str, float] = None) -> callable:
        """
        Create weighted ensemble predictor
        
        Args:
            weights: Dictionary of model weights
            
        Returns:
            Ensemble prediction function
        """
        if weights is None:
            weights = {
                'lightgbm': 0.5,
                'xgboost': 0.3,
                'random_forest': 0.2
            }
        
        # Normalize weights
        total = sum(weights.values())
        weights = {k: v/total for k, v in weights.items()}
        
        def predict(X):
            predictions = np.zeros(len(X))
            for model_name, weight in weights.items():
                if model_name in self.models:
                    predictions += weight * self.models[model_name].predict(X)
            return predictions
        
        logger.info(f"[OK] Ensemble predictor created with weights: {weights}")
        return predict
    
    def get_feature_importance(self, model_name: str = 'lightgbm',
                               top_n: int = 20) -> pd.DataFrame:
        """
        Get feature importance for specified model
        
        Args:
            model_name: Name of the model
            top_n: Number of top features
            
        Returns:
            DataFrame of feature importance
        """
        if model_name not in self.feature_importance:
            raise ValueError(f"No feature importance for model: {model_name}")
        
        return self.feature_importance[model_name].head(top_n)
    
    def compare_models(self) -> pd.DataFrame:
        """
        Compare all trained models
        
        Returns:
            DataFrame comparing model metrics
        """
        if not self.metrics:
            raise ValueError("No models have been evaluated yet")
        
        comparison = pd.DataFrame(self.metrics).T
        comparison = comparison.round(4)
        
        print("\n" + "="*60)
        print("  MODEL COMPARISON")
        print("="*60)
        print(comparison.to_string())
        print("="*60)
        
        return comparison
    
    def save_models(self, output_dir: str = 'models/') -> None:
        """
        Save all trained models to disk
        
        Args:
            output_dir: Output directory
        """
        os.makedirs(output_dir, exist_ok=True)
        
        for model_name, model in self.models.items():
            filepath = os.path.join(output_dir, f'{model_name}_model.pkl')
            joblib.dump(model, filepath)
            logger.info(f"[OK] Saved: {filepath}")
        
        # Save best parameters
        params_path = os.path.join(output_dir, 'best_params.pkl')
        joblib.dump(self.best_params, params_path)
        
        # Save metrics
        metrics_path = os.path.join(output_dir, 'model_metrics.pkl')
        joblib.dump(self.metrics, metrics_path)
        
        logger.info(f"[OK] All models saved to {output_dir}")
    
    def load_models(self, input_dir: str = 'models/') -> None:
        """
        Load trained models from disk
        
        Args:
            input_dir: Input directory
        """
        for model_name in ['lightgbm', 'xgboost', 'random_forest']:
            filepath = os.path.join(input_dir, f'{model_name}_model.pkl')
            if os.path.exists(filepath):
                self.models[model_name] = joblib.load(filepath)
                logger.info(f"[OK] Loaded: {filepath}")
        
        params_path = os.path.join(input_dir, 'best_params.pkl')
        if os.path.exists(params_path):
            self.best_params = joblib.load(params_path)
        
        metrics_path = os.path.join(input_dir, 'model_metrics.pkl')
        if os.path.exists(metrics_path):
            self.metrics = joblib.load(metrics_path)


class ClassificationTrainer(ModelTrainer):
    """
    Extension for classification models (urgency level prediction)
    """
    
    def train_classifier(self, X_train: pd.DataFrame, y_train: pd.Series,
                         X_val: pd.DataFrame, y_val: pd.Series,
                         model_type: str = 'lightgbm') -> Any:
        """
        Train classification model for urgency level prediction
        
        Args:
            X_train: Training features
            y_train: Training labels
            X_val: Validation features
            y_val: Validation labels
            model_type: 'lightgbm' or 'xgboost'
            
        Returns:
            Trained classifier
        """
        logger.info(f"Training {model_type} classifier...")
        
        if model_type == 'lightgbm':
            model = lgb.LGBMClassifier(
                n_estimators=500,
                learning_rate=0.05,
                max_depth=8,
                num_leaves=50,
                random_state=self.random_state,
                verbose=-1
            )
        else:
            model = xgb.XGBClassifier(
                n_estimators=500,
                learning_rate=0.05,
                max_depth=6,
                random_state=self.random_state,
                verbosity=0
            )
        
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            verbose=False
        )
        
        self.models[f'{model_type}_classifier'] = model
        
        # Evaluate
        y_pred = model.predict(X_val)
        accuracy = accuracy_score(y_val, y_pred)
        
        logger.info(f"[OK] {model_type} classifier trained - Accuracy: {accuracy:.4f}")
        
        return model
    
    def evaluate_classifier(self, model, X_test: pd.DataFrame, y_test: pd.Series,
                            model_name: str) -> Dict:
        """
        Evaluate classification model
        
        Args:
            model: Trained classifier
            X_test: Test features
            y_test: Test labels
            model_name: Name of the model
            
        Returns:
            Dictionary of classification metrics
        """
        y_pred = model.predict(X_test)
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision_macro': precision_score(y_test, y_pred, average='macro', zero_division=0),
            'recall_macro': recall_score(y_test, y_pred, average='macro', zero_division=0),
            'f1_macro': f1_score(y_test, y_pred, average='macro', zero_division=0)
        }
        
        print(f"\n{model_name} Classification Report:")
        print(classification_report(y_test, y_pred, zero_division=0))
        
        return metrics


if __name__ == "__main__":
    # Test model training
    print("Testing ModelTrainer...")
    
    # Create sample data
    np.random.seed(42)
    n_samples = 500
    
    X = pd.DataFrame({
        'age': np.random.randint(1, 50, n_samples),
        'condition': np.random.uniform(30, 100, n_samples),
        'traffic': np.random.exponential(50000, n_samples),
        'rainfall': np.random.uniform(600, 2500, n_samples),
    })
    
    y = pd.Series(
        150 - X['age'] * 2 - (100 - X['condition']) * 0.8 + np.random.normal(0, 15, n_samples)
    ).clip(15, 365)
    
    # Initialize trainer
    trainer = ModelTrainer(random_state=42)
    
    # Split data
    X_train, X_val, X_test, y_train, y_val, y_test = trainer.split_data(X, y)
    
    # Train models (with reduced trials for testing)
    print("\nTraining LightGBM...")
    lgb_model = trainer.train_lightgbm(X_train, y_train, X_val, y_val, n_trials=10)
    
    print("\nTraining Random Forest...")
    rf_model = trainer.train_random_forest(X_train, y_train)
    
    # Evaluate
    print("\nEvaluating models...")
    trainer.evaluate_model(lgb_model, X_test, y_test, 'lightgbm')
    trainer.evaluate_model(rf_model, X_test, y_test, 'random_forest')
    
    # Compare
    trainer.compare_models()
    
    print("\n[OK] Model training test complete!")

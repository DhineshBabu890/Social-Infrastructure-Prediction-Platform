"""
Model Comparison Script
Compare performance between original and enhanced models
"""

import os
import sys
import joblib
import pandas as pd
import numpy as np
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data_loader import SyntheticDataGenerator
from src.preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer


def load_model_safely(path):
    """Load model if it exists"""
    if os.path.exists(path):
        return joblib.load(path)
    return None


def evaluate_model(model, X, y, model_name):
    """Evaluate a single model"""
    if model is None:
        return None
    
    try:
        y_pred = model.predict(X)
        return {
            'name': model_name,
            'r2_score': r2_score(y, y_pred),
            'rmse': np.sqrt(mean_squared_error(y, y_pred)),
            'mae': mean_absolute_error(y, y_pred),
            'mape': np.mean(np.abs((y - y_pred) / y)) * 100
        }
    except Exception as e:
        print(f"Error evaluating {model_name}: {e}")
        return None


def main():
    print("\n" + "="*70)
    print("  MODEL PERFORMANCE COMPARISON")
    print("  Original vs Enhanced Models")
    print("="*70 + "\n")
    
    # Generate test data
    print("Generating test dataset...")
    generator = SyntheticDataGenerator(random_state=123)  # Different seed for testing
    df_test = generator.generate_bridge_data(n_samples=1000)
    
    # Preprocess
    print("Preprocessing test data...")
    preprocessor = DataPreprocessor()
    preprocessor.fit(df_test)
    df_clean = preprocessor.handle_missing_values(df_test, strategy='smart')
    df_clean = preprocessor.remove_duplicates(df_clean)
    df_clean = preprocessor.handle_outliers(df_clean, method='clip')
    
    # Feature engineering
    print("Engineering features...")
    engineer = FeatureEngineer(current_year=2025)
    df_features = engineer.engineer_all_features(df_clean)
    
    # Prepare features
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
    
    X_test = df_features[feature_cols]
    y_test = df_features[target_col]
    
    print(f"Test samples: {len(X_test)}")
    print(f"Features: {len(feature_cols)}\n")
    
    # Load models
    print("Loading models...")
    models = {
        'Original LightGBM': load_model_safely('models/lightgbm_model.pkl'),
        'Original XGBoost': load_model_safely('models/xgboost_model.pkl'),
        'Original Random Forest': load_model_safely('models/random_forest_model.pkl'),
        'Enhanced LightGBM': load_model_safely('models/lightgbm_model_enhanced.pkl'),
        'Enhanced Ensemble': load_model_safely('models/ensemble_model.pkl')
    }
    
    # Evaluate all models
    print("\n" + "-"*70)
    print("EVALUATION RESULTS")
    print("-"*70 + "\n")
    
    results = []
    for name, model in models.items():
        if model is not None:
            result = evaluate_model(model, X_test, y_test, name)
            if result:
                results.append(result)
    
    if not results:
        print("No models found to compare. Please train models first.")
        return
    
    # Display results
    print(f"{'Model':<25} {'R² Score':<12} {'RMSE':<12} {'MAE':<12} {'MAPE %':<12}")
    print("-"*70)
    
    for result in results:
        print(f"{result['name']:<25} {result['r2_score']:<12.4f} "
              f"{result['rmse']:<12.2f} {result['mae']:<12.2f} {result['mape']:<12.2f}")
    
    print("-"*70)
    
    # Find best model
    best_result = max(results, key=lambda x: x['r2_score'])
    print(f"\n[BEST MODEL] {best_result['name']}")
    print(f"  R² Score: {best_result['r2_score']:.4f}")
    print(f"  RMSE: {best_result['rmse']:.2f} days")
    print(f"  MAE: {best_result['mae']:.2f} days")
    
    # Performance improvement
    if len(results) > 1:
        original_lgb = next((r for r in results if r['name'] == 'Original LightGBM'), None)
        enhanced_lgb = next((r for r in results if r['name'] == 'Enhanced LightGBM'), None)
        ensemble = next((r for r in results if r['name'] == 'Enhanced Ensemble'), None)
        
        if original_lgb and (enhanced_lgb or ensemble):
            print("\n" + "-"*70)
            print("IMPROVEMENT ANALYSIS")
            print("-"*70 + "\n")
            
            compare_model = ensemble if ensemble else enhanced_lgb
            
            r2_improvement = ((compare_model['r2_score'] - original_lgb['r2_score']) 
                            / original_lgb['r2_score'] * 100)
            rmse_improvement = ((original_lgb['rmse'] - compare_model['rmse']) 
                              / original_lgb['rmse'] * 100)
            mae_improvement = ((original_lgb['mae'] - compare_model['mae']) 
                             / original_lgb['mae'] * 100)
            
            print(f"Comparing: {compare_model['name']} vs Original LightGBM")
            print(f"  R² Score improvement: {r2_improvement:+.2f}%")
            print(f"  RMSE improvement: {rmse_improvement:+.2f}%")
            print(f"  MAE improvement: {mae_improvement:+.2f}%")
    
    # Save comparison results
    comparison_data = {
        'test_date': pd.Timestamp.now().isoformat(),
        'test_samples': len(X_test),
        'results': results
    }
    
    with open('models/comparison_results.json', 'w') as f:
        json.dump(comparison_data, f, indent=2)
    
    print("\n[OK] Comparison results saved to models/comparison_results.json")
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()

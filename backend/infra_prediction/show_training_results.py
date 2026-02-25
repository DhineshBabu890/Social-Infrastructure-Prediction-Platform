"""
Display Training Results
Shows the latest model training results in a formatted way
"""

import json
from datetime import datetime

def display_results():
    """Display training results"""
    
    # Load training metadata
    with open('models/training_metadata.json', 'r') as f:
        data = json.load(f)
    
    print("\n" + "=" * 70)
    print("  MODEL TRAINING RESULTS")
    print("=" * 70)
    
    # Training info
    training_date = data.get('training_date', 'Unknown')
    print(f"\nTraining Date: {training_date}")
    print(f"Total Samples: {data.get('samples', 'N/A')}")
    print(f"Total Features: {data.get('features', 'N/A')}")
    
    # Model performance
    print("\n" + "=" * 70)
    print("  MODEL PERFORMANCE (Test Set)")
    print("=" * 70)
    
    metrics = data.get('metrics', {})
    
    # Header
    print(f"\n{'Model':<20} {'R² Score':<12} {'RMSE (days)':<15} {'MAE (days)':<15} {'MAPE (%)':<12}")
    print("-" * 70)
    
    # Results
    for model_name, perf in metrics.items():
        r2 = perf.get('r2_score', 0)
        rmse = perf.get('rmse', 0)
        mae = perf.get('mae', 0)
        mape = perf.get('mape', 0)
        
        print(f"{model_name:<20} {r2:<12.4f} {rmse:<15.2f} {mae:<15.2f} {mape:<12.2f}")
    
    # Best model
    print("\n" + "=" * 70)
    best_model = max(metrics.items(), key=lambda x: x[1]['r2_score'])
    print(f"  BEST MODEL: {best_model[0]}")
    print(f"  R² Score: {best_model[1]['r2_score']:.4f}")
    print(f"  RMSE: {best_model[1]['rmse']:.2f} days")
    print(f"  MAE: {best_model[1]['mae']:.2f} days")
    print("=" * 70)
    
    # Cross-validation results
    cv_scores = data.get('cv_scores', {})
    if cv_scores:
        print("\n" + "=" * 70)
        print("  CROSS-VALIDATION RESULTS (5-Fold)")
        print("=" * 70)
        
        for model_name, cv_perf in cv_scores.items():
            print(f"\n{model_name}:")
            print(f"  R² Score: {cv_perf.get('r2_mean', 0):.4f} ± {cv_perf.get('r2_std', 0):.4f}")
            print(f"  RMSE: {cv_perf.get('rmse_mean', 0):.2f} ± {cv_perf.get('rmse_std', 0):.2f} days")
            print(f"  MAE: {cv_perf.get('mae_mean', 0):.2f} ± {cv_perf.get('mae_std', 0):.2f} days")
    
    # Performance targets
    print("\n" + "=" * 70)
    print("  PERFORMANCE TARGETS")
    print("=" * 70)
    
    best_rmse = min(perf['rmse'] for perf in metrics.values())
    best_r2 = max(perf['r2_score'] for perf in metrics.values())
    
    rmse_status = "[OK] PASSED" if best_rmse <= 25 else "[FAIL] NOT MET"
    r2_status = "[OK] PASSED" if best_r2 >= 0.82 else "[WARNING] NEEDS IMPROVEMENT"
    
    print(f"\nRMSE <= 25 days: {rmse_status} (Current: {best_rmse:.2f} days)")
    print(f"R² >= 0.82: {r2_status} (Current: {best_r2:.4f})")
    
    # Model files
    print("\n" + "=" * 70)
    print("  SAVED MODEL FILES")
    print("=" * 70)
    
    import os
    model_files = [f for f in os.listdir('models') if f.endswith('.pkl')]
    print(f"\nTotal files: {len(model_files)}")
    print("\nKey models:")
    for model in ['lightgbm_model.pkl', 'xgboost_model.pkl', 'random_forest_model.pkl']:
        if model in model_files:
            size = os.path.getsize(f'models/{model}') / 1024
            print(f"  [OK] {model:<30} ({size:.1f} KB)")
    
    # Feature importance
    print("\n" + "=" * 70)
    print("  TOP 10 FEATURES")
    print("=" * 70)
    
    features = data.get('feature_names', [])
    print(f"\nTotal features used: {len(features)}")
    print("\nTop features:")
    for i, feature in enumerate(features[:10], 1):
        print(f"  {i:2d}. {feature}")
    
    print("\n" + "=" * 70)
    print("  TRAINING COMPLETE!")
    print("=" * 70)
    print("\n[OK] Models saved to: models/")
    print("[OK] Ready for predictions via API")
    print("\nStart API with:")
    print("  python -m uvicorn api.app_enhanced:app --reload")
    print("\n" + "=" * 70)

if __name__ == "__main__":
    display_results()

"""
Model Interpretation Module for Tamil Nadu Infrastructure Prediction System
SHAP-based explainability and feature importance analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import matplotlib.pyplot as plt
import seaborn as sns
import shap
import logging
import os
import warnings

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

# Set matplotlib style
plt.style.use('seaborn-v0_8-whitegrid')


class ModelExplainer:
    """
    SHAP-based model explanation and interpretation
    
    Features:
    - Global feature importance (SHAP summary)
    - Local explanations (individual predictions)
    - Feature dependence analysis
    - Interactive force plots
    - Interpretation reports
    """
    
    def __init__(self, model, X_data: pd.DataFrame, feature_names: List[str] = None):
        """
        Initialize ModelExplainer
        
        Args:
            model: Trained model (LightGBM, XGBoost, or sklearn)
            X_data: Feature data for explanations
            feature_names: List of feature names
        """
        self.model = model
        self.X_data = X_data
        self.feature_names = feature_names or list(X_data.columns)
        self.explainer = None
        self.shap_values = None
        self._initialize_explainer()
    
    def _initialize_explainer(self) -> None:
        """Initialize SHAP explainer based on model type"""
        try:
            # Try TreeExplainer first (most efficient for tree-based models)
            self.explainer = shap.TreeExplainer(self.model)
            logger.info("[OK] SHAP TreeExplainer initialized")
        except Exception as e:
            try:
                # Fall back to KernelExplainer
                background = shap.sample(self.X_data, min(100, len(self.X_data)))
                self.explainer = shap.KernelExplainer(
                    self.model.predict, background
                )
                logger.info("[OK] SHAP KernelExplainer initialized")
            except Exception as e2:
                logger.error(f"Failed to initialize SHAP explainer: {e2}")
                raise
    
    def calculate_shap_values(self, X: pd.DataFrame = None) -> np.ndarray:
        """
        Calculate SHAP values for given data
        
        Args:
            X: Data to explain (uses self.X_data if None)
            
        Returns:
            SHAP values array
        """
        if X is None:
            X = self.X_data
        
        logger.info(f"Calculating SHAP values for {len(X)} samples...")
        self.shap_values = self.explainer.shap_values(X)
        
        # Handle multi-output case
        if isinstance(self.shap_values, list):
            self.shap_values = self.shap_values[0]
        
        logger.info("[OK] SHAP values calculated")
        return self.shap_values
    
    def summary_plot(self, plot_type: str = 'bar', max_display: int = 20,
                     save_path: str = None, show: bool = True) -> None:
        """
        Create SHAP summary plot
        
        Args:
            plot_type: 'bar' for importance, 'dot' for impact
            max_display: Maximum features to display
            save_path: Path to save the plot
            show: Whether to display the plot
        """
        if self.shap_values is None:
            self.calculate_shap_values()
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        shap.summary_plot(
            self.shap_values,
            self.X_data,
            feature_names=self.feature_names,
            plot_type=plot_type,
            max_display=max_display,
            show=False
        )
        
        plt.title('SHAP Feature Importance', fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"[OK] Summary plot saved to {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def beeswarm_plot(self, max_display: int = 20, save_path: str = None,
                      show: bool = True) -> None:
        """
        Create SHAP beeswarm plot showing feature impact distribution
        
        Args:
            max_display: Maximum features to display
            save_path: Path to save the plot
            show: Whether to display the plot
        """
        if self.shap_values is None:
            self.calculate_shap_values()
        
        fig, ax = plt.subplots(figsize=(12, 10))
        
        shap.summary_plot(
            self.shap_values,
            self.X_data,
            feature_names=self.feature_names,
            plot_type='dot',
            max_display=max_display,
            show=False
        )
        
        plt.title('SHAP Feature Impact Distribution', fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"[OK] Beeswarm plot saved to {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def dependence_plot(self, feature: str, interaction_feature: str = 'auto',
                        save_path: str = None, show: bool = True) -> None:
        """
        Create SHAP dependence plot for a feature
        
        Args:
            feature: Feature to analyze
            interaction_feature: Interaction feature ('auto' for automatic)
            save_path: Path to save the plot
            show: Whether to display the plot
        """
        if self.shap_values is None:
            self.calculate_shap_values()
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        shap.dependence_plot(
            feature,
            self.shap_values,
            self.X_data,
            feature_names=self.feature_names,
            interaction_index=interaction_feature,
            show=False,
            ax=ax
        )
        
        plt.title(f'SHAP Dependence: {feature}', fontsize=12, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"[OK] Dependence plot saved to {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def force_plot_single(self, instance_idx: int = 0,
                          save_path: str = None) -> shap.Explanation:
        """
        Create force plot for single prediction
        
        Args:
            instance_idx: Index of the instance to explain
            save_path: Path to save the plot
            
        Returns:
            SHAP force plot object
        """
        if self.shap_values is None:
            self.calculate_shap_values()
        
        force_plot = shap.force_plot(
            self.explainer.expected_value,
            self.shap_values[instance_idx],
            self.X_data.iloc[instance_idx],
            feature_names=self.feature_names,
            matplotlib=True,
            show=False
        )
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            logger.info(f"[OK] Force plot saved to {save_path}")
        
        return force_plot
    
    def waterfall_plot(self, instance_idx: int = 0, max_display: int = 15,
                       save_path: str = None, show: bool = True) -> None:
        """
        Create waterfall plot for single prediction
        
        Args:
            instance_idx: Index of the instance to explain
            max_display: Maximum features to display
            save_path: Path to save the plot
            show: Whether to display the plot
        """
        if self.shap_values is None:
            self.calculate_shap_values()
        
        # Create explanation object
        explanation = shap.Explanation(
            values=self.shap_values[instance_idx],
            base_values=self.explainer.expected_value,
            data=self.X_data.iloc[instance_idx].values,
            feature_names=self.feature_names
        )
        
        fig, ax = plt.subplots(figsize=(12, 8))
        shap.waterfall_plot(explanation, max_display=max_display, show=False)
        
        plt.title(f'SHAP Waterfall - Instance {instance_idx}', fontsize=12, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"[OK] Waterfall plot saved to {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def get_feature_importance(self, top_n: int = 20) -> pd.DataFrame:
        """
        Get SHAP-based feature importance
        
        Args:
            top_n: Number of top features
            
        Returns:
            DataFrame with feature importance rankings
        """
        if self.shap_values is None:
            self.calculate_shap_values()
        
        importance = pd.DataFrame({
            'feature': self.feature_names,
            'mean_abs_shap': np.abs(self.shap_values).mean(axis=0),
            'std_shap': np.std(self.shap_values, axis=0)
        })
        
        importance = importance.sort_values('mean_abs_shap', ascending=False)
        importance['rank'] = range(1, len(importance) + 1)
        
        return importance.head(top_n)
    
    def explain_prediction(self, instance_idx: int, prediction: float = None) -> Dict:
        """
        Generate comprehensive explanation for single prediction
        
        Args:
            instance_idx: Index of the instance
            prediction: Predicted value (calculated if None)
            
        Returns:
            Dictionary with explanation details
        """
        if self.shap_values is None:
            self.calculate_shap_values()
        
        if prediction is None:
            prediction = self.model.predict(self.X_data.iloc[[instance_idx]])[0]
        
        shap_vals = self.shap_values[instance_idx]
        base_value = self.explainer.expected_value
        
        # Sort features by absolute SHAP value
        feature_impacts = sorted(
            zip(self.feature_names, shap_vals, self.X_data.iloc[instance_idx].values),
            key=lambda x: abs(x[1]),
            reverse=True
        )
        
        # Separate positive and negative impacts
        positive_impacts = [(f, s, v) for f, s, v in feature_impacts if s > 0]
        negative_impacts = [(f, s, v) for f, s, v in feature_impacts if s < 0]
        
        explanation = {
            'prediction': float(prediction),
            'base_value': float(base_value),
            'total_shap_impact': float(sum(shap_vals)),
            'top_increasing_factors': [
                {'feature': f, 'shap_value': float(s), 'feature_value': float(v) if isinstance(v, (int, float)) else str(v)}
                for f, s, v in positive_impacts[:5]
            ],
            'top_decreasing_factors': [
                {'feature': f, 'shap_value': float(s), 'feature_value': float(v) if isinstance(v, (int, float)) else str(v)}
                for f, s, v in negative_impacts[:5]
            ]
        }
        
        return explanation
    
    def print_explanation(self, instance_idx: int, prediction: float = None) -> None:
        """
        Print human-readable explanation for prediction
        
        Args:
            instance_idx: Index of the instance
            prediction: Predicted value
        """
        explanation = self.explain_prediction(instance_idx, prediction)
        
        print("\n" + "="*70)
        print("  INFRASTRUCTURE MAINTENANCE PREDICTION EXPLANATION")
        print("="*70)
        print(f"\n  Predicted Days Until Maintenance: {explanation['prediction']:.1f} days")
        print(f"  Model Base Value: {explanation['base_value']:.1f} days")
        print(f"  Net SHAP Impact: {explanation['total_shap_impact']:+.1f} days")
        
        print("\n  Top Factors INCREASING Maintenance Need (sooner maintenance):")
        for factor in explanation['top_increasing_factors']:
            print(f"    ↑ {factor['feature']}: {factor['shap_value']:+.2f} days")
            print(f"      (Current value: {factor['feature_value']})")
        
        print("\n  Top Factors DECREASING Maintenance Need (can wait longer):")
        for factor in explanation['top_decreasing_factors']:
            print(f"    ↓ {factor['feature']}: {factor['shap_value']:+.2f} days")
            print(f"      (Current value: {factor['feature_value']})")
        
        print("\n" + "="*70)
    
    def generate_all_plots(self, output_dir: str = 'results/shap_plots/',
                           sample_instance: int = 0) -> None:
        """
        Generate all SHAP visualization plots
        
        Args:
            output_dir: Directory to save plots
            sample_instance: Instance index for individual plots
        """
        os.makedirs(output_dir, exist_ok=True)
        
        logger.info("Generating all SHAP plots...")
        
        # Summary bar plot
        self.summary_plot(
            plot_type='bar',
            save_path=os.path.join(output_dir, 'shap_summary_bar.png'),
            show=False
        )
        
        # Beeswarm plot
        self.beeswarm_plot(
            save_path=os.path.join(output_dir, 'shap_beeswarm.png'),
            show=False
        )
        
        # Get top features for dependence plots
        importance = self.get_feature_importance(top_n=5)
        for _, row in importance.iterrows():
            feature = row['feature']
            safe_name = feature.replace('/', '_').replace(' ', '_')
            self.dependence_plot(
                feature=feature,
                save_path=os.path.join(output_dir, f'shap_dependence_{safe_name}.png'),
                show=False
            )
        
        # Waterfall plot for sample
        self.waterfall_plot(
            instance_idx=sample_instance,
            save_path=os.path.join(output_dir, f'shap_waterfall_sample.png'),
            show=False
        )
        
        logger.info(f"[OK] All SHAP plots saved to {output_dir}")


def plot_feature_importance_comparison(importances: Dict[str, pd.DataFrame],
                                        top_n: int = 15,
                                        save_path: str = None,
                                        show: bool = True) -> None:
    """
    Compare feature importance across multiple models
    
    Args:
        importances: Dictionary of {model_name: importance_df}
        top_n: Number of top features
        save_path: Path to save plot
        show: Whether to display
    """
    fig, axes = plt.subplots(1, len(importances), figsize=(6*len(importances), 10))
    
    if len(importances) == 1:
        axes = [axes]
    
    for ax, (model_name, importance_df) in zip(axes, importances.items()):
        top_features = importance_df.head(top_n)
        
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(top_features)))
        
        ax.barh(
            range(len(top_features)),
            top_features['importance'],
            color=colors
        )
        ax.set_yticks(range(len(top_features)))
        ax.set_yticklabels(top_features['feature'])
        ax.invert_yaxis()
        ax.set_xlabel('Importance')
        ax.set_title(f'{model_name} Feature Importance', fontweight='bold')
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"[OK] Comparison plot saved to {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()


if __name__ == "__main__":
    # Test SHAP analysis
    print("Testing ModelExplainer...")
    
    import lightgbm as lgb
    
    # Create sample data and model
    np.random.seed(42)
    n_samples = 200
    
    X = pd.DataFrame({
        'Infrastructure_Age': np.random.randint(1, 50, n_samples),
        'Current_Condition_Index': np.random.uniform(40, 100, n_samples),
        'Annual_Traffic_Volume': np.random.exponential(50000, n_samples),
        'Rainfall_Annual_mm': np.random.uniform(600, 2500, n_samples),
        'Days_Since_Maintenance': np.random.randint(30, 1000, n_samples)
    })
    
    y = (150 - X['Infrastructure_Age'] * 1.5 - 
         (100 - X['Current_Condition_Index']) * 0.5 +
         np.random.normal(0, 10, n_samples)).clip(15, 365)
    
    # Train a simple model
    model = lgb.LGBMRegressor(n_estimators=100, verbose=-1)
    model.fit(X, y)
    
    # Create explainer
    explainer = ModelExplainer(model, X)
    
    # Get feature importance
    importance = explainer.get_feature_importance()
    print("\nTop Features:")
    print(importance)
    
    # Print explanation for first instance
    explainer.print_explanation(0)
    
    print("\n[OK] SHAP analysis test complete!")

"""
Feature Engineering Module for Tamil Nadu Infrastructure Prediction System
Creates domain-specific features for infrastructure maintenance prediction
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """
    Feature engineering for infrastructure maintenance prediction
    
    Creates domain-specific features including:
    - Temporal features (age, time since maintenance)
    - Risk indicators (composite scores)
    - Traffic-based features
    - Environmental stress factors
    - Structural health indicators
    """
    
    def __init__(self, current_year: int = None):
        """
        Initialize FeatureEngineer
        
        Args:
            current_year: Current year for age calculations
        """
        self.current_year = current_year or datetime.now().year
        self.feature_names = []
        
    def create_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create time-based features
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with temporal features
        """
        df = df.copy()
        
        # Infrastructure age
        if 'Construction_Year' in df.columns:
            df['Infrastructure_Age'] = self.current_year - df['Construction_Year']
            df['Age_Squared'] = df['Infrastructure_Age'] ** 2
            df['Age_Log'] = np.log1p(df['Infrastructure_Age'])
            
            # Age categories
            df['Age_Category'] = pd.cut(
                df['Infrastructure_Age'],
                bins=[0, 10, 25, 40, 60, 100],
                labels=['New', 'Young', 'Middle', 'Old', 'Very_Old']
            ).astype(str)
        
        # Days-based features
        if 'Days_Since_Last_Maintenance' in df.columns:
            df['Maintenance_Overdue_Risk'] = np.where(
                df['Days_Since_Last_Maintenance'] > 730, 1, 0
            )
            df['Days_Maintenance_Log'] = np.log1p(df['Days_Since_Last_Maintenance'])
        
        if 'Days_Since_Inspection' in df.columns:
            df['Inspection_Overdue'] = np.where(
                df['Days_Since_Inspection'] > 365, 1, 0
            )
        
        # Remaining life features
        if 'Design_Life_Years' in df.columns and 'Infrastructure_Age' in df.columns:
            df['Remaining_Life_Ratio'] = np.clip(
                (df['Design_Life_Years'] - df['Infrastructure_Age']) / df['Design_Life_Years'],
                0, 1
            )
            df['Life_Used_Percentage'] = np.clip(
                df['Infrastructure_Age'] / df['Design_Life_Years'] * 100,
                0, 150
            )
        
        logger.info("[OK] Temporal features created")
        return df
    
    def create_condition_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create condition-based features
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with condition features
        """
        df = df.copy()
        
        # Condition index features
        if 'Current_Condition_Index' in df.columns:
            df['Condition_Risk'] = (100 - df['Current_Condition_Index']) / 100
            df['Condition_Category'] = pd.cut(
                df['Current_Condition_Index'],
                bins=[0, 40, 60, 75, 90, 100],
                labels=['Critical', 'Poor', 'Fair', 'Good', 'Excellent']
            ).astype(str)
            df['Condition_Below_Threshold'] = np.where(
                df['Current_Condition_Index'] < 50, 1, 0
            )
        
        # Surface condition features
        if 'Surface_Condition_Rating' in df.columns:
            df['Surface_Risk'] = (10 - df['Surface_Condition_Rating']) / 10
            df['Surface_Critical'] = np.where(
                df['Surface_Condition_Rating'] < 4, 1, 0
            )
        
        # Structural rating features
        if 'Structural_Rating' in df.columns:
            df['Structural_Risk'] = (10 - df['Structural_Rating']) / 10
            df['Structural_Critical'] = np.where(
                df['Structural_Rating'] < 5, 1, 0
            )
        
        # Load capacity features
        if 'Load_Capacity_Remaining' in df.columns:
            df['Capacity_Risk'] = (100 - df['Load_Capacity_Remaining']) / 100
            df['Capacity_Category'] = pd.cut(
                df['Load_Capacity_Remaining'],
                bins=[0, 50, 70, 85, 100],
                labels=['Critical', 'Low', 'Medium', 'High']
            ).astype(str)
        
        logger.info("[OK] Condition features created")
        return df
    
    def create_traffic_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create traffic-based features
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with traffic features
        """
        df = df.copy()
        
        # Traffic intensity
        if 'Annual_Traffic_Volume' in df.columns:
            df['Traffic_Intensity'] = np.log1p(df['Annual_Traffic_Volume'])
            df['High_Traffic'] = np.where(
                df['Annual_Traffic_Volume'] > 50000, 1, 0
            )
            df['Traffic_Category'] = pd.cut(
                df['Annual_Traffic_Volume'],
                bins=[0, 10000, 30000, 60000, 100000, np.inf],
                labels=['Very_Low', 'Low', 'Medium', 'High', 'Very_High']
            ).astype(str)
        
        # Daily traffic features
        if 'Average_Daily_Traffic' in df.columns:
            df['Daily_Traffic_Log'] = np.log1p(df['Average_Daily_Traffic'])
        
        # Heavy vehicle impact
        if 'Heavy_Vehicle_Percentage' in df.columns:
            df['Heavy_Vehicle_Risk'] = df['Heavy_Vehicle_Percentage'] / 100
            df['High_Heavy_Traffic'] = np.where(
                df['Heavy_Vehicle_Percentage'] > 30, 1, 0
            )
        
        # Combined traffic stress
        if 'Annual_Traffic_Volume' in df.columns and 'Heavy_Vehicle_Percentage' in df.columns:
            df['Traffic_Stress'] = (
                df['Traffic_Intensity'] * (1 + df['Heavy_Vehicle_Risk'])
            )
        
        logger.info("[OK] Traffic features created")
        return df
    
    def create_environmental_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create environmental stress features
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with environmental features
        """
        df = df.copy()
        
        # Rainfall features
        if 'Rainfall_Annual_mm' in df.columns:
            df['Rainfall_Category'] = pd.cut(
                df['Rainfall_Annual_mm'],
                bins=[0, 800, 1200, 1800, 2500, np.inf],
                labels=['Low', 'Moderate', 'High', 'Very_High', 'Extreme']
            ).astype(str)
            df['High_Rainfall'] = np.where(
                df['Rainfall_Annual_mm'] > 1500, 1, 0
            )
            df['Rainfall_Stress'] = df['Rainfall_Annual_mm'] / 3000
        
        # Flood risk
        if 'Flood_Risk_Zone' in df.columns:
            df['Flood_Risk_Numeric'] = df['Flood_Risk_Zone'].astype(int)
        
        # Coastal proximity
        if 'Coastal_Proximity_km' in df.columns:
            df['Coastal_Risk'] = np.where(
                df['Coastal_Proximity_km'] < 50, 1.0,
                np.where(df['Coastal_Proximity_km'] < 100, 0.5, 0.0)
            )
            df['Near_Coast'] = np.where(
                df['Coastal_Proximity_km'] < 75, 1, 0
            )
        
        # Combined environmental stress
        env_stress = np.zeros(len(df))
        if 'Rainfall_Stress' in df.columns:
            env_stress += df['Rainfall_Stress'] * 0.4
        if 'Flood_Risk_Numeric' in df.columns:
            env_stress += df['Flood_Risk_Numeric'] * 0.3
        if 'Coastal_Risk' in df.columns:
            env_stress += df['Coastal_Risk'] * 0.3
        df['Environmental_Stress_Score'] = np.clip(env_stress, 0, 1)
        
        logger.info("[OK] Environmental features created")
        return df
    
    def create_structural_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create structural health features
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with structural features
        """
        df = df.copy()
        
        # Structural issues count
        issue_cols = ['Has_Cracks', 'Has_Corrosion', 'Has_Settlement', 'Has_Spalling']
        existing_issue_cols = [col for col in issue_cols if col in df.columns]
        
        if existing_issue_cols:
            df['Total_Issues_Count'] = df[existing_issue_cols].sum(axis=1)
            df['Has_Multiple_Issues'] = np.where(df['Total_Issues_Count'] > 1, 1, 0)
            df['Issues_Severity'] = df['Total_Issues_Count'] / len(existing_issue_cols)
        
        # Bridge type risk factors
        if 'Bridge_Type' in df.columns:
            type_risk = {
                'Steel': 0.3,  # Higher corrosion risk
                'RCC': 0.2,
                'Arch': 0.15,
                'Box Girder': 0.2,
                'Cantilever': 0.25,
                'Suspension': 0.3
            }
            df['Type_Risk_Factor'] = df['Bridge_Type'].map(type_risk).fillna(0.2)
        
        # Material durability
        if 'Material_Type' in df.columns:
            material_durability = {
                'Reinforced Concrete': 0.8,
                'Prestressed Concrete': 0.85,
                'Steel': 0.7,
                'Composite': 0.75
            }
            df['Material_Durability'] = df['Material_Type'].map(material_durability).fillna(0.75)
        
        # Span complexity
        if 'Span_Count' in df.columns:
            df['Is_Multi_Span'] = np.where(df['Span_Count'] > 1, 1, 0)
            df['Span_Complexity'] = np.log1p(df['Span_Count'])
        
        logger.info("[OK] Structural features created")
        return df
    
    def create_maintenance_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create maintenance history features
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with maintenance features
        """
        df = df.copy()
        
        # Maintenance frequency
        if 'Total_Maintenance_Count' in df.columns and 'Infrastructure_Age' in df.columns:
            df['Maintenance_Frequency'] = np.where(
                df['Infrastructure_Age'] > 0,
                df['Total_Maintenance_Count'] / df['Infrastructure_Age'],
                0
            )
            df['Low_Maintenance'] = np.where(
                df['Maintenance_Frequency'] < 0.1, 1, 0
            )
        
        # Cost features
        if 'Cost_Last_Maintenance' in df.columns:
            df['Maintenance_Cost_Log'] = np.log1p(df['Cost_Last_Maintenance'])
            df['High_Cost_Maintenance'] = np.where(
                df['Cost_Last_Maintenance'] > 500000, 1, 0
            )
        
        # Annual maintenance cost
        if 'Cost_Last_Maintenance' in df.columns and 'Infrastructure_Age' in df.columns:
            df['Avg_Annual_Maintenance_Cost'] = np.where(
                df['Infrastructure_Age'] > 0,
                df['Cost_Last_Maintenance'] / np.maximum(df['Infrastructure_Age'], 1),
                0
            )
        
        logger.info("[OK] Maintenance features created")
        return df
    
    def create_interaction_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create interaction features between key variables
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with interaction features
        """
        df = df.copy()
        
        # Age × Condition interaction
        if 'Infrastructure_Age' in df.columns and 'Condition_Risk' in df.columns:
            df['Age_Condition_Interaction'] = df['Infrastructure_Age'] * df['Condition_Risk']
        
        # Traffic × Condition interaction
        if 'Traffic_Intensity' in df.columns and 'Condition_Risk' in df.columns:
            df['Traffic_Condition_Interaction'] = df['Traffic_Intensity'] * df['Condition_Risk']
        
        # Age × Traffic interaction
        if 'Infrastructure_Age' in df.columns and 'Traffic_Intensity' in df.columns:
            df['Age_Traffic_Interaction'] = df['Infrastructure_Age'] * df['Traffic_Intensity']
        
        # Environmental × Age interaction
        if 'Environmental_Stress_Score' in df.columns and 'Infrastructure_Age' in df.columns:
            df['Env_Age_Interaction'] = df['Environmental_Stress_Score'] * df['Infrastructure_Age']
        
        # Combined degradation rate
        if 'Infrastructure_Age' in df.columns and 'Current_Condition_Index' in df.columns:
            df['Degradation_Rate'] = np.where(
                df['Infrastructure_Age'] > 0,
                (100 - df['Current_Condition_Index']) / df['Infrastructure_Age'],
                0
            )
        
        logger.info("[OK] Interaction features created")
        return df
    
    def create_composite_risk_score(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create composite risk score combining multiple factors
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with composite risk score
        """
        df = df.copy()
        
        # Initialize risk components
        risk_components = []
        weights = []
        
        # Age risk (0.25 weight)
        if 'Infrastructure_Age' in df.columns:
            age_risk = np.clip(df['Infrastructure_Age'] / 75, 0, 1)
            risk_components.append(age_risk)
            weights.append(0.25)
        
        # Condition risk (0.30 weight)
        if 'Condition_Risk' in df.columns:
            risk_components.append(df['Condition_Risk'])
            weights.append(0.30)
        
        # Traffic risk (0.15 weight)
        if 'Traffic_Intensity' in df.columns:
            traffic_risk = np.clip(df['Traffic_Intensity'] / 12, 0, 1)
            risk_components.append(traffic_risk)
            weights.append(0.15)
        
        # Environmental risk (0.15 weight)
        if 'Environmental_Stress_Score' in df.columns:
            risk_components.append(df['Environmental_Stress_Score'])
            weights.append(0.15)
        
        # Structural issues risk (0.15 weight)
        if 'Issues_Severity' in df.columns:
            risk_components.append(df['Issues_Severity'])
            weights.append(0.15)
        
        # Calculate weighted composite score
        if risk_components:
            # Normalize weights
            total_weight = sum(weights)
            weights = [w / total_weight for w in weights]
            
            composite_risk = sum(
                comp * weight 
                for comp, weight in zip(risk_components, weights)
            )
            df['Composite_Risk_Score'] = np.clip(composite_risk, 0, 1)
            
            # Risk categories
            df['Risk_Category'] = pd.cut(
                df['Composite_Risk_Score'],
                bins=[0, 0.25, 0.45, 0.65, 0.85, 1.0],
                labels=['Very_Low', 'Low', 'Medium', 'High', 'Critical']
            ).astype(str)
        
        logger.info("[OK] Composite risk score created")
        return df
    
    def engineer_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Run complete feature engineering pipeline
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with all engineered features
        """
        logger.info("Starting feature engineering pipeline...")
        
        initial_cols = len(df.columns)
        
        # Apply all feature engineering steps
        df = self.create_temporal_features(df)
        df = self.create_condition_features(df)
        df = self.create_traffic_features(df)
        df = self.create_environmental_features(df)
        df = self.create_structural_features(df)
        df = self.create_maintenance_features(df)
        df = self.create_interaction_features(df)
        df = self.create_composite_risk_score(df)
        
        final_cols = len(df.columns)
        new_features = final_cols - initial_cols
        
        # Store feature names
        self.feature_names = df.columns.tolist()
        
        logger.info(f"[OK] Feature engineering complete: +{new_features} new features")
        logger.info(f"  Total features: {final_cols}")
        
        return df
    
    def get_feature_groups(self) -> Dict[str, List[str]]:
        """
        Get features grouped by category
        
        Returns:
            Dictionary of feature groups
        """
        return {
            'temporal': [
                'Infrastructure_Age', 'Age_Squared', 'Age_Log', 'Age_Category',
                'Maintenance_Overdue_Risk', 'Days_Maintenance_Log',
                'Inspection_Overdue', 'Remaining_Life_Ratio', 'Life_Used_Percentage'
            ],
            'condition': [
                'Condition_Risk', 'Condition_Category', 'Condition_Below_Threshold',
                'Surface_Risk', 'Surface_Critical', 'Structural_Risk', 
                'Structural_Critical', 'Capacity_Risk', 'Capacity_Category'
            ],
            'traffic': [
                'Traffic_Intensity', 'High_Traffic', 'Traffic_Category',
                'Daily_Traffic_Log', 'Heavy_Vehicle_Risk', 'High_Heavy_Traffic',
                'Traffic_Stress'
            ],
            'environmental': [
                'Rainfall_Category', 'High_Rainfall', 'Rainfall_Stress',
                'Flood_Risk_Numeric', 'Coastal_Risk', 'Near_Coast',
                'Environmental_Stress_Score'
            ],
            'structural': [
                'Total_Issues_Count', 'Has_Multiple_Issues', 'Issues_Severity',
                'Type_Risk_Factor', 'Material_Durability', 'Is_Multi_Span',
                'Span_Complexity'
            ],
            'maintenance': [
                'Maintenance_Frequency', 'Low_Maintenance', 'Maintenance_Cost_Log',
                'High_Cost_Maintenance', 'Avg_Annual_Maintenance_Cost'
            ],
            'interactions': [
                'Age_Condition_Interaction', 'Traffic_Condition_Interaction',
                'Age_Traffic_Interaction', 'Env_Age_Interaction', 'Degradation_Rate'
            ],
            'composite': [
                'Composite_Risk_Score', 'Risk_Category'
            ]
        }


if __name__ == "__main__":
    # Test feature engineering
    print("Testing FeatureEngineer...")
    
    # Create sample data
    sample_data = pd.DataFrame({
        'Bridge_ID': ['BR-001', 'BR-002'],
        'Construction_Year': [2000, 2015],
        'Current_Condition_Index': [65.0, 85.0],
        'Annual_Traffic_Volume': [75000, 25000],
        'Heavy_Vehicle_Percentage': [35.0, 20.0],
        'Rainfall_Annual_mm': [1800, 900],
        'Days_Since_Last_Maintenance': [500, 180],
        'Days_Since_Inspection': [90, 45],
        'Has_Cracks': [True, False],
        'Has_Corrosion': [True, False],
        'Has_Settlement': [False, False],
        'Has_Spalling': [True, False],
        'Bridge_Type': ['Steel', 'RCC'],
        'Material_Type': ['Steel', 'Reinforced Concrete'],
        'Span_Count': [3, 1],
        'Total_Maintenance_Count': [8, 2],
        'Cost_Last_Maintenance': [450000, 150000],
        'Design_Life_Years': [75, 100]
    })
    
    engineer = FeatureEngineer(current_year=2025)
    df_engineered = engineer.engineer_all_features(sample_data)
    
    print(f"\nOriginal features: {len(sample_data.columns)}")
    print(f"Engineered features: {len(df_engineered.columns)}")
    print(f"\nNew features created: {len(df_engineered.columns) - len(sample_data.columns)}")
    
    print("\n[OK] Feature engineering test complete!")

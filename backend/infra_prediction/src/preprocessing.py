"""
Data Preprocessing Module for Tamil Nadu Infrastructure Prediction System
Handles data cleaning, missing value imputation, outlier detection, and transformation
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Union
from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler
from sklearn.impute import SimpleImputer, KNNImputer
import logging
import warnings
import joblib
import os

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)


class DataPreprocessor:
    """
    Complete preprocessing pipeline for infrastructure data
    
    Features:
    - Missing value handling with multiple strategies
    - Outlier detection and treatment
    - Feature scaling and normalization
    - Categorical encoding
    - Data type standardization
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize DataPreprocessor with configuration
        
        Args:
            config: Configuration dictionary with preprocessing settings
        """
        self.config = config or {}
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_medians = {}
        self.feature_modes = {}
        self.numerical_columns = []
        self.categorical_columns = []
        self.is_fitted = False
        
    def fit(self, df: pd.DataFrame) -> 'DataPreprocessor':
        """
        Fit preprocessor to training data
        
        Args:
            df: Training DataFrame
            
        Returns:
            Self for method chaining
        """
        # Identify column types
        self.numerical_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_columns = df.select_dtypes(include=['object', 'bool']).columns.tolist()
        
        # Store medians for numerical imputation
        for col in self.numerical_columns:
            self.feature_medians[col] = df[col].median()
            
        # Store modes for categorical imputation
        for col in self.categorical_columns:
            if df[col].notna().any():
                self.feature_modes[col] = df[col].mode()[0]
        
        # Fit label encoders
        for col in self.categorical_columns:
            if col not in ['Bridge_ID', 'Last_Inspection_Date', 'Last_Maintenance_Date']:
                self.label_encoders[col] = LabelEncoder()
                # Get unique non-null values
                unique_values = df[col].dropna().unique()
                self.label_encoders[col].fit(unique_values)
        
        self.is_fitted = True
        logger.info("[OK] Preprocessor fitted to data")
        return self
        
    def handle_missing_values(self, df: pd.DataFrame, strategy: str = 'smart') -> pd.DataFrame:
        """
        Handle missing values with intelligent strategies
        
        Args:
            df: Input DataFrame
            strategy: 'smart', 'median', 'mean', 'drop'
            
        Returns:
            DataFrame with handled missing values
        """
        df = df.copy()
        initial_missing = df.isnull().sum().sum()
        
        if strategy == 'drop':
            df = df.dropna()
        else:
            # Handle numerical columns
            for col in self.numerical_columns:
                if col in df.columns and df[col].isnull().any():
                    if strategy == 'smart' or strategy == 'median':
                        fill_value = self.feature_medians.get(col, df[col].median())
                    elif strategy == 'mean':
                        fill_value = df[col].mean()
                    else:
                        fill_value = 0
                    df[col].fillna(fill_value, inplace=True)
            
            # Handle categorical columns
            for col in self.categorical_columns:
                if col in df.columns and df[col].isnull().any():
                    fill_value = self.feature_modes.get(col, 'Unknown')
                    df[col].fillna(fill_value, inplace=True)
        
        final_missing = df.isnull().sum().sum()
        logger.info(f"[OK] Missing values: {initial_missing} -> {final_missing}")
        
        return df
    
    def remove_duplicates(self, df: pd.DataFrame, subset: List[str] = None) -> pd.DataFrame:
        """
        Remove duplicate records
        
        Args:
            df: Input DataFrame
            subset: Columns to consider for duplicates
            
        Returns:
            DataFrame with duplicates removed
        """
        initial_count = len(df)
        df = df.drop_duplicates(subset=subset, keep='first')
        removed = initial_count - len(df)
        
        if removed > 0:
            logger.info(f"[OK] Removed {removed} duplicate records")
        
        return df
    
    def detect_outliers(self, df: pd.DataFrame, method: str = 'iqr', 
                        threshold: float = 1.5) -> pd.DataFrame:
        """
        Detect and mark outliers in numerical columns
        
        Args:
            df: Input DataFrame
            method: 'iqr' or 'zscore'
            threshold: IQR multiplier or z-score threshold
            
        Returns:
            DataFrame with outlier flags
        """
        df = df.copy()
        outlier_cols = []
        
        for col in self.numerical_columns:
            if col not in df.columns:
                continue
                
            if method == 'iqr':
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - threshold * IQR
                upper = Q3 + threshold * IQR
                outliers = (df[col] < lower) | (df[col] > upper)
            else:  # zscore
                z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                outliers = z_scores > threshold
            
            if outliers.any():
                df[f'{col}_outlier'] = outliers
                outlier_cols.append(f'{col}_outlier')
                
        logger.info(f"[OK] Outlier detection complete for {len(self.numerical_columns)} columns")
        return df
    
    def handle_outliers(self, df: pd.DataFrame, method: str = 'clip', 
                        threshold: float = 1.5) -> pd.DataFrame:
        """
        Handle outliers in numerical columns
        
        Args:
            df: Input DataFrame
            method: 'clip', 'remove', or 'keep'
            threshold: IQR multiplier for bounds
            
        Returns:
            DataFrame with handled outliers
        """
        if method == 'keep':
            return df
            
        df = df.copy()
        
        for col in self.numerical_columns:
            if col not in df.columns:
                continue
                
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - threshold * IQR
            upper = Q3 + threshold * IQR
            
            if method == 'clip':
                df[col] = df[col].clip(lower=lower, upper=upper)
            elif method == 'remove':
                df = df[(df[col] >= lower) & (df[col] <= upper)]
        
        logger.info(f"[OK] Outliers handled using '{method}' method")
        return df
    
    def encode_categorical(self, df: pd.DataFrame, method: str = 'label') -> pd.DataFrame:
        """
        Encode categorical variables
        
        Args:
            df: Input DataFrame
            method: 'label' or 'onehot'
            
        Returns:
            DataFrame with encoded categories
        """
        df = df.copy()
        
        for col in self.categorical_columns:
            if col not in df.columns:
                continue
            if col in ['Bridge_ID', 'Last_Inspection_Date', 'Last_Maintenance_Date']:
                continue
                
            if method == 'label':
                if col in self.label_encoders:
                    # Handle unseen categories
                    known_classes = set(self.label_encoders[col].classes_)
                    df[col] = df[col].apply(
                        lambda x: x if x in known_classes else self.label_encoders[col].classes_[0]
                    )
                    df[col] = self.label_encoders[col].transform(df[col])
            elif method == 'onehot':
                dummies = pd.get_dummies(df[col], prefix=col, drop_first=True)
                df = pd.concat([df.drop(col, axis=1), dummies], axis=1)
        
        logger.info(f"[OK] Categorical encoding complete using '{method}' method")
        return df
    
    def scale_features(self, df: pd.DataFrame, columns: List[str] = None,
                       method: str = 'standard', fit: bool = True) -> pd.DataFrame:
        """
        Scale numerical features
        
        Args:
            df: Input DataFrame
            columns: Columns to scale (defaults to all numerical)
            method: 'standard' or 'minmax'
            fit: Whether to fit the scaler
            
        Returns:
            DataFrame with scaled features
        """
        df = df.copy()
        
        if columns is None:
            columns = [col for col in self.numerical_columns if col in df.columns]
        
        # Exclude target and ID columns from scaling
        columns = [col for col in columns 
                   if col not in ['Days_Until_Maintenance', 'Bridge_ID']]
        
        if len(columns) == 0:
            return df
            
        if method == 'minmax':
            scaler = MinMaxScaler()
        else:
            scaler = self.scaler
        
        if fit:
            df[columns] = scaler.fit_transform(df[columns])
        else:
            df[columns] = scaler.transform(df[columns])
        
        logger.info(f"[OK] Feature scaling complete: {len(columns)} columns scaled")
        return df
    
    def standardize_dates(self, df: pd.DataFrame, 
                          date_columns: List[str] = None) -> pd.DataFrame:
        """
        Standardize date formats and extract date features
        
        Args:
            df: Input DataFrame
            date_columns: List of date columns
            
        Returns:
            DataFrame with standardized dates
        """
        df = df.copy()
        
        if date_columns is None:
            date_columns = ['Last_Inspection_Date', 'Last_Maintenance_Date']
        
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
                
                # Extract date features
                df[f'{col}_Year'] = df[col].dt.year
                df[f'{col}_Month'] = df[col].dt.month
                df[f'{col}_DayOfWeek'] = df[col].dt.dayofweek
        
        logger.info(f"[OK] Date standardization complete")
        return df
    
    def get_preprocessing_pipeline(self, df: pd.DataFrame, 
                                    target_col: str = 'Days_Until_Maintenance',
                                    scale: bool = False) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Complete preprocessing pipeline
        
        Args:
            df: Raw input DataFrame
            target_col: Target column name
            scale: Whether to scale features
            
        Returns:
            Tuple of (processed features DataFrame, target Series)
        """
        # Fit if not already fitted
        if not self.is_fitted:
            self.fit(df)
        
        # Step 1: Handle missing values
        df = self.handle_missing_values(df, strategy='smart')
        
        # Step 2: Remove duplicates
        df = self.remove_duplicates(df, subset=['Bridge_ID'])
        
        # Step 3: Handle outliers
        df = self.handle_outliers(df, method='clip')
        
        # Step 4: Encode categorical variables
        df = self.encode_categorical(df, method='label')
        
        # Step 5: Optionally scale features
        if scale:
            df = self.scale_features(df, fit=True)
        
        # Separate features and target
        exclude_cols = [target_col, 'Bridge_ID', 'Last_Inspection_Date', 
                       'Last_Maintenance_Date']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        X = df[feature_cols]
        y = df[target_col] if target_col in df.columns else None
        
        logger.info(f"[OK] Preprocessing pipeline complete: {X.shape[1]} features")
        return X, y, df
    
    def save_preprocessor(self, filepath: str) -> None:
        """
        Save preprocessor state to file
        
        Args:
            filepath: Output file path
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        state = {
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_medians': self.feature_medians,
            'feature_modes': self.feature_modes,
            'numerical_columns': self.numerical_columns,
            'categorical_columns': self.categorical_columns,
            'is_fitted': self.is_fitted
        }
        
        joblib.dump(state, filepath)
        logger.info(f"[OK] Preprocessor saved to {filepath}")
    
    def load_preprocessor(self, filepath: str) -> 'DataPreprocessor':
        """
        Load preprocessor state from file
        
        Args:
            filepath: Input file path
            
        Returns:
            Self for method chaining
        """
        state = joblib.load(filepath)
        
        self.scaler = state['scaler']
        self.label_encoders = state['label_encoders']
        self.feature_medians = state['feature_medians']
        self.feature_modes = state['feature_modes']
        self.numerical_columns = state['numerical_columns']
        self.categorical_columns = state['categorical_columns']
        self.is_fitted = state['is_fitted']
        
        logger.info(f"[OK] Preprocessor loaded from {filepath}")
        return self


if __name__ == "__main__":
    # Test preprocessing pipeline
    print("Testing DataPreprocessor...")
    
    # Create sample data
    sample_data = pd.DataFrame({
        'Bridge_ID': ['BR-001', 'BR-002', 'BR-003'],
        'Construction_Year': [2000, 2010, np.nan],
        'Current_Condition_Index': [75.5, 82.0, 65.0],
        'Bridge_Type': ['RCC', 'Steel', 'RCC'],
        'Annual_Traffic_Volume': [50000, 30000, 75000],
        'Days_Until_Maintenance': [120, 200, 80]
    })
    
    preprocessor = DataPreprocessor()
    X, y, processed_df = preprocessor.get_preprocessing_pipeline(sample_data)
    
    print(f"\nOriginal shape: {sample_data.shape}")
    print(f"Processed features shape: {X.shape}")
    print(f"Features: {list(X.columns)}")
    
    print("\n[OK] Preprocessing test complete!")

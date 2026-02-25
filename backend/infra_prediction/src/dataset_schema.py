"""
Dataset schema definition and migration utilities.
Defines new image-derived features and handles schema updates.
"""

import pandas as pd
import numpy as np
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class DatasetSchema:
    """Define and manage dataset schema."""
    
    # Original columns (existing)
    ORIGINAL_COLUMNS = [
        'Bridge_ID', 'District', 'Location_Latitude', 'Location_Longitude',
        'Bridge_Type', 'Material_Type', 'Road_Type', 'Construction_Year',
        'Design_Life_Years', 'Length_Meters', 'Width_Meters', 'Span_Count',
        'Current_Condition_Index', 'Surface_Condition_Rating', 'Structural_Rating',
        'Annual_Traffic_Volume', 'Average_Daily_Traffic', 'Heavy_Vehicle_Percentage',
        'Rainfall_Annual_mm', 'Flood_Risk_Zone', 'Coastal_Proximity_km',
        'Total_Maintenance_Count', 'Cost_Last_Maintenance', 'Has_Cracks',
        'Has_Corrosion', 'Has_Settlement', 'Has_Spalling', 'Infrastructure_Age',
        'Remaining_Design_Life', 'Load_Capacity_Remaining', 'Last_Inspection_Date',
        'Days_Since_Inspection', 'Last_Maintenance_Date', 'Days_Since_Last_Maintenance',
        'Days_Until_Maintenance', 'Monsoon_Factor', 'Regional_Quality_Index',
        'Previous_Maintenance_Count', 'Average_Maintenance_Interval',
        'Flood_Events_Last_Year', 'Cyclone_Exposure'
    ]
    
    # New image-derived columns (Step 7️⃣)
    IMAGE_DERIVED_COLUMNS = {
        'Image_Condition_Score': {
            'dtype': 'float64',
            'description': 'Composite condition score from image analysis (0-100)',
            'default': 0.0
        },
        'Crack_Severity': {
            'dtype': 'float64',
            'description': 'Crack density score from image (0-100)',
            'default': 0.0
        },
        'Corrosion_Index': {
            'dtype': 'float64',
            'description': 'Corrosion presence score from image (0-100)',
            'default': 0.0
        },
        'Anomaly_Score': {
            'dtype': 'float64',
            'description': 'Overall structural anomaly score (0-100)',
            'default': 0.0
        },
        'Last_Image_Update': {
            'dtype': 'object',
            'description': 'Timestamp of last image ingestion',
            'default': None
        },
        'Geo_Confidence': {
            'dtype': 'float64',
            'description': 'Confidence of geo-location extraction (0-1)',
            'default': 0.0
        },
        'Image_Source': {
            'dtype': 'object',
            'description': 'Source of geo-location (exif, landmark, ocr)',
            'default': 'unknown'
        }
    }
    
    # Advanced model features (Step 8️⃣)
    ADVANCED_MODEL_FEATURES = {
        'Risk_Score': {
            'dtype': 'float64',
            'description': 'Composite risk score (0-100)',
            'default': 0.0
        },
        'Urgency_Level': {
            'dtype': 'object',
            'description': 'Urgency classification (Critical/High/Medium/Low)',
            'default': 'Low'
        },
        'Risk_Trend': {
            'dtype': 'object',
            'description': 'Risk trend direction (increasing/stable/decreasing)',
            'default': 'stable'
        },
        'Prediction_Lower_Bound': {
            'dtype': 'float64',
            'description': 'Lower bound of maintenance days prediction',
            'default': 0.0
        },
        'Prediction_Upper_Bound': {
            'dtype': 'float64',
            'description': 'Upper bound of maintenance days prediction',
            'default': 0.0
        },
        'Model_Confidence': {
            'dtype': 'float64',
            'description': 'Model confidence score (0-1)',
            'default': 0.0
        }
    }
    
    @classmethod
    def get_all_columns(cls) -> List[str]:
        """Get all columns (original + new)."""
        return (
            cls.ORIGINAL_COLUMNS +
            list(cls.IMAGE_DERIVED_COLUMNS.keys()) +
            list(cls.ADVANCED_MODEL_FEATURES.keys())
        )
    
    @classmethod
    def get_column_info(cls) -> Dict:
        """Get comprehensive column information."""
        info = {}
        
        for col in cls.ORIGINAL_COLUMNS:
            info[col] = {'category': 'original', 'description': 'Original dataset column'}
        
        for col, details in cls.IMAGE_DERIVED_COLUMNS.items():
            info[col] = {**details, 'category': 'image_derived'}
        
        for col, details in cls.ADVANCED_MODEL_FEATURES.items():
            info[col] = {**details, 'category': 'model_features'}
        
        return info


class DatasetMigration:
    """Handle dataset schema migrations."""
    
    @staticmethod
    def add_image_columns(df: pd.DataFrame) -> pd.DataFrame:
        """Add image-derived columns to dataset."""
        for col, details in DatasetSchema.IMAGE_DERIVED_COLUMNS.items():
            if col not in df.columns:
                df[col] = details['default']
                logger.info(f"Added column: {col}")
        
        return df
    
    @staticmethod
    def add_model_feature_columns(df: pd.DataFrame) -> pd.DataFrame:
        """Add advanced model feature columns."""
        for col, details in DatasetSchema.ADVANCED_MODEL_FEATURES.items():
            if col not in df.columns:
                df[col] = details['default']
                logger.info(f"Added column: {col}")
        
        return df
    
    @staticmethod
    def migrate_dataset(input_path: str, output_path: str) -> pd.DataFrame:
        """
        Migrate dataset to new schema.
        Adds all new columns with default values.
        """
        logger.info(f"Migrating dataset from {input_path}")
        
        df = pd.read_csv(input_path)
        original_cols = len(df.columns)
        
        # Add image columns
        df = DatasetMigration.add_image_columns(df)
        
        # Add model feature columns
        df = DatasetMigration.add_model_feature_columns(df)
        
        # Save migrated dataset
        df.to_csv(output_path, index=False)
        
        logger.info(
            f"Migration complete: {original_cols} → {len(df.columns)} columns"
        )
        logger.info(f"Migrated dataset saved to {output_path}")
        
        return df
    
    @staticmethod
    def validate_schema(df: pd.DataFrame) -> Dict[str, any]:
        """Validate dataset schema."""
        validation = {
            "valid": True,
            "missing_columns": [],
            "extra_columns": [],
            "dtype_issues": []
        }
        
        expected_cols = set(DatasetSchema.get_all_columns())
        actual_cols = set(df.columns)
        
        validation["missing_columns"] = list(expected_cols - actual_cols)
        validation["extra_columns"] = list(actual_cols - expected_cols)
        
        if validation["missing_columns"] or validation["extra_columns"]:
            validation["valid"] = False
        
        return validation


class FeatureEngineeringPipeline:
    """Pipeline for feature engineering with new image features."""
    
    @staticmethod
    def create_composite_condition_score(row: pd.Series) -> float:
        """
        Create composite condition score from multiple sources.
        Combines structural rating, image analysis, and maintenance history.
        """
        weights = {
            'structural_rating': 0.3,
            'image_condition': 0.4,
            'maintenance_history': 0.2,
            'age_factor': 0.1
        }
        
        structural = (row.get('Structural_Rating', 5) / 10) * 100
        image = row.get('Image_Condition_Score', 0)
        maintenance = (1 - (row.get('Days_Since_Last_Maintenance', 0) / 1000)) * 100
        age = (1 - (row.get('Infrastructure_Age', 0) / row.get('Design_Life_Years', 50))) * 100
        
        composite = (
            structural * weights['structural_rating'] +
            image * weights['image_condition'] +
            maintenance * weights['maintenance_history'] +
            age * weights['age_factor']
        )
        
        return min(max(composite, 0), 100)
    
    @staticmethod
    def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
        """Apply feature engineering pipeline."""
        df = df.copy()
        
        # Composite condition score
        df['Composite_Condition_Score'] = df.apply(
            FeatureEngineeringPipeline.create_composite_condition_score,
            axis=1
        )
        
        # Image-based risk multiplier
        df['Image_Risk_Multiplier'] = 1.0 + (df.get('Anomaly_Score', 0) / 100) * 0.5
        
        # Maintenance urgency index
        df['Maintenance_Urgency_Index'] = (
            (100 - df.get('Current_Condition_Index', 50)) * 0.4 +
            (df.get('Days_Since_Last_Maintenance', 0) / 10) * 0.3 +
            (df.get('Anomaly_Score', 0)) * 0.3
        )
        
        logger.info("Feature engineering pipeline completed")
        return df

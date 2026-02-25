"""
Continuous dataset update pipeline.
Ingests image metadata, matches to assets, updates dataset, and triggers retraining.
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
import logging
from dataclasses import asdict

logger = logging.getLogger(__name__)


class AssetMatcher:
    """Match image location to infrastructure asset."""
    
    def __init__(self, dataset_path: str):
        self.df = pd.read_csv(dataset_path)
        self.dataset_path = dataset_path
    
    def find_nearest_asset(
        self, 
        latitude: float, 
        longitude: float, 
        max_distance_km: float = 5.0
    ) -> Optional[Tuple[str, float]]:
        """
        Find nearest infrastructure asset to image location.
        Returns: (asset_id, distance_km) or None
        """
        if latitude is None or longitude is None:
            return None
        
        # Haversine distance calculation
        def haversine(lat1, lon1, lat2, lon2):
            R = 6371  # Earth radius in km
            dlat = np.radians(lat2 - lat1)
            dlon = np.radians(lon2 - lon1)
            a = np.sin(dlat/2)**2 + np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon/2)**2
            c = 2 * np.arcsin(np.sqrt(a))
            return R * c
        
        distances = []
        for idx, row in self.df.iterrows():
            dist = haversine(
                latitude, longitude,
                row['Location_Latitude'], row['Location_Longitude']
            )
            distances.append((row['Bridge_ID'], dist))
        
        distances.sort(key=lambda x: x[1])
        nearest_id, nearest_dist = distances[0]
        
        if nearest_dist <= max_distance_km:
            return (nearest_id, nearest_dist)
        
        logger.warning(f"No asset within {max_distance_km}km of ({latitude}, {longitude})")
        return None
    
    def match_by_id(self, asset_id: str) -> Optional[int]:
        """Get dataframe index for asset ID."""
        matches = self.df[self.df['Bridge_ID'] == asset_id]
        if len(matches) > 0:
            return matches.index[0]
        return None


class RiskDecayCalculator:
    """Calculate risk decay based on new evidence."""
    
    @staticmethod
    def calculate_decay_factor(
        old_condition_score: float,
        new_condition_score: float,
        days_since_last_maintenance: int
    ) -> float:
        """
        Calculate risk decay factor (0-1).
        Lower scores = higher decay (risk decreases).
        """
        # Improvement factor: if condition improved, decay risk
        improvement = max(0, old_condition_score - new_condition_score)
        improvement_factor = 1.0 - (improvement * 0.5)  # Up to 50% decay
        
        # Time factor: older maintenance = less decay benefit
        time_factor = max(0.5, 1.0 - (days_since_last_maintenance / 1000))
        
        decay_factor = improvement_factor * time_factor
        return max(0.5, min(1.0, decay_factor))  # Clamp to [0.5, 1.0]
    
    @staticmethod
    def adjust_maintenance_days(
        current_days: int,
        decay_factor: float,
        new_condition_score: float
    ) -> int:
        """Adjust maintenance days based on decay factor and new condition."""
        # If condition improved significantly, extend maintenance window
        adjusted = int(current_days * decay_factor)
        
        # Cap based on condition score
        if new_condition_score > 0.8:
            adjusted = min(adjusted, 15)  # Critical: max 15 days
        elif new_condition_score > 0.6:
            adjusted = min(adjusted, 30)  # High: max 30 days
        
        return max(5, adjusted)  # Minimum 5 days


class DatasetUpdater:
    """Main dataset update orchestrator."""
    
    def __init__(self, dataset_path: str):
        self.dataset_path = dataset_path
        self.df = pd.read_csv(dataset_path)
        self.matcher = AssetMatcher(dataset_path)
        self.risk_calculator = RiskDecayCalculator()
    
    def ingest_image_metadata(
        self,
        image_metadata,
        asset_id: Optional[str] = None
    ) -> Dict:
        """
        Ingest image metadata and update dataset.
        
        Returns: {
            "success": bool,
            "asset_id": str,
            "updates": dict,
            "message": str
        }
        """
        result = {
            "success": False,
            "asset_id": None,
            "updates": {},
            "message": ""
        }
        
        # Step 1: Match image to asset
        if asset_id:
            idx = self.matcher.match_by_id(asset_id)
            if idx is None:
                result["message"] = f"Asset {asset_id} not found"
                return result
        else:
            match_result = self.matcher.find_nearest_asset(
                image_metadata.latitude,
                image_metadata.longitude
            )
            if not match_result:
                result["message"] = "No nearby asset found"
                return result
            asset_id, distance = match_result
            idx = self.matcher.match_by_id(asset_id)
        
        result["asset_id"] = asset_id
        
        # Step 2: Calculate updates
        old_condition = self.df.loc[idx, 'Current_Condition_Index']
        
        # Composite condition score from image
        new_condition = (
            image_metadata.crack_score * 0.4 +
            image_metadata.corrosion_score * 0.3 +
            image_metadata.spalling_score * 0.3
        ) * 100  # Scale to 0-100
        
        # Apply risk decay
        days_since_maint = self.df.loc[idx, 'Days_Since_Last_Maintenance']
        decay_factor = self.risk_calculator.calculate_decay_factor(
            old_condition / 100,
            new_condition / 100,
            days_since_maint
        )
        
        adjusted_maintenance_days = self.risk_calculator.adjust_maintenance_days(
            int(self.df.loc[idx, 'Days_Until_Maintenance']),
            decay_factor,
            new_condition / 100
        )
        
        # Step 3: Update dataset
        updates = {
            'Location_Latitude': image_metadata.latitude or self.df.loc[idx, 'Location_Latitude'],
            'Location_Longitude': image_metadata.longitude or self.df.loc[idx, 'Location_Longitude'],
            'Current_Condition_Index': new_condition,
            'Last_Inspection_Date': datetime.now().strftime('%Y-%m-%d'),
            'Days_Since_Inspection': 0,
            'Days_Until_Maintenance': adjusted_maintenance_days,
            'Image_Condition_Score': new_condition,
            'Crack_Severity': image_metadata.crack_score * 100,
            'Corrosion_Index': image_metadata.corrosion_score * 100,
            'Anomaly_Score': image_metadata.anomaly_score * 100,
            'Last_Image_Update': datetime.now().isoformat(),
            'Geo_Confidence': image_metadata.geo_confidence,
            'Image_Source': image_metadata.geo_source
        }
        
        for col, value in updates.items():
            if col in self.df.columns:
                self.df.loc[idx, col] = value
        
        result["updates"] = updates
        result["success"] = True
        result["message"] = f"Updated {asset_id} with image metadata"
        
        logger.info(f"Dataset updated for {asset_id}: {updates}")
        
        return result
    
    def save_dataset(self) -> bool:
        """Save updated dataset to CSV."""
        try:
            self.df.to_csv(self.dataset_path, index=False)
            logger.info(f"Dataset saved to {self.dataset_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save dataset: {e}")
            return False
    
    def get_critical_assets(self, threshold_days: int = 30) -> pd.DataFrame:
        """Get assets requiring urgent maintenance."""
        return self.df[self.df['Days_Until_Maintenance'] <= threshold_days].sort_values(
            'Days_Until_Maintenance'
        )
    
    def get_update_statistics(self) -> Dict:
        """Get dataset update statistics."""
        return {
            "total_assets": len(self.df),
            "critical_assets": len(self.get_critical_assets(30)),
            "high_priority": len(self.get_critical_assets(60)),
            "avg_condition_index": float(self.df['Current_Condition_Index'].mean()),
            "last_update": self.df['Last_Image_Update'].max() if 'Last_Image_Update' in self.df.columns else None
        }

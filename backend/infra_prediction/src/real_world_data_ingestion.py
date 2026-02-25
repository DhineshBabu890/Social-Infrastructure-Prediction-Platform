"""
Real-World Data Ingestion System
Integrates actual infrastructure data from multiple sources:
- GPS coordinates from image EXIF
- Condition assessment from image analysis
- Real traffic data
- Actual maintenance records
- Weather/environmental data
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging
from pathlib import Path
import requests
import json

logger = logging.getLogger(__name__)


class RealWorldDataCollector:
    """Collect and validate real-world infrastructure data."""
    
    def __init__(self, dataset_path: str):
        self.dataset_path = dataset_path
        self.df = pd.read_csv(dataset_path) if Path(dataset_path).exists() else None
    
    def ingest_image_inspection(
        self,
        bridge_id: str,
        latitude: float,
        longitude: float,
        image_metadata: Dict,
        inspection_date: Optional[str] = None
    ) -> Dict:
        """
        Ingest real inspection data from image analysis.
        
        Args:
            bridge_id: Bridge identifier
            latitude: GPS latitude from image EXIF
            longitude: GPS longitude from image EXIF
            image_metadata: {
                'crack_score': float (0-1),
                'corrosion_score': float (0-1),
                'spalling_score': float (0-1),
                'anomaly_score': float (0-1)
            }
            inspection_date: ISO format date string
        
        Returns:
            Updated asset record
        """
        if self.df is None:
            raise ValueError("Dataset not loaded")
        
        inspection_date = inspection_date or datetime.now().isoformat()
        
        # Find or create asset
        asset = self.df[self.df['Bridge_ID'] == bridge_id]
        
        if len(asset) == 0:
            logger.warning(f"Bridge {bridge_id} not found, creating new entry")
            asset_data = self._create_new_asset(
                bridge_id, latitude, longitude, image_metadata
            )
            self.df = pd.concat([self.df, pd.DataFrame([asset_data])], ignore_index=True)
            return asset_data
        
        # Update existing asset
        asset_idx = asset.index[0]
        
        # Update condition scores based on image analysis
        self.df.at[asset_idx, 'Current_Condition_Index'] = self._calculate_condition_index(
            image_metadata
        )
        self.df.at[asset_idx, 'Surface_Condition_Rating'] = image_metadata.get('crack_score', 0) * 10
        self.df.at[asset_idx, 'Last_Inspection_Date'] = inspection_date
        self.df.at[asset_idx, 'Days_Since_Inspection'] = 0
        
        # Update location if significantly different
        if self._location_differs(
            self.df.at[asset_idx, 'Location_Latitude'],
            self.df.at[asset_idx, 'Location_Longitude'],
            latitude,
            longitude
        ):
            logger.info(f"Updating location for {bridge_id}")
            self.df.at[asset_idx, 'Location_Latitude'] = latitude
            self.df.at[asset_idx, 'Location_Longitude'] = longitude
        
        # Update defect flags
        self.df.at[asset_idx, 'Has_Cracks'] = image_metadata.get('crack_score', 0) > 0.3
        self.df.at[asset_idx, 'Has_Corrosion'] = image_metadata.get('corrosion_score', 0) > 0.3
        self.df.at[asset_idx, 'Has_Spalling'] = image_metadata.get('spalling_score', 0) > 0.3
        
        logger.info(f"Updated asset {bridge_id} with inspection data")
        return self.df.iloc[asset_idx].to_dict()
    
    def ingest_traffic_data(
        self,
        bridge_id: str,
        annual_traffic: int,
        avg_daily_traffic: int,
        heavy_vehicle_percentage: float
    ) -> Dict:
        """Ingest real traffic volume data."""
        if self.df is None:
            raise ValueError("Dataset not loaded")
        
        asset = self.df[self.df['Bridge_ID'] == bridge_id]
        if len(asset) == 0:
            raise ValueError(f"Bridge {bridge_id} not found")
        
        asset_idx = asset.index[0]
        self.df.at[asset_idx, 'Annual_Traffic_Volume'] = annual_traffic
        self.df.at[asset_idx, 'Average_Daily_Traffic'] = avg_daily_traffic
        self.df.at[asset_idx, 'Heavy_Vehicle_Percentage'] = heavy_vehicle_percentage
        
        logger.info(f"Updated traffic data for {bridge_id}")
        return self.df.iloc[asset_idx].to_dict()
    
    def ingest_maintenance_record(
        self,
        bridge_id: str,
        maintenance_date: str,
        maintenance_cost: float,
        maintenance_type: str,
        notes: Optional[str] = None
    ) -> Dict:
        """Ingest actual maintenance records."""
        if self.df is None:
            raise ValueError("Dataset not loaded")
        
        asset = self.df[self.df['Bridge_ID'] == bridge_id]
        if len(asset) == 0:
            raise ValueError(f"Bridge {bridge_id} not found")
        
        asset_idx = asset.index[0]
        
        # Update maintenance tracking
        self.df.at[asset_idx, 'Last_Maintenance_Date'] = maintenance_date
        self.df.at[asset_idx, 'Days_Since_Last_Maintenance'] = 0
        self.df.at[asset_idx, 'Cost_Last_Maintenance'] = maintenance_cost
        self.df.at[asset_idx, 'Total_Maintenance_Count'] = (
            self.df.at[asset_idx, 'Total_Maintenance_Count'] + 1
        )
        
        logger.info(f"Recorded maintenance for {bridge_id}: {maintenance_type}")
        return self.df.iloc[asset_idx].to_dict()
    
    def ingest_environmental_data(
        self,
        bridge_id: str,
        rainfall_annual_mm: float,
        flood_risk_zone: bool,
        coastal_proximity_km: float
    ) -> Dict:
        """Ingest environmental/weather data."""
        if self.df is None:
            raise ValueError("Dataset not loaded")
        
        asset = self.df[self.df['Bridge_ID'] == bridge_id]
        if len(asset) == 0:
            raise ValueError(f"Bridge {bridge_id} not found")
        
        asset_idx = asset.index[0]
        self.df.at[asset_idx, 'Rainfall_Annual_mm'] = rainfall_annual_mm
        self.df.at[asset_idx, 'Flood_Risk_Zone'] = flood_risk_zone
        self.df.at[asset_idx, 'Coastal_Proximity_km'] = coastal_proximity_km
        
        logger.info(f"Updated environmental data for {bridge_id}")
        return self.df.iloc[asset_idx].to_dict()
    
    def _calculate_condition_index(self, image_metadata: Dict) -> float:
        """Calculate overall condition index from image scores."""
        crack_score = image_metadata.get('crack_score', 0)
        corrosion_score = image_metadata.get('corrosion_score', 0)
        spalling_score = image_metadata.get('spalling_score', 0)
        
        # Weighted average: cracks are most critical
        condition_index = (
            crack_score * 0.5 +
            corrosion_score * 0.3 +
            spalling_score * 0.2
        ) * 100
        
        return min(condition_index, 100)
    
    def _location_differs(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
        threshold_km: float = 0.5
    ) -> bool:
        """Check if locations differ significantly (using simple distance)."""
        # Rough approximation: 1 degree ≈ 111 km
        lat_diff = abs(lat1 - lat2) * 111
        lon_diff = abs(lon1 - lon2) * 111 * np.cos(np.radians(lat1))
        distance = np.sqrt(lat_diff**2 + lon_diff**2)
        return distance > threshold_km
    
    def _create_new_asset(
        self,
        bridge_id: str,
        latitude: float,
        longitude: float,
        image_metadata: Dict
    ) -> Dict:
        """Create new asset record from image inspection."""
        today = datetime.now().isoformat()
        
        return {
            'Bridge_ID': bridge_id,
            'District': 'Unknown',
            'Location_Latitude': latitude,
            'Location_Longitude': longitude,
            'Bridge_Type': 'Unknown',
            'Material_Type': 'Unknown',
            'Road_Type': 'Unknown',
            'Construction_Year': 2000,
            'Design_Life_Years': 75,
            'Length_Meters': 100.0,
            'Width_Meters': 15.0,
            'Span_Count': 2,
            'Current_Condition_Index': self._calculate_condition_index(image_metadata),
            'Surface_Condition_Rating': image_metadata.get('crack_score', 0) * 10,
            'Structural_Rating': 7.0,
            'Annual_Traffic_Volume': 10000,
            'Average_Daily_Traffic': 50,
            'Heavy_Vehicle_Percentage': 25.0,
            'Rainfall_Annual_mm': 1500.0,
            'Flood_Risk_Zone': False,
            'Coastal_Proximity_km': 50.0,
            'Total_Maintenance_Count': 0,
            'Cost_Last_Maintenance': 0.0,
            'Has_Cracks': image_metadata.get('crack_score', 0) > 0.3,
            'Has_Corrosion': image_metadata.get('corrosion_score', 0) > 0.3,
            'Has_Settlement': False,
            'Has_Spalling': image_metadata.get('spalling_score', 0) > 0.3,
            'Infrastructure_Age': 24,
            'Remaining_Design_Life': 51,
            'Load_Capacity_Remaining': 75.0,
            'Last_Inspection_Date': today,
            'Days_Since_Inspection': 0,
            'Last_Maintenance_Date': today,
            'Days_Since_Last_Maintenance': 0,
            'Days_Until_Maintenance': 30
        }
    
    def save_dataset(self):
        """Save updated dataset."""
        if self.df is not None:
            self.df.to_csv(self.dataset_path, index=False)
            logger.info(f"Dataset saved: {len(self.df)} assets")


class RealWorldPredictionEngine:
    """Generate real-world predictions based on actual data."""
    
    def __init__(self, model, dataset_path: str):
        self.model = model
        self.dataset_path = dataset_path
        self.df = pd.read_csv(dataset_path) if Path(dataset_path).exists() else None
    
    def predict_with_real_data(
        self,
        bridge_id: str,
        image_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Make prediction using real-world data.
        
        Returns comprehensive prediction with:
        - Days until maintenance
        - Confidence bounds
        - Risk factors
        - Recommended actions
        """
        if self.df is None:
            raise ValueError("Dataset not loaded")
        
        asset = self.df[self.df['Bridge_ID'] == bridge_id]
        if len(asset) == 0:
            raise ValueError(f"Bridge {bridge_id} not found")
        
        asset_data = asset.iloc[0]
        
        # Prepare features
        X_tabular = pd.DataFrame([asset_data])
        
        if image_metadata is None:
            image_metadata = {
                'crack_score': asset_data.get('Surface_Condition_Rating', 0) / 10,
                'corrosion_score': 0.0,
                'spalling_score': 0.0,
                'anomaly_score': asset_data.get('Current_Condition_Index', 0) / 100
            }
        
        X_image = [image_metadata]
        
        # Get prediction
        prediction_result = self.model.predict_with_risk_trend(X_tabular, X_image)
        
        days_until_maintenance = prediction_result['days_until_maintenance'][0]
        
        # Calculate risk factors
        risk_factors = self._calculate_risk_factors(asset_data, image_metadata)
        
        # Determine urgency
        urgency_level = self._determine_urgency(days_until_maintenance, risk_factors)
        
        # Confidence score
        confidence_score = self._calculate_confidence(asset_data, image_metadata)
        
        return {
            'bridge_id': bridge_id,
            'days_until_maintenance': float(days_until_maintenance),
            'lower_bound': float(prediction_result['lower_bound'][0]),
            'upper_bound': float(prediction_result['upper_bound'][0]),
            'risk_trend': prediction_result['risk_trend'][0],
            'urgency_level': urgency_level,
            'confidence_score': confidence_score,
            'image_condition_score': image_metadata.get('anomaly_score', 0),
            'risk_factors': risk_factors,
            'recommended_actions': self._get_recommendations(
                days_until_maintenance, urgency_level, risk_factors
            )
        }
    
    def _calculate_risk_factors(self, asset_data: pd.Series, image_metadata: Dict) -> Dict:
        """Calculate individual risk factors."""
        return {
            'age_factor': min(asset_data.get('Infrastructure_Age', 0) / 50, 1.0),
            'traffic_factor': min(asset_data.get('Annual_Traffic_Volume', 0) / 100000, 1.0),
            'condition_factor': image_metadata.get('anomaly_score', 0),
            'environmental_factor': (
                0.5 if asset_data.get('Flood_Risk_Zone', False) else 0.0
            ) + (
                0.3 if asset_data.get('Coastal_Proximity_km', 100) < 50 else 0.0
            ),
            'maintenance_overdue_factor': max(
                asset_data.get('Days_Since_Last_Maintenance', 0) / 1000, 0
            )
        }
    
    def _determine_urgency(self, days_until_maintenance: float, risk_factors: Dict) -> str:
        """Determine urgency level."""
        avg_risk = np.mean(list(risk_factors.values()))
        
        if days_until_maintenance < 15 or avg_risk > 0.7:
            return "CRITICAL"
        elif days_until_maintenance < 30 or avg_risk > 0.5:
            return "HIGH"
        elif days_until_maintenance < 60 or avg_risk > 0.3:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _calculate_confidence(self, asset_data: pd.Series, image_metadata: Dict) -> float:
        """Calculate prediction confidence score."""
        # Higher confidence with recent inspection
        days_since_inspection = asset_data.get('Days_Since_Inspection', 365)
        inspection_confidence = max(1.0 - (days_since_inspection / 365), 0.3)
        
        # Higher confidence with image data
        image_confidence = 0.9 if image_metadata.get('anomaly_score', 0) > 0 else 0.7
        
        return (inspection_confidence + image_confidence) / 2
    
    def _get_recommendations(
        self,
        days_until_maintenance: float,
        urgency_level: str,
        risk_factors: Dict
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if urgency_level == "CRITICAL":
            recommendations.append("Schedule immediate inspection and maintenance")
            recommendations.append("Restrict heavy vehicle traffic if possible")
        elif urgency_level == "HIGH":
            recommendations.append("Schedule maintenance within 2 weeks")
            recommendations.append("Increase inspection frequency")
        elif urgency_level == "MEDIUM":
            recommendations.append("Schedule maintenance within 1-2 months")
            recommendations.append("Monitor condition closely")
        
        if risk_factors.get('condition_factor', 0) > 0.6:
            recommendations.append("Conduct detailed structural assessment")
        
        if risk_factors.get('environmental_factor', 0) > 0.5:
            recommendations.append("Implement protective measures against environmental damage")
        
        if risk_factors.get('traffic_factor', 0) > 0.7:
            recommendations.append("Consider traffic management strategies")
        
        return recommendations

"""
Coordinate-based lookup service for finding existing bridges and historical data.
Enables users to search by GPS coordinates and retrieve/update bridge information.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class BridgeHistoryRecord:
    """Historical record for a bridge."""
    date: str
    condition_index: float
    crack_severity: float
    corrosion_index: float
    anomaly_score: float
    days_until_maintenance: int
    inspection_notes: Optional[str] = None


@dataclass
class BridgeData:
    """Complete bridge data with history."""
    bridge_id: str
    name: str
    latitude: float
    longitude: float
    distance_from_query_km: float
    current_condition_index: float
    days_until_maintenance: int
    urgency_level: str
    infrastructure_age: int
    annual_traffic_volume: int
    last_inspection_date: str
    image_condition_score: Optional[float] = None
    crack_severity: Optional[float] = None
    corrosion_index: Optional[float] = None
    anomaly_score: Optional[float] = None
    risk_score: Optional[float] = None
    risk_trend: Optional[str] = None
    geo_confidence: Optional[float] = None
    image_source: Optional[str] = None


class CoordinateLookupService:
    """Service for coordinate-based bridge lookup and historical data retrieval."""
    
    def __init__(self, dataset_path: str):
        """Initialize with dataset path."""
        self.dataset_path = dataset_path
        self.df = pd.read_csv(dataset_path)
        self.history_records = {}  # In-memory history cache
        self._load_history()
    
    def _load_history(self):
        """Load historical records if available."""
        try:
            # Check if history file exists
            history_path = self.dataset_path.replace('.csv', '_history.csv')
            if pd.io.common.file_exists(history_path):
                history_df = pd.read_csv(history_path)
                for bridge_id in history_df['Bridge_ID'].unique():
                    bridge_history = history_df[history_df['Bridge_ID'] == bridge_id]
                    self.history_records[bridge_id] = bridge_history.to_dict('records')
                logger.info(f"Loaded history for {len(self.history_records)} bridges")
        except Exception as e:
            logger.warning(f"Could not load history: {e}")
    
    def find_nearby_bridges(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 5.0,
        limit: int = 10
    ) -> List[BridgeData]:
        """
        Find bridges near given coordinates.
        
        Args:
            latitude: Query latitude
            longitude: Query longitude
            radius_km: Search radius in kilometers
            limit: Maximum number of results
        
        Returns:
            List of BridgeData sorted by distance
        """
        if latitude is None or longitude is None:
            logger.warning("Invalid coordinates provided")
            return []
        
        # Calculate distances using Haversine formula
        distances = self._calculate_distances(latitude, longitude)
        
        # Filter by radius
        nearby = distances[distances['distance_km'] <= radius_km].copy()
        
        if len(nearby) == 0:
            logger.info(f"No bridges found within {radius_km}km of ({latitude}, {longitude})")
            return []
        
        # Sort by distance and limit results
        nearby = nearby.sort_values('distance_km').head(limit)
        
        # Convert to BridgeData objects
        results = []
        for _, row in nearby.iterrows():
            bridge_data = self._row_to_bridge_data(row)
            results.append(bridge_data)
        
        logger.info(f"Found {len(results)} bridges near ({latitude}, {longitude})")
        return results
    
    def find_exact_bridge(self, bridge_id: str) -> Optional[BridgeData]:
        """
        Find specific bridge by ID.
        
        Args:
            bridge_id: Bridge identifier
        
        Returns:
            BridgeData or None if not found
        """
        matches = self.df[self.df['Bridge_ID'] == bridge_id]
        if len(matches) == 0:
            logger.warning(f"Bridge {bridge_id} not found")
            return None
        
        row = matches.iloc[0]
        return self._row_to_bridge_data(row)
    
    def get_bridge_history(self, bridge_id: str) -> List[BridgeHistoryRecord]:
        """
        Get historical inspection records for a bridge.
        
        Args:
            bridge_id: Bridge identifier
        
        Returns:
            List of historical records sorted by date (newest first)
        """
        if bridge_id not in self.history_records:
            logger.info(f"No history found for {bridge_id}")
            return []
        
        records = self.history_records[bridge_id]
        # Sort by date descending
        records = sorted(records, key=lambda x: x.get('date', ''), reverse=True)
        return records
    
    def get_bridge_analysis(self, bridge_id: str) -> Dict:
        """
        Get comprehensive analysis for a bridge including current state and history.
        
        Args:
            bridge_id: Bridge identifier
        
        Returns:
            Dictionary with current data and historical trends
        """
        bridge_data = self.find_exact_bridge(bridge_id)
        if not bridge_data:
            return {"error": f"Bridge {bridge_id} not found"}
        
        history = self.get_bridge_history(bridge_id)
        
        # Calculate trends
        trends = self._calculate_trends(history)
        
        return {
            "bridge_id": bridge_id,
            "current_data": asdict(bridge_data),
            "history": [asdict(self._dict_to_history_record(h)) for h in history],
            "trends": trends,
            "analysis": self._generate_analysis(bridge_data, trends)
        }
    
    def update_bridge_data(
        self,
        bridge_id: str,
        updates: Dict,
        inspection_notes: Optional[str] = None
    ) -> Dict:
        """
        Update bridge data with new information from user.
        
        Args:
            bridge_id: Bridge identifier
            updates: Dictionary of field updates
            inspection_notes: Optional inspection notes
        
        Returns:
            Update result with success status and details
        """
        # Find bridge
        idx = self.df[self.df['Bridge_ID'] == bridge_id].index
        if len(idx) == 0:
            return {
                "success": False,
                "message": f"Bridge {bridge_id} not found",
                "bridge_id": bridge_id
            }
        
        idx = idx[0]
        
        # Archive current state to history
        self._archive_to_history(bridge_id, idx)
        
        # Apply updates
        valid_updates = {}
        for key, value in updates.items():
            if key in self.df.columns:
                self.df.loc[idx, key] = value
                valid_updates[key] = value
            else:
                logger.warning(f"Column {key} not found in dataset")
        
        # Update metadata
        self.df.loc[idx, 'Last_Inspection_Date'] = datetime.now().strftime('%Y-%m-%d')
        self.df.loc[idx, 'Days_Since_Inspection'] = 0
        
        # Save dataset
        self.save_dataset()
        
        return {
            "success": True,
            "message": f"Updated {bridge_id} with {len(valid_updates)} fields",
            "bridge_id": bridge_id,
            "updates": valid_updates,
            "inspection_notes": inspection_notes,
            "timestamp": datetime.now().isoformat()
        }
    
    def add_new_bridge(
        self,
        bridge_id: str,
        name: str,
        latitude: float,
        longitude: float,
        bridge_data: Dict
    ) -> Dict:
        """
        Add a new bridge to the dataset.
        
        Args:
            bridge_id: Unique bridge identifier
            name: Bridge name
            latitude: Bridge latitude
            longitude: Bridge longitude
            bridge_data: Additional bridge attributes
        
        Returns:
            Result with success status
        """
        # Check if bridge already exists
        if len(self.df[self.df['Bridge_ID'] == bridge_id]) > 0:
            return {
                "success": False,
                "message": f"Bridge {bridge_id} already exists",
                "bridge_id": bridge_id
            }
        
        # Prepare new row
        new_row = {
            'Bridge_ID': bridge_id,
            'Bridge_Name': name,
            'Location_Latitude': latitude,
            'Location_Longitude': longitude,
            'Last_Inspection_Date': datetime.now().strftime('%Y-%m-%d'),
            'Days_Since_Inspection': 0,
            'Days_Until_Maintenance': bridge_data.get('Days_Until_Maintenance', 30),
            'Current_Condition_Index': bridge_data.get('Current_Condition_Index', 50),
            'Infrastructure_Age': bridge_data.get('Infrastructure_Age', 10),
            'Annual_Traffic_Volume': bridge_data.get('Annual_Traffic_Volume', 10000),
            'Days_Since_Last_Maintenance': bridge_data.get('Days_Since_Last_Maintenance', 365),
        }
        
        # Add optional fields
        for key in ['Crack_Severity', 'Corrosion_Index', 'Anomaly_Score', 'Image_Condition_Score']:
            if key in bridge_data:
                new_row[key] = bridge_data[key]
        
        # Add to dataframe
        self.df = pd.concat([self.df, pd.DataFrame([new_row])], ignore_index=True)
        
        # Save dataset
        self.save_dataset()
        
        logger.info(f"Added new bridge: {bridge_id}")
        
        return {
            "success": True,
            "message": f"Added new bridge {bridge_id}",
            "bridge_id": bridge_id,
            "data": new_row,
            "timestamp": datetime.now().isoformat()
        }
    
    def save_dataset(self) -> bool:
        """Save updated dataset to CSV."""
        try:
            self.df.to_csv(self.dataset_path, index=False)
            logger.info(f"Dataset saved to {self.dataset_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save dataset: {e}")
            return False
    
    def save_history(self) -> bool:
        """Save history records to CSV."""
        try:
            history_path = self.dataset_path.replace('.csv', '_history.csv')
            history_records = []
            for bridge_id, records in self.history_records.items():
                for record in records:
                    record['Bridge_ID'] = bridge_id
                    history_records.append(record)
            
            if history_records:
                history_df = pd.DataFrame(history_records)
                history_df.to_csv(history_path, index=False)
                logger.info(f"History saved to {history_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save history: {e}")
            return False
    
    # ========================================================================
    # Private Helper Methods
    # ========================================================================
    
    def _calculate_distances(self, lat: float, lon: float) -> pd.DataFrame:
        """Calculate Haversine distances from query point to all bridges."""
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
                lat, lon,
                row['Location_Latitude'], row['Location_Longitude']
            )
            distances.append({
                'index': idx,
                'distance_km': dist,
                **row.to_dict()
            })
        
        return pd.DataFrame(distances)
    
    def _row_to_bridge_data(self, row) -> BridgeData:
        """Convert dataframe row to BridgeData object."""
        # Calculate urgency level
        days_until = row.get('Days_Until_Maintenance', 30)
        if days_until <= 15:
            urgency = "Critical"
        elif days_until <= 30:
            urgency = "High"
        elif days_until <= 60:
            urgency = "Medium"
        else:
            urgency = "Low"
        
        return BridgeData(
            bridge_id=row.get('Bridge_ID', ''),
            name=row.get('Bridge_Name', ''),
            latitude=row.get('Location_Latitude', 0),
            longitude=row.get('Location_Longitude', 0),
            distance_from_query_km=row.get('distance_km', 0),
            current_condition_index=row.get('Current_Condition_Index', 0),
            days_until_maintenance=int(row.get('Days_Until_Maintenance', 30)),
            urgency_level=urgency,
            infrastructure_age=int(row.get('Infrastructure_Age', 0)),
            annual_traffic_volume=int(row.get('Annual_Traffic_Volume', 0)),
            last_inspection_date=row.get('Last_Inspection_Date', ''),
            image_condition_score=row.get('Image_Condition_Score'),
            crack_severity=row.get('Crack_Severity'),
            corrosion_index=row.get('Corrosion_Index'),
            anomaly_score=row.get('Anomaly_Score'),
            risk_score=row.get('Risk_Score'),
            risk_trend=row.get('Risk_Trend'),
            geo_confidence=row.get('Geo_Confidence'),
            image_source=row.get('Image_Source')
        )
    
    def _archive_to_history(self, bridge_id: str, idx: int):
        """Archive current bridge state to history."""
        row = self.df.iloc[idx]
        record = {
            'date': datetime.now().isoformat(),
            'condition_index': row.get('Current_Condition_Index', 0),
            'crack_severity': row.get('Crack_Severity', 0),
            'corrosion_index': row.get('Corrosion_Index', 0),
            'anomaly_score': row.get('Anomaly_Score', 0),
            'days_until_maintenance': int(row.get('Days_Until_Maintenance', 30)),
            'inspection_notes': None
        }
        
        if bridge_id not in self.history_records:
            self.history_records[bridge_id] = []
        
        self.history_records[bridge_id].append(record)
        logger.info(f"Archived state for {bridge_id}")
    
    def _dict_to_history_record(self, d: Dict) -> BridgeHistoryRecord:
        """Convert dictionary to BridgeHistoryRecord."""
        return BridgeHistoryRecord(
            date=d.get('date', ''),
            condition_index=d.get('condition_index', 0),
            crack_severity=d.get('crack_severity', 0),
            corrosion_index=d.get('corrosion_index', 0),
            anomaly_score=d.get('anomaly_score', 0),
            days_until_maintenance=d.get('days_until_maintenance', 0),
            inspection_notes=d.get('inspection_notes')
        )
    
    def _calculate_trends(self, history: List[Dict]) -> Dict:
        """Calculate trends from historical data."""
        if len(history) < 2:
            return {
                "condition_trend": "insufficient_data",
                "maintenance_urgency_trend": "insufficient_data",
                "records_count": len(history)
            }
        
        # Sort by date ascending
        sorted_history = sorted(history, key=lambda x: x.get('date', ''))
        
        # Calculate condition trend
        first_condition = sorted_history[0].get('condition_index', 0)
        last_condition = sorted_history[-1].get('condition_index', 0)
        condition_change = last_condition - first_condition
        
        if condition_change > 5:
            condition_trend = "deteriorating"
        elif condition_change < -5:
            condition_trend = "improving"
        else:
            condition_trend = "stable"
        
        # Calculate maintenance urgency trend
        first_days = sorted_history[0].get('days_until_maintenance', 30)
        last_days = sorted_history[-1].get('days_until_maintenance', 30)
        days_change = last_days - first_days
        
        if days_change < -10:
            urgency_trend = "increasing"
        elif days_change > 10:
            urgency_trend = "decreasing"
        else:
            urgency_trend = "stable"
        
        return {
            "condition_trend": condition_trend,
            "condition_change": float(condition_change),
            "maintenance_urgency_trend": urgency_trend,
            "maintenance_days_change": float(days_change),
            "records_count": len(history),
            "date_range": {
                "first": sorted_history[0].get('date', ''),
                "last": sorted_history[-1].get('date', '')
            }
        }
    
    def _generate_analysis(self, bridge_data: BridgeData, trends: Dict) -> Dict:
        """Generate analysis summary for a bridge."""
        analysis = {
            "summary": "",
            "recommendations": [],
            "risk_level": bridge_data.urgency_level
        }
        
        # Generate summary
        if bridge_data.urgency_level == "Critical":
            analysis["summary"] = f"URGENT: {bridge_data.bridge_id} requires immediate maintenance (within {bridge_data.days_until_maintenance} days)"
            analysis["recommendations"].append("Schedule emergency inspection")
            analysis["recommendations"].append("Restrict traffic if necessary")
        elif bridge_data.urgency_level == "High":
            analysis["summary"] = f"HIGH PRIORITY: {bridge_data.bridge_id} needs maintenance soon (within {bridge_data.days_until_maintenance} days)"
            analysis["recommendations"].append("Schedule maintenance within 2 weeks")
            analysis["recommendations"].append("Increase inspection frequency")
        elif bridge_data.urgency_level == "Medium":
            analysis["summary"] = f"MEDIUM PRIORITY: {bridge_data.bridge_id} should be maintained (within {bridge_data.days_until_maintenance} days)"
            analysis["recommendations"].append("Schedule maintenance within 1-2 months")
        else:
            analysis["summary"] = f"LOW PRIORITY: {bridge_data.bridge_id} is in good condition"
            analysis["recommendations"].append("Continue regular monitoring")
        
        # Add trend-based recommendations
        if trends.get("condition_trend") == "deteriorating":
            analysis["recommendations"].append("Condition is deteriorating - increase monitoring frequency")
        elif trends.get("condition_trend") == "improving":
            analysis["recommendations"].append("Condition is improving - continue current maintenance schedule")
        
        return analysis

"""
Real-World API Handler
Provides endpoints for real-world data ingestion and prediction.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np
from datetime import datetime
import logging
from pathlib import Path
import sys
import os

from .real_world_data_ingestion import RealWorldDataCollector, RealWorldPredictionEngine
from .vision_service import VisionService

logger = logging.getLogger(__name__)


# ============================================================================
# Pydantic Models for Real-World Data
# ============================================================================

class ImageInspectionRequest(BaseModel):
    """Real-world image inspection request."""
    bridge_id: str = Field(..., description="Bridge identifier")
    latitude: float = Field(..., description="GPS latitude from image EXIF")
    longitude: float = Field(..., description="GPS longitude from image EXIF")
    crack_score: float = Field(..., ge=0, le=1, description="Crack severity (0-1)")
    corrosion_score: float = Field(..., ge=0, le=1, description="Corrosion level (0-1)")
    spalling_score: float = Field(..., ge=0, le=1, description="Spalling damage (0-1)")
    anomaly_score: float = Field(..., ge=0, le=1, description="Overall anomaly (0-1)")
    inspection_date: Optional[str] = Field(None, description="ISO format date")
    inspection_notes: Optional[str] = Field(None, description="Inspection notes")


class TrafficDataRequest(BaseModel):
    """Real traffic volume data."""
    bridge_id: str = Field(..., description="Bridge identifier")
    annual_traffic: int = Field(..., ge=0, description="Annual traffic volume")
    avg_daily_traffic: int = Field(..., ge=0, description="Average daily traffic")
    heavy_vehicle_percentage: float = Field(..., ge=0, le=100, description="Heavy vehicle %")


class MaintenanceRecordRequest(BaseModel):
    """Actual maintenance record."""
    bridge_id: str = Field(..., description="Bridge identifier")
    maintenance_date: str = Field(..., description="ISO format date")
    maintenance_cost: float = Field(..., ge=0, description="Maintenance cost")
    maintenance_type: str = Field(..., description="Type of maintenance")
    notes: Optional[str] = Field(None, description="Maintenance notes")


class EnvironmentalDataRequest(BaseModel):
    """Environmental/weather data."""
    bridge_id: str = Field(..., description="Bridge identifier")
    rainfall_annual_mm: float = Field(..., ge=0, description="Annual rainfall")
    flood_risk_zone: bool = Field(..., description="Is in flood risk zone")
    coastal_proximity_km: float = Field(..., ge=0, description="Distance to coast")


class RealWorldPredictionRequest(BaseModel):
    """Real-world prediction request."""
    bridge_id: str = Field(..., description="Bridge identifier")
    include_image_data: bool = Field(False, description="Include image condition data")
    image_metadata: Optional[Dict[str, float]] = Field(None, description="Image condition scores")


class RealWorldPredictionResponse(BaseModel):
    """Real-world prediction response."""
    bridge_id: str
    days_until_maintenance: float
    lower_bound: float
    upper_bound: float
    risk_trend: str
    urgency_level: str
    confidence_score: float
    image_condition_score: Optional[float]
    risk_factors: Dict[str, float]
    recommended_actions: List[str]
    prediction_timestamp: str


class DataIngestionResponse(BaseModel):
    """Data ingestion response."""
    success: bool
    bridge_id: str
    message: str
    updated_fields: Dict[str, Any]


class BridgeDataResponse(BaseModel):
    """Bridge data response."""
    bridge_id: str
    location: Dict[str, float]
    condition: Dict[str, Any]
    maintenance_history: Dict[str, Any]
    environmental_factors: Dict[str, Any]


# ============================================================================
# Real-World API Handler Class
# ============================================================================

class RealWorldAPIHandler:
    """Handle real-world data ingestion and prediction."""
    
    def __init__(self, dataset_path: str, model=None):
        self.dataset_path = dataset_path
        self.data_collector = RealWorldDataCollector(dataset_path)
        self.prediction_engine = RealWorldPredictionEngine(model, dataset_path) if model else None
        self.vision_service = VisionService()
    
    async def ingest_image_inspection(
        self,
        request: ImageInspectionRequest
    ) -> DataIngestionResponse:
        """Ingest real image inspection data."""
        try:
            image_metadata = {
                'crack_score': request.crack_score,
                'corrosion_score': request.corrosion_score,
                'spalling_score': request.spalling_score,
                'anomaly_score': request.anomaly_score
            }
            
            result = self.data_collector.ingest_image_inspection(
                bridge_id=request.bridge_id,
                latitude=request.latitude,
                longitude=request.longitude,
                image_metadata=image_metadata,
                inspection_date=request.inspection_date
            )
            
            self.data_collector.save_dataset()
            
            return DataIngestionResponse(
                success=True,
                bridge_id=request.bridge_id,
                message=f"Image inspection data ingested for {request.bridge_id}",
                updated_fields={
                    'condition_index': result.get('Current_Condition_Index'),
                    'surface_rating': result.get('Surface_Condition_Rating'),
                    'last_inspection': result.get('Last_Inspection_Date'),
                    'defects': {
                        'cracks': result.get('Has_Cracks'),
                        'corrosion': result.get('Has_Corrosion'),
                        'spalling': result.get('Has_Spalling')
                    }
                }
            )
        except Exception as e:
            logger.error(f"Image inspection ingestion failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def ingest_traffic_data(
        self,
        request: TrafficDataRequest
    ) -> DataIngestionResponse:
        """Ingest real traffic data."""
        try:
            result = self.data_collector.ingest_traffic_data(
                bridge_id=request.bridge_id,
                annual_traffic=request.annual_traffic,
                avg_daily_traffic=request.avg_daily_traffic,
                heavy_vehicle_percentage=request.heavy_vehicle_percentage
            )
            
            self.data_collector.save_dataset()
            
            return DataIngestionResponse(
                success=True,
                bridge_id=request.bridge_id,
                message=f"Traffic data ingested for {request.bridge_id}",
                updated_fields={
                    'annual_traffic': request.annual_traffic,
                    'avg_daily_traffic': request.avg_daily_traffic,
                    'heavy_vehicle_percentage': request.heavy_vehicle_percentage
                }
            )
        except Exception as e:
            logger.error(f"Traffic data ingestion failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def ingest_maintenance_record(
        self,
        request: MaintenanceRecordRequest
    ) -> DataIngestionResponse:
        """Ingest actual maintenance records."""
        try:
            result = self.data_collector.ingest_maintenance_record(
                bridge_id=request.bridge_id,
                maintenance_date=request.maintenance_date,
                maintenance_cost=request.maintenance_cost,
                maintenance_type=request.maintenance_type,
                notes=request.notes
            )
            
            self.data_collector.save_dataset()
            
            return DataIngestionResponse(
                success=True,
                bridge_id=request.bridge_id,
                message=f"Maintenance record ingested for {request.bridge_id}",
                updated_fields={
                    'maintenance_date': request.maintenance_date,
                    'maintenance_cost': request.maintenance_cost,
                    'maintenance_type': request.maintenance_type,
                    'total_maintenance_count': result.get('Total_Maintenance_Count')
                }
            )
        except Exception as e:
            logger.error(f"Maintenance record ingestion failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def ingest_environmental_data(
        self,
        request: EnvironmentalDataRequest
    ) -> DataIngestionResponse:
        """Ingest environmental data."""
        try:
            result = self.data_collector.ingest_environmental_data(
                bridge_id=request.bridge_id,
                rainfall_annual_mm=request.rainfall_annual_mm,
                flood_risk_zone=request.flood_risk_zone,
                coastal_proximity_km=request.coastal_proximity_km
            )
            
            self.data_collector.save_dataset()
            
            return DataIngestionResponse(
                success=True,
                bridge_id=request.bridge_id,
                message=f"Environmental data ingested for {request.bridge_id}",
                updated_fields={
                    'rainfall_annual_mm': request.rainfall_annual_mm,
                    'flood_risk_zone': request.flood_risk_zone,
                    'coastal_proximity_km': request.coastal_proximity_km
                }
            )
        except Exception as e:
            logger.error(f"Environmental data ingestion failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def predict_real_world(
        self,
        request: RealWorldPredictionRequest
    ) -> RealWorldPredictionResponse:
        """Make real-world prediction."""
        try:
            if self.prediction_engine is None:
                raise HTTPException(status_code=500, detail="Prediction model not loaded")
            
            image_metadata = request.image_metadata
            if request.include_image_data and not image_metadata:
                # Try to get from dataset
                df = pd.read_csv(self.dataset_path)
                asset = df[df['Bridge_ID'] == request.bridge_id]
                if len(asset) > 0:
                    asset_data = asset.iloc[0]
                    image_metadata = {
                        'crack_score': asset_data.get('Surface_Condition_Rating', 0) / 10,
                        'corrosion_score': 0.0,
                        'spalling_score': 0.0,
                        'anomaly_score': asset_data.get('Current_Condition_Index', 0) / 100
                    }
            
            prediction = self.prediction_engine.predict_with_real_data(
                bridge_id=request.bridge_id,
                image_metadata=image_metadata
            )
            
            return RealWorldPredictionResponse(
                **prediction,
                prediction_timestamp=datetime.now().isoformat()
            )
        except Exception as e:
            logger.error(f"Real-world prediction failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def get_bridge_data(self, bridge_id: str) -> BridgeDataResponse:
        """Get complete bridge data."""
        try:
            df = pd.read_csv(self.dataset_path)
            asset = df[df['Bridge_ID'] == bridge_id]
            
            if len(asset) == 0:
                raise HTTPException(status_code=404, detail=f"Bridge {bridge_id} not found")
            
            asset_data = asset.iloc[0]
            
            return BridgeDataResponse(
                bridge_id=bridge_id,
                location={
                    'latitude': float(asset_data.get('Location_Latitude', 0)),
                    'longitude': float(asset_data.get('Location_Longitude', 0)),
                    'district': str(asset_data.get('District', 'Unknown'))
                },
                condition={
                    'condition_index': float(asset_data.get('Current_Condition_Index', 0)),
                    'surface_rating': float(asset_data.get('Surface_Condition_Rating', 0)),
                    'structural_rating': float(asset_data.get('Structural_Rating', 0)),
                    'defects': {
                        'cracks': bool(asset_data.get('Has_Cracks', False)),
                        'corrosion': bool(asset_data.get('Has_Corrosion', False)),
                        'spalling': bool(asset_data.get('Has_Spalling', False)),
                        'settlement': bool(asset_data.get('Has_Settlement', False))
                    }
                },
                maintenance_history={
                    'total_count': int(asset_data.get('Total_Maintenance_Count', 0)),
                    'last_date': str(asset_data.get('Last_Maintenance_Date', 'Unknown')),
                    'days_since': int(asset_data.get('Days_Since_Last_Maintenance', 0)),
                    'last_cost': float(asset_data.get('Cost_Last_Maintenance', 0))
                },
                environmental_factors={
                    'rainfall_annual_mm': float(asset_data.get('Rainfall_Annual_mm', 0)),
                    'flood_risk_zone': bool(asset_data.get('Flood_Risk_Zone', False)),
                    'coastal_proximity_km': float(asset_data.get('Coastal_Proximity_km', 0))
                }
            )
        except Exception as e:
            logger.error(f"Failed to get bridge data: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def upload_and_process_image(
        self,
        file: UploadFile,
        bridge_id: str,
        inspection_notes: Optional[str] = None
    ) -> Dict:
        """Upload image and automatically extract data."""
        try:
            # Save file
            upload_dir = Path("uploads/images")
            upload_dir.mkdir(parents=True, exist_ok=True)
            
            file_path = upload_dir / f"{datetime.now().timestamp()}_{file.filename}"
            with open(file_path, "wb") as buffer:
                buffer.write(await file.read())
            
            # Process image
            image_metadata = self.vision_service.process_image(str(file_path))
            
            # Ingest data
            result = self.data_collector.ingest_image_inspection(
                bridge_id=bridge_id,
                latitude=image_metadata.latitude or 0.0,
                longitude=image_metadata.longitude or 0.0,
                image_metadata={
                    'crack_score': image_metadata.crack_score,
                    'corrosion_score': image_metadata.corrosion_score,
                    'spalling_score': image_metadata.spalling_score,
                    'anomaly_score': image_metadata.anomaly_score
                }
            )
            
            self.data_collector.save_dataset()
            
            return {
                'success': True,
                'bridge_id': bridge_id,
                'file_path': str(file_path),
                'image_metadata': {
                    'latitude': image_metadata.latitude,
                    'longitude': image_metadata.longitude,
                    'geo_source': image_metadata.geo_source,
                    'geo_confidence': image_metadata.geo_confidence,
                    'crack_score': image_metadata.crack_score,
                    'corrosion_score': image_metadata.corrosion_score,
                    'spalling_score': image_metadata.spalling_score,
                    'anomaly_score': image_metadata.anomaly_score
                },
                'updated_asset': result
            }
        except Exception as e:
            logger.error(f"Image upload and processing failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))

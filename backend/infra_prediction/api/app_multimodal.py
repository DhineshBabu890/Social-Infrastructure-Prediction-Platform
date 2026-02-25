"""
Enhanced Multi-Modal FastAPI Application
Supports image upload, vision-based condition extraction, and adaptive learning.
"""

from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np
import joblib
import os
import sys
import shutil
from datetime import datetime
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.vision_service import VisionService, ImageMetadata
from src.dataset_updater import DatasetUpdater
from src.retraining_orchestrator import RetrainingOrchestrator
from src.multimodal_model import MultiModalTransformer
from src.coordinate_lookup_service import CoordinateLookupService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('api_multimodal.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="CivicAI - Multi-Modal Infrastructure Intelligence Platform",
    description="""
    ## Adaptive, Perception-Aware Infrastructure Prediction System
    
    Next-generation ML platform combining:
    - **Multi-Modal Learning**: Image + tabular data fusion
    - **Continuous Learning**: Auto-updating dataset from image ingestion
    - **Advanced Models**: FT-Transformer + Vision Encoders
    - **Risk Adaptation**: Dynamic risk decay based on new evidence
    
    ### Key Features:
    - Image upload with EXIF geo-location extraction
    - Automatic condition scoring (cracks, corrosion, anomalies)
    - Asset matching and dataset auto-update
    - Multi-modal predictions with uncertainty bounds
    - Continuous retraining orchestration
    - Risk trend analysis
    """,
    version="2.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Pydantic Models
# ============================================================================

class ImageUploadRequest(BaseModel):
    """Image upload request."""
    asset_id: Optional[str] = Field(None, description="Optional asset ID for direct matching")
    inspection_notes: Optional[str] = Field(None, description="Inspection notes")


class ImageMetadataResponse(BaseModel):
    """Image metadata response."""
    latitude: Optional[float]
    longitude: Optional[float]
    timestamp: Optional[str]
    geo_source: str
    geo_confidence: float
    crack_score: float
    corrosion_score: float
    spalling_score: float
    anomaly_score: float


class DatasetUpdateResponse(BaseModel):
    """Dataset update response."""
    success: bool
    asset_id: Optional[str]
    updates: Dict[str, Any]
    message: str


class MultiModalPredictionRequest(BaseModel):
    """Multi-modal prediction request."""
    bridge_id: str
    image_features: Optional[Dict[str, float]] = Field(
        None,
        description="Image condition scores (crack_score, corrosion_score, etc.)"
    )


class MultiModalPredictionResponse(BaseModel):
    """Multi-modal prediction response."""
    bridge_id: str
    days_until_maintenance: float
    lower_bound: float
    upper_bound: float
    risk_trend: str
    urgency_level: str
    confidence_score: float
    image_condition_score: Optional[float]
    risk_factors: Dict[str, float]


class RetrainingStatusResponse(BaseModel):
    """Retraining status response."""
    status: str
    assets_retrained: List[str]
    dataset_updates: Dict[str, Any]
    cycle_duration_seconds: float
    errors: List[str]


class CoordinateLookupRequest(BaseModel):
    """Coordinate-based bridge lookup request."""
    latitude: float = Field(..., description="Query latitude")
    longitude: float = Field(..., description="Query longitude")
    radius_km: float = Field(5.0, description="Search radius in kilometers")
    limit: int = Field(10, description="Maximum number of results")


class BridgeUpdateRequest(BaseModel):
    """Bridge data update request."""
    bridge_id: str = Field(..., description="Bridge identifier")
    updates: Dict[str, Any] = Field(..., description="Fields to update")
    inspection_notes: Optional[str] = Field(None, description="Inspection notes")


class NewBridgeRequest(BaseModel):
    """New bridge registration request."""
    bridge_id: str = Field(..., description="Unique bridge identifier")
    name: str = Field(..., description="Bridge name")
    latitude: float = Field(..., description="Bridge latitude")
    longitude: float = Field(..., description="Bridge longitude")
    bridge_data: Dict[str, Any] = Field(..., description="Bridge attributes")


# ============================================================================
# Global Services
# ============================================================================

UPLOAD_DIR = Path("uploads/images")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

vision_service = VisionService()

# Get the directory where this script is located
script_dir = Path(__file__).parent.parent
dataset_path = script_dir / "data/processed/enhanced_training_data.csv"

logger.info(f"Script directory: {script_dir}")
logger.info(f"Looking for dataset at: {dataset_path}")

dataset_updater = DatasetUpdater(str(dataset_path))
retraining_orchestrator = RetrainingOrchestrator(str(dataset_path), str(script_dir / "models/multimodal_model.pkl"))
coordinate_lookup_service = CoordinateLookupService(str(dataset_path))

# Load existing data
df = None
try:
    if dataset_path.exists():
        df = pd.read_csv(dataset_path)
        logger.info(f"Loaded dataset with {len(df)} assets from {dataset_path}")
    else:
        logger.error(f"Dataset file not found at {dataset_path}")
except Exception as e:
    logger.error(f"Failed to load dataset: {e}", exc_info=True)
    df = None


# ============================================================================
# Image Upload & Processing Endpoints
# ============================================================================

@app.post("/upload-image", response_model=Dict[str, Any])
async def upload_image(
    file: UploadFile = File(...),
    asset_id: Optional[str] = Form(None),
    inspection_notes: Optional[str] = Form(None)
):
    """
    Upload infrastructure image for condition assessment and dataset update.
    
    - Extracts EXIF GPS coordinates
    - Analyzes image for structural defects
    - Matches to nearest asset
    - Updates dataset automatically
    """
    try:
        # Save uploaded file
        file_path = UPLOAD_DIR / f"{datetime.now().timestamp()}_{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Image uploaded: {file_path}")
        
        # Process image
        image_metadata = vision_service.process_image(str(file_path))
        
        # Update dataset
        update_result = dataset_updater.ingest_image_metadata(image_metadata, asset_id)
        
        if update_result["success"]:
            dataset_updater.save_dataset()
            logger.info(f"Dataset updated for {update_result['asset_id']}")
        
        return {
            "success": update_result["success"],
            "asset_id": update_result["asset_id"],
            "image_metadata": {
                "latitude": image_metadata.latitude,
                "longitude": image_metadata.longitude,
                "geo_source": image_metadata.geo_source,
                "geo_confidence": image_metadata.geo_confidence,
                "crack_score": image_metadata.crack_score,
                "corrosion_score": image_metadata.corrosion_score,
                "spalling_score": image_metadata.spalling_score,
                "anomaly_score": image_metadata.anomaly_score
            },
            "dataset_updates": update_result["updates"],
            "message": update_result["message"],
            "file_path": str(file_path)
        }
    
    except Exception as e:
        logger.error(f"Image upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/image-stats")
async def get_image_statistics():
    """Get statistics on image ingestion and dataset updates."""
    try:
        stats = dataset_updater.get_update_statistics()
        return {
            "total_assets": stats["total_assets"],
            "critical_assets": stats["critical_assets"],
            "high_priority": stats["high_priority"],
            "avg_condition_index": stats["avg_condition_index"],
            "last_update": stats["last_update"]
        }
    except Exception as e:
        logger.error(f"Failed to get image statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Multi-Modal Prediction Endpoints
# ============================================================================

@app.post("/predict-multimodal", response_model=MultiModalPredictionResponse)
async def predict_multimodal(request: MultiModalPredictionRequest):
    """
    Make prediction using multi-modal model (tabular + image features).
    
    Combines:
    - Tabular features (age, traffic, condition, etc.)
    - Image condition scores (cracks, corrosion, anomalies)
    - Risk decay from recent inspections
    """
    try:
        if df is None:
            raise HTTPException(status_code=500, detail="Dataset not loaded")
        
        # Find asset
        asset_row = df[df['Bridge_ID'] == request.bridge_id]
        if len(asset_row) == 0:
            raise HTTPException(status_code=404, detail=f"Asset {request.bridge_id} not found")
        
        asset_row = asset_row.iloc[0]
        
        # Prepare image features (use provided or defaults)
        if request.image_features:
            image_features = request.image_features
        else:
            image_features = {
                'crack_score': asset_row.get('Crack_Severity', 0) / 100,
                'corrosion_score': asset_row.get('Corrosion_Index', 0) / 100,
                'spalling_score': 0.0,
                'anomaly_score': asset_row.get('Anomaly_Score', 0) / 100
            }
        
        # Prepare tabular features
        X_tabular = pd.DataFrame([asset_row])
        X_image = [image_features]
        
        # Load or create model
        try:
            model = MultiModalTransformer.load("models/multimodal_model.pkl")
        except:
            logger.warning("Multi-modal model not found, using baseline prediction")
            # Fallback to formula-based prediction
            prediction = asset_row['Days_Until_Maintenance']
            uncertainty = prediction * 0.15
        else:
            prediction = model.predict(X_tabular, X_image)[0]
            uncertainty = abs(prediction) * 0.15
        
        # Calculate urgency
        if prediction <= 15:
            urgency = "Critical"
        elif prediction <= 30:
            urgency = "High"
        elif prediction <= 60:
            urgency = "Medium"
        else:
            urgency = "Low"
        
        # Risk factors
        risk_factors = {
            "condition_index": float(asset_row.get('Current_Condition_Index', 0)),
            "infrastructure_age": float(asset_row.get('Infrastructure_Age', 0)),
            "days_since_maintenance": float(asset_row.get('Days_Since_Last_Maintenance', 0)),
            "traffic_volume": float(asset_row.get('Annual_Traffic_Volume', 0)),
            "image_anomaly_score": float(image_features.get('anomaly_score', 0))
        }
        
        return MultiModalPredictionResponse(
            bridge_id=request.bridge_id,
            days_until_maintenance=float(prediction),
            lower_bound=float(max(prediction - uncertainty, 5)),
            upper_bound=float(prediction + uncertainty),
            risk_trend="stable",
            urgency_level=urgency,
            confidence_score=0.85,
            image_condition_score=float(image_features.get('anomaly_score', 0)) * 100,
            risk_factors=risk_factors
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Multi-modal prediction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Continuous Learning Endpoints
# ============================================================================

@app.post("/trigger-retraining", response_model=RetrainingStatusResponse)
async def trigger_retraining():
    """Trigger continuous retraining cycle."""
    try:
        result = retraining_orchestrator.execute_retraining_cycle()
        return RetrainingStatusResponse(
            status=result["status"],
            assets_retrained=result["assets_retrained"],
            dataset_updates=result["dataset_updates"],
            cycle_duration_seconds=result.get("cycle_duration_seconds", 0),
            errors=result["errors"]
        )
    except Exception as e:
        logger.error(f"Retraining trigger failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/retraining-stats")
async def get_retraining_statistics():
    """Get retraining statistics and history."""
    try:
        stats = retraining_orchestrator.get_retraining_statistics()
        return stats
    except Exception as e:
        logger.error(f"Failed to get retraining stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Coordinate-Based Lookup & Data Enrichment Endpoints
# ============================================================================

@app.post("/lookup-by-coordinates")
async def lookup_by_coordinates(request: CoordinateLookupRequest):
    """
    Find bridges near given GPS coordinates.
    
    Returns nearby bridges with their current condition and maintenance status.
    Useful for field inspections where you have GPS coordinates from an image.
    """
    try:
        bridges = coordinate_lookup_service.find_nearby_bridges(
            latitude=request.latitude,
            longitude=request.longitude,
            radius_km=request.radius_km,
            limit=request.limit
        )
        
        if not bridges:
            return {
                "success": False,
                "message": f"No bridges found within {request.radius_km}km",
                "query": {
                    "latitude": request.latitude,
                    "longitude": request.longitude,
                    "radius_km": request.radius_km
                },
                "results": []
            }
        
        return {
            "success": True,
            "message": f"Found {len(bridges)} bridges",
            "query": {
                "latitude": request.latitude,
                "longitude": request.longitude,
                "radius_km": request.radius_km
            },
            "results": [
                {
                    "bridge_id": b.bridge_id,
                    "name": b.name,
                    "latitude": b.latitude,
                    "longitude": b.longitude,
                    "distance_km": round(b.distance_from_query_km, 2),
                    "current_condition_index": b.current_condition_index,
                    "days_until_maintenance": b.days_until_maintenance,
                    "urgency_level": b.urgency_level,
                    "infrastructure_age": b.infrastructure_age,
                    "annual_traffic_volume": b.annual_traffic_volume,
                    "last_inspection_date": b.last_inspection_date,
                    "image_condition_score": b.image_condition_score,
                    "crack_severity": b.crack_severity,
                    "corrosion_index": b.corrosion_index,
                    "anomaly_score": b.anomaly_score
                }
                for b in bridges
            ]
        }
    except Exception as e:
        logger.error(f"Coordinate lookup failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/bridge/{bridge_id}/analysis")
async def get_bridge_analysis(bridge_id: str):
    """
    Get comprehensive analysis for a specific bridge.
    
    Returns:
    - Current condition and maintenance status
    - Historical inspection records
    - Condition trends
    - Maintenance recommendations
    """
    try:
        analysis = coordinate_lookup_service.get_bridge_analysis(bridge_id)
        
        if "error" in analysis:
            raise HTTPException(status_code=404, detail=analysis["error"])
        
        return {
            "success": True,
            "bridge_id": bridge_id,
            "analysis": analysis
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bridge analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/bridge/{bridge_id}/update")
async def update_bridge_data(bridge_id: str, request: BridgeUpdateRequest):
    """
    Update bridge data with new information from user inspection.
    
    This endpoint:
    1. Archives current state to history
    2. Updates specified fields
    3. Saves updated dataset
    4. Returns confirmation with changes
    
    Useful for enriching dataset with user-provided data after image analysis.
    """
    try:
        result = coordinate_lookup_service.update_bridge_data(
            bridge_id=bridge_id,
            updates=request.updates,
            inspection_notes=request.inspection_notes
        )
        
        if not result["success"]:
            raise HTTPException(status_code=404, detail=result["message"])
        
        return {
            "success": True,
            "bridge_id": bridge_id,
            "message": result["message"],
            "updates": result["updates"],
            "inspection_notes": result["inspection_notes"],
            "timestamp": result["timestamp"]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bridge update failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/bridge/register-new")
async def register_new_bridge(request: NewBridgeRequest):
    """
    Register a new bridge in the dataset.
    
    This endpoint allows users to add new bridges discovered during field inspections.
    The new bridge will be included in future predictions and monitoring.
    """
    try:
        result = coordinate_lookup_service.add_new_bridge(
            bridge_id=request.bridge_id,
            name=request.name,
            latitude=request.latitude,
            longitude=request.longitude,
            bridge_data=request.bridge_data
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        
        return {
            "success": True,
            "bridge_id": request.bridge_id,
            "message": result["message"],
            "data": result["data"],
            "timestamp": result["timestamp"]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bridge registration failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/bridge/{bridge_id}/history")
async def get_bridge_history(bridge_id: str):
    """
    Get historical inspection records for a bridge.
    
    Returns all previous inspections sorted by date (newest first).
    Useful for tracking maintenance history and condition trends.
    """
    try:
        history = coordinate_lookup_service.get_bridge_history(bridge_id)
        
        if not history:
            return {
                "success": True,
                "bridge_id": bridge_id,
                "message": "No history found",
                "history": []
            }
        
        return {
            "success": True,
            "bridge_id": bridge_id,
            "message": f"Found {len(history)} historical records",
            "history": history
        }
    except Exception as e:
        logger.error(f"History retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Health & Status Endpoints
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "dataset_loaded": df is not None,
        "dataset_size": len(df) if df is not None else 0
    }


@app.get("/system-status")
async def system_status():
    """Get comprehensive system status."""
    try:
        return {
            "timestamp": datetime.now().isoformat(),
            "dataset": {
                "loaded": df is not None,
                "size": len(df) if df is not None else 0,
                "path": dataset_path
            },
            "image_processing": {
                "upload_directory": str(UPLOAD_DIR),
                "images_uploaded": len(list(UPLOAD_DIR.glob("*")))
            },
            "retraining": retraining_orchestrator.get_retraining_statistics(),
            "services": {
                "vision_service": "active",
                "dataset_updater": "active",
                "retraining_orchestrator": "active"
            }
        }
    except Exception as e:
        logger.error(f"Failed to get system status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Backward Compatibility Endpoints (from original API)
# ============================================================================

@app.get("/search")
async def search_infrastructure(query: str = Query(..., min_length=1)):
    """Search infrastructure by name or ID."""
    try:
        if df is None:
            logger.error("Dataset not loaded")
            raise HTTPException(status_code=500, detail="Dataset not loaded")
        
        logger.info(f"Search query: {query}")
        logger.info(f"Dataset shape: {df.shape}")
        logger.info(f"Available columns: {df.columns.tolist()}")
        
        # Ensure columns exist
        if 'Bridge_ID' not in df.columns or 'District' not in df.columns:
            logger.error(f"Required columns missing. Available: {df.columns.tolist()}")
            raise HTTPException(status_code=500, detail="Dataset schema error: missing required columns")
        
        # Search in Bridge_ID and District columns
        mask = (df['Bridge_ID'].astype(str).str.contains(query, case=False, na=False)) | \
               (df['District'].astype(str).str.contains(query, case=False, na=False))
        results = df[mask]
        
        logger.info(f"Found {len(results)} results for query: {query}")
        
        if len(results) == 0:
            logger.info(f"No results found for query: {query}")
            return {
                "query": query,
                "results": [],
                "count": 0
            }
        
        # Format results to match frontend expectations
        formatted_results = []
        for _, row in results.iterrows():
            try:
                days_until = int(row['Days_Until_Maintenance']) if pd.notna(row['Days_Until_Maintenance']) else 0
                urgency = "Critical" if days_until <= 15 else \
                         "High" if days_until <= 30 else \
                         "Medium" if days_until <= 60 else "Low"
                
                formatted_results.append({
                    "bridge_id": str(row['Bridge_ID']),
                    "bridge_name": f"{row['District']} - {row['Bridge_ID']}",
                    "condition_index": float(row['Current_Condition_Index']) if pd.notna(row['Current_Condition_Index']) else 0.0,
                    "days_until_maintenance": days_until,
                    "age": int(row['Infrastructure_Age']) if pd.notna(row['Infrastructure_Age']) else 0,
                    "traffic_volume": int(row['Annual_Traffic_Volume']) if pd.notna(row['Annual_Traffic_Volume']) else 0,
                    "urgency_level": urgency
                })
            except Exception as row_error:
                logger.error(f"Error formatting result row: {row_error}")
                continue
        
        logger.info(f"Returning {len(formatted_results)} formatted results")
        return {
            "query": query,
            "results": formatted_results,
            "count": len(formatted_results)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    """Root endpoint with API documentation."""
    return {
        "name": "CivicAI - Multi-Modal Infrastructure Intelligence Platform",
        "version": "2.0",
        "status": "active",
        "endpoints": {
            "image_upload": "/upload-image",
            "multimodal_prediction": "/predict-multimodal",
            "retraining": "/trigger-retraining",
            "coordinate_lookup": "/lookup-by-coordinates",
            "bridge_analysis": "/bridge/{bridge_id}/analysis",
            "bridge_update": "/bridge/{bridge_id}/update",
            "bridge_register": "/bridge/register-new",
            "bridge_history": "/bridge/{bridge_id}/history",
            "health": "/health",
            "system_status": "/system-status",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

# API Integration Guide - Real-World System

## Overview

This guide shows how to integrate the real-world data system into your existing FastAPI application.

## Step 1: Import Real-World Components

Add to your `app_multimodal.py`:

```python
from src.real_world_data_ingestion import RealWorldDataCollector, RealWorldPredictionEngine
from src.real_world_api_handler import (
    RealWorldAPIHandler,
    ImageInspectionRequest,
    TrafficDataRequest,
    MaintenanceRecordRequest,
    EnvironmentalDataRequest,
    RealWorldPredictionRequest,
    RealWorldPredictionResponse,
    DataIngestionResponse,
    BridgeDataResponse
)
```

## Step 2: Initialize Real-World Handler

```python
# After loading the model
real_world_handler = RealWorldAPIHandler(
    dataset_path="data/processed/enhanced_training_data.csv",
    model=model  # Your trained model
)
```

## Step 3: Add Real-World Endpoints

### Image Inspection Endpoint

```python
@app.post("/api/real-world/ingest-image-inspection", response_model=DataIngestionResponse)
async def ingest_image_inspection(request: ImageInspectionRequest):
    """Ingest real image inspection data."""
    return await real_world_handler.ingest_image_inspection(request)
```

### Traffic Data Endpoint

```python
@app.post("/api/real-world/ingest-traffic-data", response_model=DataIngestionResponse)
async def ingest_traffic_data(request: TrafficDataRequest):
    """Ingest real traffic data."""
    return await real_world_handler.ingest_traffic_data(request)
```

### Maintenance Record Endpoint

```python
@app.post("/api/real-world/ingest-maintenance-record", response_model=DataIngestionResponse)
async def ingest_maintenance_record(request: MaintenanceRecordRequest):
    """Ingest maintenance records."""
    return await real_world_handler.ingest_maintenance_record(request)
```

### Environmental Data Endpoint

```python
@app.post("/api/real-world/ingest-environmental-data", response_model=DataIngestionResponse)
async def ingest_environmental_data(request: EnvironmentalDataRequest):
    """Ingest environmental data."""
    return await real_world_handler.ingest_environmental_data(request)
```

### Real-World Prediction Endpoint

```python
@app.post("/api/real-world/predict", response_model=RealWorldPredictionResponse)
async def predict_real_world(request: RealWorldPredictionRequest):
    """Make real-world prediction."""
    return await real_world_handler.predict_real_world(request)
```

### Bridge Data Endpoint

```python
@app.get("/api/real-world/bridge/{bridge_id}", response_model=BridgeDataResponse)
async def get_bridge_data(bridge_id: str):
    """Get complete bridge data."""
    return await real_world_handler.get_bridge_data(bridge_id)
```

### Image Upload Endpoint

```python
@app.post("/api/real-world/upload-image")
async def upload_and_process_image(
    file: UploadFile = File(...),
    bridge_id: str = Form(...),
    inspection_notes: Optional[str] = Form(None)
):
    """Upload image and automatically extract data."""
    return await real_world_handler.upload_and_process_image(
        file, bridge_id, inspection_notes
    )
```

## Step 4: Complete Integration Example

Here's a complete updated `app_multimodal.py` section:

```python
"""
Enhanced Multi-Modal FastAPI Application with Real-World Data
"""

from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np
import joblib
import os
import sys
from datetime import datetime
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import real-world components
from src.real_world_data_ingestion import RealWorldDataCollector, RealWorldPredictionEngine
from src.real_world_api_handler import (
    RealWorldAPIHandler,
    ImageInspectionRequest,
    TrafficDataRequest,
    MaintenanceRecordRequest,
    EnvironmentalDataRequest,
    RealWorldPredictionRequest,
    RealWorldPredictionResponse,
    DataIngestionResponse,
    BridgeDataResponse
)
from src.vision_service import VisionService
from src.multimodal_model import MultiModalTransformer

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
    title="CivicAI - Real-World Infrastructure Intelligence Platform",
    description="Multi-modal ML platform with real-world data integration",
    version="3.0"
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
# Global Services
# ============================================================================

UPLOAD_DIR = Path("uploads/images")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

dataset_path = "data/processed/enhanced_training_data.csv"

# Load model
try:
    model = joblib.load("models/multimodal_model.pkl")
    logger.info("Loaded trained model")
except:
    logger.warning("Trained model not found, using untrained model")
    model = MultiModalTransformer()

# Initialize real-world handler
real_world_handler = RealWorldAPIHandler(
    dataset_path=dataset_path,
    model=model
)

# Load dataset
try:
    df = pd.read_csv(dataset_path)
    logger.info(f"Loaded dataset with {len(df)} assets")
except Exception as e:
    logger.error(f"Failed to load dataset: {e}")
    df = None

# ============================================================================
# Real-World Data Ingestion Endpoints
# ============================================================================

@app.post("/api/real-world/ingest-image-inspection", response_model=DataIngestionResponse)
async def ingest_image_inspection(request: ImageInspectionRequest):
    """
    Ingest real image inspection data.
    
    Extracts condition scores from infrastructure images and updates bridge records.
    """
    return await real_world_handler.ingest_image_inspection(request)


@app.post("/api/real-world/ingest-traffic-data", response_model=DataIngestionResponse)
async def ingest_traffic_data(request: TrafficDataRequest):
    """
    Ingest real traffic volume data.
    
    Updates traffic metrics from sensors or authorities.
    """
    return await real_world_handler.ingest_traffic_data(request)


@app.post("/api/real-world/ingest-maintenance-record", response_model=DataIngestionResponse)
async def ingest_maintenance_record(request: MaintenanceRecordRequest):
    """
    Ingest actual maintenance records.
    
    Logs maintenance performed with costs and dates.
    """
    return await real_world_handler.ingest_maintenance_record(request)


@app.post("/api/real-world/ingest-environmental-data", response_model=DataIngestionResponse)
async def ingest_environmental_data(request: EnvironmentalDataRequest):
    """
    Ingest environmental/weather data.
    
    Updates rainfall, flood risk, and coastal proximity data.
    """
    return await real_world_handler.ingest_environmental_data(request)


# ============================================================================
# Real-World Prediction Endpoints
# ============================================================================

@app.post("/api/real-world/predict", response_model=RealWorldPredictionResponse)
async def predict_real_world(request: RealWorldPredictionRequest):
    """
    Make real-world prediction with actual data.
    
    Combines tabular features and image condition scores for maintenance prediction.
    Returns days until maintenance, urgency level, and recommendations.
    """
    return await real_world_handler.predict_real_world(request)


@app.get("/api/real-world/bridge/{bridge_id}", response_model=BridgeDataResponse)
async def get_bridge_data(bridge_id: str):
    """
    Get complete bridge data.
    
    Returns location, condition, maintenance history, and environmental factors.
    """
    return await real_world_handler.get_bridge_data(bridge_id)


@app.post("/api/real-world/upload-image")
async def upload_and_process_image(
    file: UploadFile = File(...),
    bridge_id: str = Form(...),
    inspection_notes: Optional[str] = Form(None)
):
    """
    Upload infrastructure image and automatically extract data.
    
    - Extracts GPS coordinates from EXIF
    - Analyzes image for structural defects
    - Updates bridge record automatically
    """
    return await real_world_handler.upload_and_process_image(
        file, bridge_id, inspection_notes
    )


# ============================================================================
# Health Check & Status Endpoints
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "dataset_loaded": df is not None,
        "dataset_size": len(df) if df is not None else 0
    }


@app.get("/api/real-world/status")
async def get_status():
    """Get real-world system status."""
    try:
        stats = real_world_handler.data_collector.df.describe().to_dict()
        return {
            "status": "operational",
            "total_assets": len(real_world_handler.data_collector.df),
            "last_updated": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Status check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Batch Operations
# ============================================================================

@app.post("/api/real-world/batch-predict")
async def batch_predict(bridge_ids: List[str]):
    """
    Make predictions for multiple bridges.
    
    Returns predictions for all specified bridges.
    """
    try:
        results = []
        for bridge_id in bridge_ids:
            try:
                prediction = await predict_real_world(
                    RealWorldPredictionRequest(bridge_id=bridge_id)
                )
                results.append(prediction)
            except Exception as e:
                logger.error(f"Prediction failed for {bridge_id}: {e}")
                results.append({
                    "bridge_id": bridge_id,
                    "error": str(e)
                })
        
        return {
            "total": len(bridge_ids),
            "successful": len([r for r in results if "error" not in r]),
            "predictions": results
        }
    except Exception as e:
        logger.error(f"Batch prediction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Startup & Shutdown
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    logger.info("Real-World Data System initialized")
    logger.info(f"Dataset: {len(df) if df is not None else 0} assets")
    logger.info("API ready for requests")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Real-World Data System")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Step 5: Testing the Integration

### Test Image Inspection
```bash
curl -X POST http://localhost:8000/api/real-world/ingest-image-inspection \
  -H "Content-Type: application/json" \
  -d '{
    "bridge_id": "TN-BR-00001",
    "latitude": 13.033612,
    "longitude": 80.180114,
    "crack_score": 0.45,
    "corrosion_score": 0.32,
    "spalling_score": 0.18,
    "anomaly_score": 0.35
  }'
```

### Test Prediction
```bash
curl -X POST http://localhost:8000/api/real-world/predict \
  -H "Content-Type: application/json" \
  -d '{
    "bridge_id": "TN-BR-00001",
    "include_image_data": true
  }'
```

### Test Batch Prediction
```bash
curl -X POST http://localhost:8000/api/real-world/batch-predict \
  -H "Content-Type: application/json" \
  -d '["TN-BR-00001", "TN-BR-00002", "TN-BR-00003"]'
```

## Step 6: Error Handling

The system includes comprehensive error handling:

```python
# Bridge not found
{
  "detail": "Bridge TN-BR-INVALID not found"
}

# Invalid data
{
  "detail": "Validation error: crack_score must be 0-1"
}

# Server error
{
  "detail": "Failed to process prediction"
}
```

## Step 7: Logging

All operations are logged:

```
2026-02-19 10:15:00 - app - INFO - Image inspection ingested for TN-BR-00001
2026-02-19 10:15:01 - app - INFO - Prediction generated: 18.5 days
2026-02-19 10:15:02 - app - INFO - Dataset saved: 100 assets
```

## Performance Considerations

1. **Caching** - Cache predictions for 5-10 minutes
2. **Batch Processing** - Process multiple records together
3. **Async Operations** - Use async/await for I/O
4. **Database** - Consider using database for large datasets
5. **Monitoring** - Track API response times

## Deployment

### Docker Example

```dockerfile
FROM python:3.9

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "-m", "uvicorn", "backend.infra_prediction.api.app_multimodal:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables

```bash
DATASET_PATH=data/processed/enhanced_training_data.csv
MODEL_PATH=models/multimodal_model.pkl
LOG_LEVEL=INFO
UPLOAD_DIR=uploads/images
```

## Monitoring & Maintenance

1. **Check Health** - `GET /health`
2. **Monitor Logs** - Check `api_multimodal.log`
3. **Track Predictions** - Monitor accuracy over time
4. **Update Data** - Regularly ingest new data
5. **Retrain Models** - Periodically retrain with new data

## Next Steps

1. Deploy the updated API
2. Test all endpoints
3. Integrate with frontend
4. Set up data pipelines
5. Monitor performance
6. Collect feedback
7. Iterate and improve

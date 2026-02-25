# Real-World Data Integration Guide

## Overview

This guide explains how to integrate real-world infrastructure data into the prediction system. The system now supports:

1. **Image-based inspections** - Extract condition data from uploaded images
2. **Traffic data** - Real traffic volume and vehicle composition
3. **Maintenance records** - Actual maintenance history and costs
4. **Environmental data** - Weather, flood risk, coastal proximity
5. **Real-world predictions** - Predictions based on actual data

## Architecture

```
Image Upload
    ↓
Vision Service (EXIF extraction + condition scoring)
    ↓
Real-World Data Collector (validates & ingests)
    ↓
Enhanced Dataset
    ↓
Real-World Prediction Engine
    ↓
Actionable Predictions
```

## Data Ingestion Workflows

### 1. Image-Based Inspection

**Workflow:**
- Upload infrastructure image with GPS coordinates (EXIF)
- System extracts condition scores (cracks, corrosion, spalling)
- Data automatically updates bridge record
- Prediction recalculated with new data

**API Endpoint:**
```
POST /api/real-world/ingest-image-inspection
```

**Request:**
```json
{
  "bridge_id": "TN-BR-00001",
  "latitude": 13.033612,
  "longitude": 80.180114,
  "crack_score": 0.45,
  "corrosion_score": 0.32,
  "spalling_score": 0.18,
  "anomaly_score": 0.35,
  "inspection_date": "2026-02-19T10:01:00Z",
  "inspection_notes": "Surface cracks observed on main span"
}
```

**Response:**
```json
{
  "success": true,
  "bridge_id": "TN-BR-00001",
  "message": "Image inspection data ingested",
  "updated_fields": {
    "condition_index": 35.0,
    "surface_rating": 4.5,
    "last_inspection": "2026-02-19T10:01:00Z",
    "defects": {
      "cracks": true,
      "corrosion": true,
      "spalling": false
    }
  }
}
```

### 2. Traffic Data Ingestion

**Workflow:**
- Collect real traffic volume data from sensors/authorities
- Update annual and daily traffic metrics
- Adjust maintenance predictions based on load

**API Endpoint:**
```
POST /api/real-world/ingest-traffic-data
```

**Request:**
```json
{
  "bridge_id": "TN-BR-00001",
  "annual_traffic": 125000,
  "avg_daily_traffic": 342,
  "heavy_vehicle_percentage": 28.5
}
```

### 3. Maintenance Record Ingestion

**Workflow:**
- Log actual maintenance performed
- Track costs and maintenance type
- Update maintenance history
- Reset maintenance countdown

**API Endpoint:**
```
POST /api/real-world/ingest-maintenance-record
```

**Request:**
```json
{
  "bridge_id": "TN-BR-00001",
  "maintenance_date": "2026-02-15T09:00:00Z",
  "maintenance_cost": 45000.00,
  "maintenance_type": "Crack sealing and surface repair",
  "notes": "Sealed 12 cracks, applied protective coating"
}
```

### 4. Environmental Data Ingestion

**Workflow:**
- Update rainfall and flood risk data
- Track coastal proximity for corrosion risk
- Adjust predictions based on environmental factors

**API Endpoint:**
```
POST /api/real-world/ingest-environmental-data
```

**Request:**
```json
{
  "bridge_id": "TN-BR-00001",
  "rainfall_annual_mm": 1450.0,
  "flood_risk_zone": true,
  "coastal_proximity_km": 18.5
}
```

## Real-World Prediction

### Making Predictions with Real Data

**API Endpoint:**
```
POST /api/real-world/predict
```

**Request:**
```json
{
  "bridge_id": "TN-BR-00001",
  "include_image_data": true,
  "image_metadata": {
    "crack_score": 0.45,
    "corrosion_score": 0.32,
    "spalling_score": 0.18,
    "anomaly_score": 0.35
  }
}
```

**Response:**
```json
{
  "bridge_id": "TN-BR-00001",
  "days_until_maintenance": 18.5,
  "lower_bound": 15.7,
  "upper_bound": 21.3,
  "risk_trend": "decreasing",
  "urgency_level": "HIGH",
  "confidence_score": 0.92,
  "image_condition_score": 0.35,
  "risk_factors": {
    "age_factor": 0.24,
    "traffic_factor": 0.42,
    "condition_factor": 0.35,
    "environmental_factor": 0.65,
    "maintenance_overdue_factor": 0.18
  },
  "recommended_actions": [
    "Schedule maintenance within 2 weeks",
    "Increase inspection frequency",
    "Implement protective measures against environmental damage"
  ],
  "prediction_timestamp": "2026-02-19T10:15:00Z"
}
```

## Image Processing Pipeline

### Automatic Condition Scoring

When an image is uploaded, the system:

1. **Extracts EXIF GPS Data**
   - Latitude/Longitude from image metadata
   - Timestamp of inspection
   - High confidence (95%) for location

2. **Analyzes Image for Defects**
   - **Crack Detection**: Dark regions indicating surface breaks
   - **Corrosion Detection**: Color shifts (rust indicators)
   - **Spalling Detection**: Edge density and surface damage
   - **Anomaly Score**: Overall condition assessment

3. **Scores on 0-1 Scale**
   - 0.0 = No damage
   - 0.5 = Moderate damage
   - 1.0 = Severe damage

### Condition Index Calculation

```
Condition Index = (
  crack_score × 0.5 +
  corrosion_score × 0.3 +
  spalling_score × 0.2
) × 100
```

Range: 0-100 (higher = worse condition)

## Risk Factor Analysis

The prediction engine calculates five key risk factors:

### 1. Age Factor
- Infrastructure age / 50 years
- Older structures have higher maintenance risk

### 2. Traffic Factor
- Annual traffic volume / 100,000
- Higher traffic accelerates wear

### 3. Condition Factor
- Image-based anomaly score (0-1)
- Direct indicator of current state

### 4. Environmental Factor
- Flood risk zone: +0.5
- Coastal proximity < 50km: +0.3
- Environmental stressors increase degradation

### 5. Maintenance Overdue Factor
- Days since last maintenance / 1000
- Overdue maintenance increases risk

## Urgency Levels

| Level | Criteria | Action |
|-------|----------|--------|
| CRITICAL | Days < 15 OR Avg Risk > 0.7 | Immediate inspection & maintenance |
| HIGH | Days < 30 OR Avg Risk > 0.5 | Schedule within 2 weeks |
| MEDIUM | Days < 60 OR Avg Risk > 0.3 | Schedule within 1-2 months |
| LOW | Days ≥ 60 AND Avg Risk ≤ 0.3 | Routine monitoring |

## Integration Examples

### Python Client Example

```python
import requests
import json

BASE_URL = "http://localhost:8000/api/real-world"

# 1. Ingest image inspection
inspection_data = {
    "bridge_id": "TN-BR-00001",
    "latitude": 13.033612,
    "longitude": 80.180114,
    "crack_score": 0.45,
    "corrosion_score": 0.32,
    "spalling_score": 0.18,
    "anomaly_score": 0.35
}

response = requests.post(
    f"{BASE_URL}/ingest-image-inspection",
    json=inspection_data
)
print(response.json())

# 2. Make prediction
prediction_request = {
    "bridge_id": "TN-BR-00001",
    "include_image_data": True
}

response = requests.post(
    f"{BASE_URL}/predict",
    json=prediction_request
)
prediction = response.json()
print(f"Days until maintenance: {prediction['days_until_maintenance']}")
print(f"Urgency: {prediction['urgency_level']}")
print(f"Recommendations: {prediction['recommended_actions']}")
```

### cURL Examples

**Ingest Image Inspection:**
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

**Make Prediction:**
```bash
curl -X POST http://localhost:8000/api/real-world/predict \
  -H "Content-Type: application/json" \
  -d '{
    "bridge_id": "TN-BR-00001",
    "include_image_data": true
  }'
```

## Data Quality Guidelines

### Image Requirements
- Clear, well-lit photos of infrastructure
- GPS coordinates in EXIF data
- Timestamp for temporal tracking
- Multiple angles for comprehensive assessment

### Condition Scores
- Based on visual inspection
- 0-1 scale (0 = no damage, 1 = severe)
- Conservative estimates recommended
- Document inspection methodology

### Traffic Data
- From traffic sensors or authorities
- Annual and daily averages
- Heavy vehicle percentage (0-100)
- Updated regularly (monthly recommended)

### Maintenance Records
- Actual date performed
- Documented costs
- Type of maintenance
- Detailed notes for future reference

## Best Practices

1. **Regular Inspections**
   - Monthly for critical assets
   - Quarterly for high-priority
   - Semi-annually for medium/low

2. **Data Consistency**
   - Use standardized formats
   - Validate before ingestion
   - Track data sources

3. **Prediction Confidence**
   - Higher with recent inspections
   - Increases with image data
   - Validated against historical accuracy

4. **Action Planning**
   - Use urgency levels for prioritization
   - Consider risk factors in planning
   - Document maintenance performed

5. **Continuous Improvement**
   - Track prediction accuracy
   - Update models with new data
   - Refine condition scoring

## Troubleshooting

### Image Processing Issues
- Ensure EXIF data is present
- Check image format (JPG, PNG supported)
- Verify GPS coordinates are valid

### Prediction Discrepancies
- Verify all input data is current
- Check for missing fields
- Validate condition scores

### Data Ingestion Failures
- Confirm bridge_id exists in dataset
- Check data format and types
- Review error logs for details

## Future Enhancements

1. **Advanced Vision Models**
   - DINOv2 for landmark recognition
   - SAM for precise defect segmentation
   - Multi-modal fusion improvements

2. **Real-Time Monitoring**
   - IoT sensor integration
   - Continuous condition tracking
   - Automated alerts

3. **Predictive Analytics**
   - Failure probability estimation
   - Optimal maintenance scheduling
   - Budget forecasting

4. **Integration**
   - Government databases
   - Traffic management systems
   - Weather services

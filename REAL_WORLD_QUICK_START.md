# Real-World Data System - Quick Start Guide

## 5-Minute Setup

### 1. Run Example Script
```bash
cd backend/infra_prediction
python example_real_world_usage.py
```

This demonstrates all workflows with real data examples.

### 2. Key Concepts

**Image Inspection** → Extract condition from photos
```json
{
  "bridge_id": "TN-BR-00001",
  "latitude": 13.033612,
  "longitude": 80.180114,
  "crack_score": 0.45,
  "corrosion_score": 0.32,
  "spalling_score": 0.18,
  "anomaly_score": 0.35
}
```

**Real-World Prediction** → Get maintenance timeline
```json
{
  "days_until_maintenance": 18.5,
  "urgency_level": "HIGH",
  "confidence_score": 0.92,
  "recommended_actions": [
    "Schedule maintenance within 2 weeks",
    "Increase inspection frequency"
  ]
}
```

### 3. API Endpoints

| Endpoint | Purpose |
|----------|---------|
| `POST /api/real-world/ingest-image-inspection` | Add image data |
| `POST /api/real-world/ingest-traffic-data` | Add traffic data |
| `POST /api/real-world/ingest-maintenance-record` | Log maintenance |
| `POST /api/real-world/ingest-environmental-data` | Add environmental data |
| `POST /api/real-world/predict` | Get prediction |
| `GET /api/real-world/bridge/{id}` | Get bridge data |

## Common Workflows

### Workflow 1: Upload Image & Get Prediction

```python
import requests

# 1. Ingest image inspection
inspection = {
    "bridge_id": "TN-BR-00001",
    "latitude": 13.033612,
    "longitude": 80.180114,
    "crack_score": 0.45,
    "corrosion_score": 0.32,
    "spalling_score": 0.18,
    "anomaly_score": 0.35
}

requests.post(
    "http://localhost:8000/api/real-world/ingest-image-inspection",
    json=inspection
)

# 2. Get prediction
prediction = requests.post(
    "http://localhost:8000/api/real-world/predict",
    json={"bridge_id": "TN-BR-00001", "include_image_data": True}
).json()

print(f"Days until maintenance: {prediction['days_until_maintenance']}")
print(f"Urgency: {prediction['urgency_level']}")
```

### Workflow 2: Log Maintenance & Update

```python
# 1. Log maintenance performed
maintenance = {
    "bridge_id": "TN-BR-00001",
    "maintenance_date": "2026-02-15T09:00:00Z",
    "maintenance_cost": 45000.00,
    "maintenance_type": "Crack sealing and repair",
    "notes": "Sealed 12 cracks, applied protective coating"
}

requests.post(
    "http://localhost:8000/api/real-world/ingest-maintenance-record",
    json=maintenance
)

# 2. Get updated prediction
prediction = requests.post(
    "http://localhost:8000/api/real-world/predict",
    json={"bridge_id": "TN-BR-00001"}
).json()

print(f"New maintenance window: {prediction['days_until_maintenance']} days")
```

### Workflow 3: Batch Process Multiple Bridges

```python
bridges = [
    {"bridge_id": "TN-BR-00001", "annual_traffic": 125000},
    {"bridge_id": "TN-BR-00002", "annual_traffic": 85000},
    {"bridge_id": "TN-BR-00003", "annual_traffic": 150000}
]

for bridge in bridges:
    # Update traffic data
    requests.post(
        "http://localhost:8000/api/real-world/ingest-traffic-data",
        json={
            "bridge_id": bridge["bridge_id"],
            "annual_traffic": bridge["annual_traffic"],
            "avg_daily_traffic": bridge["annual_traffic"] // 365,
            "heavy_vehicle_percentage": 28.5
        }
    )
    
    # Get prediction
    pred = requests.post(
        "http://localhost:8000/api/real-world/predict",
        json={"bridge_id": bridge["bridge_id"]}
    ).json()
    
    print(f"{bridge['bridge_id']}: {pred['urgency_level']} urgency")
```

## Understanding Predictions

### Urgency Levels

```
CRITICAL  → Immediate action needed (< 15 days)
HIGH      → Schedule soon (< 30 days)
MEDIUM    → Plan ahead (< 60 days)
LOW       → Routine monitoring (> 60 days)
```

### Risk Factors

```
Age Factor              → How old is the bridge?
Traffic Factor         → How much traffic?
Condition Factor       → What's the current state?
Environmental Factor   → Flood risk? Coastal?
Maintenance Overdue    → When was last maintenance?
```

### Confidence Score

```
90-100%  → Very reliable (recent inspection + image data)
70-90%   → Reliable (good data available)
50-70%   → Moderate (limited data)
< 50%    → Use with caution (sparse data)
```

## Real-World Data Sources

### Image Data
- Upload infrastructure photos
- System extracts GPS from EXIF
- Analyzes for cracks, corrosion, spalling

### Traffic Data
- Traffic sensors on bridge
- Vehicle counting systems
- Heavy vehicle classification

### Maintenance Records
- Maintenance management system
- Work orders and invoices
- Inspection reports

### Environmental Data
- Weather stations
- Flood risk maps
- Coastal proximity data

## Troubleshooting

### "Bridge not found"
```
→ Check bridge_id exists in dataset
→ Use GET /api/real-world/bridge/{id} to verify
```

### "Invalid image data"
```
→ Ensure scores are 0-1 range
→ Check latitude/longitude are valid
→ Verify date format is ISO 8601
```

### "Prediction confidence too low"
```
→ Add more recent inspection data
→ Include image condition scores
→ Update traffic and maintenance records
```

## Performance Tips

1. **Batch Updates** - Process multiple records together
2. **Cache Results** - Store predictions temporarily
3. **Validate Early** - Check data before sending
4. **Monitor Accuracy** - Track prediction vs actual
5. **Update Regularly** - Fresh data = better predictions

## Integration Checklist

- [ ] Run example script successfully
- [ ] Understand API endpoints
- [ ] Test with sample data
- [ ] Connect to data sources
- [ ] Deploy API server
- [ ] Integrate frontend
- [ ] Set up monitoring
- [ ] Train on real data
- [ ] Validate predictions
- [ ] Go live

## Next: Detailed Guides

For more information:
- **Data Integration**: See `REAL_WORLD_DATA_GUIDE.md`
- **Frontend Integration**: See `REAL_WORLD_INTEGRATION.md`
- **System Overview**: See `REAL_WORLD_SYSTEM_SUMMARY.md`
- **Full Examples**: Run `example_real_world_usage.py`

## Support Resources

```
Documentation:
  - REAL_WORLD_DATA_GUIDE.md (comprehensive)
  - REAL_WORLD_INTEGRATION.md (frontend)
  - REAL_WORLD_SYSTEM_SUMMARY.md (overview)

Examples:
  - example_real_world_usage.py (Python)
  - REAL_WORLD_INTEGRATION.md (React)

API:
  - POST /api/real-world/ingest-image-inspection
  - POST /api/real-world/ingest-traffic-data
  - POST /api/real-world/ingest-maintenance-record
  - POST /api/real-world/ingest-environmental-data
  - POST /api/real-world/predict
  - GET /api/real-world/bridge/{id}
```

## Key Takeaways

✓ **Real Data** - System now uses actual infrastructure metrics
✓ **Image Analysis** - Automatic condition assessment
✓ **Smart Predictions** - Based on multiple risk factors
✓ **Actionable** - Specific recommendations with urgency
✓ **Scalable** - Works with any number of bridges
✓ **Continuous** - Improves with more data

---

**Ready to get started?** Run the example script and explore the API!

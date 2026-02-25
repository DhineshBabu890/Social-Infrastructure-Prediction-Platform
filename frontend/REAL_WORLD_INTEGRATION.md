# Frontend Real-World Data Integration Guide

## Overview

This guide explains how to integrate the frontend with the real-world data ingestion and prediction system.

## API Endpoints

### Base URL
```
http://localhost:8000/api/real-world
```

## Endpoints

### 1. Image Inspection Ingestion
**POST** `/ingest-image-inspection`

Upload inspection data from image analysis.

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
  "inspection_notes": "Surface cracks observed"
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
**POST** `/ingest-traffic-data`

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
**POST** `/ingest-maintenance-record`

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
**POST** `/ingest-environmental-data`

**Request:**
```json
{
  "bridge_id": "TN-BR-00001",
  "rainfall_annual_mm": 1450.0,
  "flood_risk_zone": true,
  "coastal_proximity_km": 18.5
}
```

### 5. Real-World Prediction
**POST** `/predict`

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

### 6. Get Bridge Data
**GET** `/bridge/{bridge_id}`

Get complete bridge data including location, condition, maintenance history, and environmental factors.

**Response:**
```json
{
  "bridge_id": "TN-BR-00001",
  "location": {
    "latitude": 13.033612,
    "longitude": 80.180114,
    "district": "Chennai"
  },
  "condition": {
    "condition_index": 35.0,
    "surface_rating": 4.5,
    "structural_rating": 7.0,
    "defects": {
      "cracks": true,
      "corrosion": true,
      "spalling": false,
      "settlement": false
    }
  },
  "maintenance_history": {
    "total_count": 5,
    "last_date": "2026-02-15T09:00:00Z",
    "days_since": 4,
    "last_cost": 45000.00
  },
  "environmental_factors": {
    "rainfall_annual_mm": 1450.0,
    "flood_risk_zone": true,
    "coastal_proximity_km": 18.5
  }
}
```

### 7. Upload and Process Image
**POST** `/upload-image` (multipart/form-data)

Upload image file and automatically extract and ingest data.

**Form Data:**
- `file`: Image file (JPG, PNG)
- `bridge_id`: Bridge identifier
- `inspection_notes`: Optional inspection notes

**Response:**
```json
{
  "success": true,
  "bridge_id": "TN-BR-00001",
  "file_path": "/uploads/images/1708345200.jpg",
  "image_metadata": {
    "latitude": 13.033612,
    "longitude": 80.180114,
    "geo_source": "exif",
    "geo_confidence": 0.95,
    "crack_score": 0.45,
    "corrosion_score": 0.32,
    "spalling_score": 0.18,
    "anomaly_score": 0.35
  },
  "updated_asset": {
    "Bridge_ID": "TN-BR-00001",
    "Current_Condition_Index": 35.0,
    "Last_Inspection_Date": "2026-02-19T10:15:00Z"
  }
}
```

## React Component Examples

### Image Upload Component

```typescript
import React, { useState } from 'react';

interface ImageUploadProps {
  bridgeId: string;
  onSuccess?: (data: any) => void;
}

export const ImageUploadComponent: React.FC<ImageUploadProps> = ({
  bridgeId,
  onSuccess
}) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleImageUpload = async (file: File) => {
    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('bridge_id', bridgeId);
      formData.append('inspection_notes', 'Field inspection');

      const response = await fetch(
        'http://localhost:8000/api/real-world/upload-image',
        {
          method: 'POST',
          body: formData
        }
      );

      if (!response.ok) {
        throw new Error('Upload failed');
      }

      const data = await response.json();
      onSuccess?.(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <input
        type="file"
        accept="image/*"
        onChange={(e) => {
          if (e.target.files?.[0]) {
            handleImageUpload(e.target.files[0]);
          }
        }}
        disabled={loading}
      />
      {loading && <p>Uploading...</p>}
      {error && <p style={{ color: 'red' }}>{error}</p>}
    </div>
  );
};
```

### Real-World Prediction Component

```typescript
import React, { useState, useEffect } from 'react';

interface PredictionData {
  bridge_id: string;
  days_until_maintenance: number;
  lower_bound: number;
  upper_bound: number;
  risk_trend: string;
  urgency_level: string;
  confidence_score: number;
  risk_factors: Record<string, number>;
  recommended_actions: string[];
}

interface RealWorldPredictionProps {
  bridgeId: string;
}

export const RealWorldPredictionComponent: React.FC<RealWorldPredictionProps> = ({
  bridgeId
}) => {
  const [prediction, setPrediction] = useState<PredictionData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchPrediction = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(
        'http://localhost:8000/api/real-world/predict',
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            bridge_id: bridgeId,
            include_image_data: true
          })
        }
      );

      if (!response.ok) {
        throw new Error('Prediction failed');
      }

      const data = await response.json();
      setPrediction(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPrediction();
  }, [bridgeId]);

  if (loading) return <div>Loading prediction...</div>;
  if (error) return <div style={{ color: 'red' }}>Error: {error}</div>;
  if (!prediction) return <div>No prediction available</div>;

  const getUrgencyColor = (level: string) => {
    switch (level) {
      case 'CRITICAL': return '#d32f2f';
      case 'HIGH': return '#f57c00';
      case 'MEDIUM': return '#fbc02d';
      case 'LOW': return '#388e3c';
      default: return '#666';
    }
  };

  return (
    <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
      <h3>Real-World Prediction</h3>
      
      <div style={{ marginBottom: '15px' }}>
        <strong>Days Until Maintenance:</strong> {prediction.days_until_maintenance.toFixed(1)}
        <div style={{ fontSize: '0.9em', color: '#666' }}>
          Range: [{prediction.lower_bound.toFixed(1)}, {prediction.upper_bound.toFixed(1)}]
        </div>
      </div>

      <div style={{ marginBottom: '15px' }}>
        <strong>Urgency Level:</strong>
        <span
          style={{
            marginLeft: '10px',
            padding: '4px 8px',
            backgroundColor: getUrgencyColor(prediction.urgency_level),
            color: 'white',
            borderRadius: '4px'
          }}
        >
          {prediction.urgency_level}
        </span>
      </div>

      <div style={{ marginBottom: '15px' }}>
        <strong>Confidence Score:</strong> {(prediction.confidence_score * 100).toFixed(1)}%
      </div>

      <div style={{ marginBottom: '15px' }}>
        <strong>Risk Trend:</strong> {prediction.risk_trend}
      </div>

      <div style={{ marginBottom: '15px' }}>
        <strong>Risk Factors:</strong>
        <ul>
          {Object.entries(prediction.risk_factors).map(([factor, value]) => (
            <li key={factor}>
              {factor}: {(value * 100).toFixed(1)}%
            </li>
          ))}
        </ul>
      </div>

      <div>
        <strong>Recommended Actions:</strong>
        <ul>
          {prediction.recommended_actions.map((action, idx) => (
            <li key={idx}>{action}</li>
          ))}
        </ul>
      </div>

      <button onClick={fetchPrediction} disabled={loading}>
        Refresh Prediction
      </button>
    </div>
  );
};
```

### Bridge Data Component

```typescript
import React, { useState, useEffect } from 'react';

interface BridgeData {
  bridge_id: string;
  location: {
    latitude: number;
    longitude: number;
    district: string;
  };
  condition: {
    condition_index: number;
    surface_rating: number;
    structural_rating: number;
    defects: {
      cracks: boolean;
      corrosion: boolean;
      spalling: boolean;
      settlement: boolean;
    };
  };
  maintenance_history: {
    total_count: number;
    last_date: string;
    days_since: number;
    last_cost: number;
  };
  environmental_factors: {
    rainfall_annual_mm: number;
    flood_risk_zone: boolean;
    coastal_proximity_km: number;
  };
}

interface BridgeDataComponentProps {
  bridgeId: string;
}

export const BridgeDataComponent: React.FC<BridgeDataComponentProps> = ({
  bridgeId
}) => {
  const [data, setData] = useState<BridgeData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch(
          `http://localhost:8000/api/real-world/bridge/${bridgeId}`
        );
        const result = await response.json();
        setData(result);
      } catch (err) {
        console.error('Failed to fetch bridge data:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [bridgeId]);

  if (loading) return <div>Loading...</div>;
  if (!data) return <div>No data available</div>;

  return (
    <div style={{ padding: '20px' }}>
      <h2>{data.bridge_id}</h2>

      <section>
        <h3>Location</h3>
        <p>District: {data.location.district}</p>
        <p>Coordinates: ({data.location.latitude}, {data.location.longitude})</p>
      </section>

      <section>
        <h3>Condition</h3>
        <p>Condition Index: {data.condition.condition_index.toFixed(1)}</p>
        <p>Surface Rating: {data.condition.surface_rating.toFixed(1)}/10</p>
        <p>Structural Rating: {data.condition.structural_rating.toFixed(1)}/10</p>
        <p>
          Defects:
          {data.condition.defects.cracks && ' Cracks'}
          {data.condition.defects.corrosion && ' Corrosion'}
          {data.condition.defects.spalling && ' Spalling'}
          {data.condition.defects.settlement && ' Settlement'}
        </p>
      </section>

      <section>
        <h3>Maintenance History</h3>
        <p>Total Maintenance: {data.maintenance_history.total_count}</p>
        <p>Last Maintenance: {data.maintenance_history.last_date}</p>
        <p>Days Since: {data.maintenance_history.days_since}</p>
        <p>Last Cost: ₹{data.maintenance_history.last_cost.toLocaleString()}</p>
      </section>

      <section>
        <h3>Environmental Factors</h3>
        <p>Annual Rainfall: {data.environmental_factors.rainfall_annual_mm}mm</p>
        <p>Flood Risk Zone: {data.environmental_factors.flood_risk_zone ? 'Yes' : 'No'}</p>
        <p>Coastal Proximity: {data.environmental_factors.coastal_proximity_km}km</p>
      </section>
    </div>
  );
};
```

## Integration Workflow

1. **User uploads image** → `ImageUploadComponent`
2. **Image processed** → Extract EXIF, condition scores
3. **Data ingested** → Update bridge record
4. **Prediction generated** → `RealWorldPredictionComponent`
5. **Display results** → Show urgency, recommendations

## Error Handling

```typescript
const handleApiError = (error: any) => {
  if (error.response?.status === 404) {
    return 'Bridge not found';
  } else if (error.response?.status === 500) {
    return 'Server error - please try again';
  } else {
    return 'An error occurred';
  }
};
```

## Best Practices

1. **Debounce API calls** - Avoid excessive requests
2. **Cache predictions** - Store results temporarily
3. **Validate input** - Check data before sending
4. **Handle errors gracefully** - Show user-friendly messages
5. **Show loading states** - Indicate processing
6. **Refresh on demand** - Allow manual updates

## Testing

```bash
# Test image upload
curl -X POST http://localhost:8000/api/real-world/upload-image \
  -F "file=@bridge.jpg" \
  -F "bridge_id=TN-BR-00001"

# Test prediction
curl -X POST http://localhost:8000/api/real-world/predict \
  -H "Content-Type: application/json" \
  -d '{"bridge_id":"TN-BR-00001","include_image_data":true}'

# Get bridge data
curl http://localhost:8000/api/real-world/bridge/TN-BR-00001
```

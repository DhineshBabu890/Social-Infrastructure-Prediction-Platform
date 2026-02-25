# Quick Reference: Search Functionality

## What Was Fixed

The search endpoint was returning **422 Unprocessable Entity** errors. This has been fixed by:

1. ✅ Fixing the dataset path to work from any directory
2. ✅ Adding proper type conversions for string searches
3. ✅ Adding null value handling
4. ✅ Improving error logging and debugging

## How to Test

### Option 1: Run Test Script (Recommended)

```bash
cd backend/infra_prediction
python test_search_endpoint.py
```

This will automatically test:
- API health
- Search by Bridge ID
- Search by District
- Coordinate lookup

### Option 2: Manual Testing

1. **Start Backend**:
```bash
cd backend/infra_prediction
python -m uvicorn api.app_multimodal:app --reload --host 0.0.0.0 --port 8000
```

2. **Start Frontend** (in another terminal):
```bash
cd frontend
npm run dev
```

3. **Test in Browser**:
   - Go to http://localhost:3000
   - Try searching for:
     - "TN-BR-00001" (Bridge ID)
     - "Tiruppur" (District name)
     - "tn" (Partial match)

### Option 3: Direct API Test

```bash
# Search by Bridge ID
curl "http://localhost:8000/search?query=TN-BR-00001"

# Search by District
curl "http://localhost:8000/search?query=Tiruppur"

# Coordinate lookup
curl -X POST http://localhost:8000/lookup-by-coordinates \
  -H "Content-Type: application/json" \
  -d '{"latitude": 10.517, "longitude": 78.663, "radius_km": 5.0, "limit": 10}'
```

## Expected Results

### Search Response Format
```json
{
  "query": "TN-BR-00001",
  "results": [
    {
      "bridge_id": "TN-BR-00001",
      "bridge_name": "Tiruppur - TN-BR-00001",
      "condition_index": 57.2,
      "days_until_maintenance": 15,
      "age": 16,
      "traffic_volume": 33221,
      "urgency_level": "Critical"
    }
  ],
  "count": 1
}
```

## Searchable Fields

- **Bridge ID**: e.g., "TN-BR-00001", "TN-BR-00002"
- **District**: e.g., "Tiruppur", "Tiruchirappalli", "Krishnagiri"
- **Partial matches**: e.g., "tn" matches both "Tiruppur" and "Tiruchirappalli"

## Urgency Levels

- 🔴 **Critical**: Days until maintenance ≤ 15
- 🟠 **High**: Days until maintenance ≤ 30
- 🟡 **Medium**: Days until maintenance ≤ 60
- 🟢 **Low**: Days until maintenance > 60

## Troubleshooting

| Issue | Solution |
|-------|----------|
| 422 Error | Check API logs for "Loaded dataset" message |
| No results | Try different search terms (Bridge ID or District) |
| API won't start | Verify dataset exists at `data/processed/enhanced_training_data.csv` |
| CORS errors | Ensure CORS middleware is enabled (it is by default) |

## Files Changed

- `backend/infra_prediction/api/app_multimodal.py` - Fixed search endpoint
- `frontend/components/BridgeSearch.tsx` - Improved error handling
- `backend/infra_prediction/test_search_endpoint.py` - New test script

## Key Improvements

1. **Robust Path Handling**: Dataset path now works from any directory
2. **Better Type Safety**: Explicit string conversion before searching
3. **Null Safety**: Proper handling of missing/NaN values
4. **Enhanced Logging**: Detailed logs for debugging
5. **Error Details**: Better error messages in responses

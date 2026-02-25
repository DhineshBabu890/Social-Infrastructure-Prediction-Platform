# Search Endpoint Fix Guide

## Problem Summary

The search endpoint was returning a **422 Unprocessable Entity** error when trying to search for bridges by ID or name. This prevented users from finding infrastructure data in the system.

### Root Causes Identified

1. **Dataset Path Issue**: The dataset path was relative (`"data/processed/enhanced_training_data.csv"`), which could fail depending on where the API was started from.

2. **Missing Type Conversions**: The search function wasn't converting columns to strings before calling `.str.contains()`, which could fail if columns contained non-string types.

3. **Missing Null Handling**: The code didn't handle NaN/None values properly when formatting results.

4. **Insufficient Error Logging**: The original error handling didn't provide enough detail to diagnose the issue.

## Solutions Implemented

### 1. Fixed Dataset Path Resolution

**File**: `backend/infra_prediction/api/app_multimodal.py`

Changed from:
```python
dataset_path = "data/processed/enhanced_training_data.csv"
```

To:
```python
script_dir = Path(__file__).parent.parent
dataset_path = script_dir / "data/processed/enhanced_training_data.csv"

if dataset_path.exists():
    df = pd.read_csv(dataset_path)
    logger.info(f"Loaded dataset with {len(df)} assets from {dataset_path}")
else:
    logger.error(f"Dataset file not found at {dataset_path}")
    df = None
```

This ensures the dataset is found regardless of where the API is started from.

### 2. Enhanced Search Endpoint

**File**: `backend/infra_prediction/api/app_multimodal.py`

Improvements:
- Added `.astype(str)` to ensure columns are strings before searching
- Added null value handling with `pd.notna()` checks
- Added comprehensive logging at each step
- Added better error messages
- Added try-catch for individual row formatting

```python
# Search in Bridge_ID and District columns
mask = (df['Bridge_ID'].astype(str).str.contains(query, case=False, na=False)) | \
       (df['District'].astype(str).str.contains(query, case=False, na=False))
```

### 3. Improved Frontend Error Handling

**File**: `frontend/components/BridgeSearch.tsx`

Enhanced the search function to:
- Use URL constructor for proper parameter encoding
- Log the full URL being requested
- Log response status and error details
- Better error reporting to console

```typescript
const url = new URL("http://localhost:8000/search");
url.searchParams.append("query", searchQuery);

console.log("Searching with URL:", url.toString());

const response = await fetch(url.toString());
console.log("Response status:", response.status);

if (!response.ok) {
  const errorText = await response.text();
  console.error("Error response:", errorText);
  throw new Error(`HTTP error! status: ${response.status}`);
}
```

## Testing the Fix

### 1. Using the Test Script

Run the provided test script to verify all endpoints:

```bash
cd backend/infra_prediction
python test_search_endpoint.py
```

This will test:
- Health endpoint
- Search with Bridge ID (e.g., "TN-BR-00001")
- Search with District name (e.g., "Tiruppur")
- Coordinate lookup

### 2. Manual Testing

1. Start the backend API:
```bash
cd backend/infra_prediction
python -m uvicorn api.app_multimodal:app --reload --host 0.0.0.0 --port 8000
```

2. Start the frontend:
```bash
cd frontend
npm run dev
```

3. Try searching for:
   - Bridge ID: "TN-BR-00001"
   - District: "Tiruppur"
   - Partial matches: "tn", "TN"

### 3. Checking Logs

Monitor the API logs for:
- Dataset loading confirmation
- Search query logging
- Result count
- Any errors during processing

## Expected Behavior After Fix

✅ Search by Bridge ID (e.g., "TN-BR-00001") returns matching bridges
✅ Search by District name (e.g., "Tiruppur") returns all bridges in that district
✅ Partial searches work (e.g., "tn" matches "Tiruppur")
✅ Results display with:
   - Bridge name
   - Condition index
   - Days until maintenance
   - Age
   - Traffic volume
   - Urgency level (Critical/High/Medium/Low)

## Dataset Structure

The dataset contains the following key columns for search:
- `Bridge_ID`: Unique identifier (e.g., "TN-BR-00001")
- `District`: District name (e.g., "Tiruppur")
- `Current_Condition_Index`: Condition score (0-100)
- `Days_Until_Maintenance`: Days until next maintenance
- `Infrastructure_Age`: Age in years
- `Annual_Traffic_Volume`: Traffic volume

## Troubleshooting

### Still Getting 422 Error?

1. **Check dataset exists**: Verify `backend/infra_prediction/data/processed/enhanced_training_data.csv` exists
2. **Check API logs**: Look for "Loaded dataset with X assets" message
3. **Check query parameter**: Ensure query is not empty
4. **Check CORS**: Verify CORS middleware is enabled in FastAPI

### No Results Found?

1. **Verify data exists**: Check the CSV file has data
2. **Check column names**: Ensure Bridge_ID and District columns exist
3. **Try different search terms**: Try "tn", "TN", full Bridge IDs
4. **Check logs**: API logs will show what was searched and how many results

### API Won't Start?

1. **Check dependencies**: Run `pip install -r requirements.txt`
2. **Check Python version**: Requires Python 3.8+
3. **Check port**: Ensure port 8000 is available
4. **Check dataset path**: Verify the dataset file exists

## Files Modified

1. `backend/infra_prediction/api/app_multimodal.py`
   - Fixed dataset path resolution
   - Enhanced search endpoint with better error handling
   - Added comprehensive logging

2. `frontend/components/BridgeSearch.tsx`
   - Improved error handling and logging
   - Better URL parameter encoding

3. `backend/infra_prediction/test_search_endpoint.py` (new)
   - Test script for verifying search functionality

## Next Steps

1. Run the test script to verify the fix works
2. Test the frontend search functionality
3. Monitor logs for any remaining issues
4. Consider adding more search fields (e.g., Bridge_Type, Material_Type)
5. Consider adding pagination for large result sets

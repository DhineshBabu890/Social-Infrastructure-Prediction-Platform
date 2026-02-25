"""
How to Run the Infrastructure Prediction Model
Complete guide with examples for Windows
"""

print("""
╔══════════════════════════════════════════════════════════════════════╗
║          HOW TO RUN THE INFRASTRUCTURE PREDICTION MODEL              ║
╔══════════════════════════════════════════════════════════════════════╗

The API is already running at: http://localhost:8000

═══════════════════════════════════════════════════════════════════════

METHOD 1: Using Python (RECOMMENDED for Windows)
═══════════════════════════════════════════════════════════════════════
""")

print("Run this Python script:")
print("-" * 70)

import requests
import json

# Example 1: Search for a bridge
print("\n1. SEARCH FOR A BRIDGE")
print("-" * 70)
response = requests.get("http://localhost:8000/search?q=Napier")
results = response.json()
print(f"Found {results['total_results']} result(s)")
if results['results']:
    bridge = results['results'][0]
    print(f"  Bridge ID: {bridge['bridge_id']}")
    print(f"  Name: {bridge['bridge_name']}")
    print(f"  Built: {bridge['construction_year']}")

# Example 2: Predict maintenance using bridge name
print("\n2. PREDICT MAINTENANCE (Using Bridge Name)")
print("-" * 70)
payload = {
    "bridge_name": "Napier Bridge",
    "current_condition_index": 65.0,
    "days_since_last_maintenance": 450
}
response = requests.post("http://localhost:8000/predict", json=payload)
prediction = response.json()

print(f"Bridge: {prediction['bridge_name']}")
print(f"Days Until Maintenance: {prediction['days_until_maintenance']} days")
print(f"Urgency Level: {prediction['urgency_level']}")
print(f"Confidence: {prediction['confidence']:.1%}")
print(f"\nTop Risk Factors:")
for factor in prediction['top_risk_factors'][:3]:
    print(f"  - {factor['factor']}: {factor['impact']:.4f}")

# Example 3: Predict using bridge ID
print("\n3. PREDICT MAINTENANCE (Using Bridge ID)")
print("-" * 70)
payload = {
    "bridge_id": "CHN-BR-001",
    "current_condition_index": 70.0
}
response = requests.post("http://localhost:8000/predict", json=payload)
prediction = response.json()

print(f"Bridge: {prediction['bridge_name']}")
print(f"Days Until Maintenance: {prediction['days_until_maintenance']} days")
print(f"Urgency Level: {prediction['urgency_level']}")

# Example 4: List all infrastructure
print("\n4. LIST ALL INFRASTRUCTURE")
print("-" * 70)
response = requests.get("http://localhost:8000/list?limit=5")
data = response.json()
print(f"Total Infrastructure: {data['total']}")
print(f"Showing first 5:")
for i, bridge in enumerate(data['results'][:5], 1):
    print(f"  {i}. {bridge.get('Bridge_ID')} - {bridge.get('District', 'N/A')}")

print("\n" + "=" * 70)
print("METHOD 2: Using PowerShell (Windows)")
print("=" * 70)
print("""
# Search for a bridge
Invoke-WebRequest -Uri "http://localhost:8000/search?q=Napier" | Select-Object -ExpandProperty Content

# Predict maintenance
$body = @{
    bridge_name = "Napier Bridge"
    current_condition_index = 65.0
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/predict" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body | Select-Object -ExpandProperty Content
""")

print("\n" + "=" * 70)
print("METHOD 3: Using Web Browser")
print("=" * 70)
print("""
1. Open your browser
2. Go to: http://localhost:8000/docs
3. Try the interactive API documentation
4. Click on any endpoint (e.g., /predict)
5. Click "Try it out"
6. Fill in the parameters
7. Click "Execute"
""")

print("\n" + "=" * 70)
print("METHOD 4: Run the Demo Script")
print("=" * 70)
print("""
python demo_api_features.py

This will demonstrate all features automatically!
""")

print("\n" + "=" * 70)
print("QUICK EXAMPLES")
print("=" * 70)
print("""
# Get API health status
python -c "import requests; print(requests.get('http://localhost:8000/health').json())"

# Search for bridges
python -c "import requests; print(requests.get('http://localhost:8000/search?q=Bridge').json())"

# Get statistics
python -c "import requests; print(requests.get('http://localhost:8000/statistics').json())"
""")

print("\n" + "=" * 70)
print("API DOCUMENTATION")
print("=" * 70)
print("""
Interactive API Docs: http://localhost:8000/docs
Alternative Docs: http://localhost:8000/redoc
""")

print("\n" + "=" * 70)
print("[OK] The model is running and ready to use!")
print("=" * 70)

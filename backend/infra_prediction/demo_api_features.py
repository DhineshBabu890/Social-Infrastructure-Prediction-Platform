"""
Demo Script - Infrastructure Prediction System
Demonstrates all new features including bridge search and prediction by name
"""

import requests
import json
from time import sleep

# API base URL
BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def demo_health_check():
    """Demo: Health check"""
    print_section("1. HEALTH CHECK")
    
    response = requests.get(f"{BASE_URL}/health")
    data = response.json()
    
    print(f"Status: {data['status']}")
    print(f"Model Loaded: {data['model_loaded']}")
    print(f"Data Loaded: {data['data_loaded']}")
    print(f"Total Infrastructure: {data['total_infrastructure']}")
    print(f"Total Predictions Made: {data['total_predictions']}")

def demo_search():
    """Demo: Search infrastructure"""
    print_section("2. SEARCH INFRASTRUCTURE BY NAME")
    
    # Search for Napier Bridge
    print("\nSearching for 'Napier'...")
    response = requests.get(f"{BASE_URL}/search?q=Napier")
    data = response.json()
    
    print(f"\nFound {data['total_results']} result(s):")
    for result in data['results']:
        print(f"\n  Bridge ID: {result['bridge_id']}")
        print(f"  Name: {result['bridge_name']}")
        print(f"  District: {result['district']}")
        print(f"  Type: {result['bridge_type']}")
        print(f"  Material: {result['material_type']}")
        print(f"  Built: {result['construction_year']}")
        print(f"  Location: ({result['location_latitude']}, {result['location_longitude']})")
    
    return data['results'][0]['bridge_id'] if data['results'] else None

def demo_get_by_id(bridge_id):
    """Demo: Get infrastructure by ID"""
    print_section("3. GET INFRASTRUCTURE DETAILS BY ID")
    
    print(f"\nFetching details for Bridge ID: {bridge_id}")
    response = requests.get(f"{BASE_URL}/infrastructure/{bridge_id}")
    data = response.json()
    
    print(f"\nBridge Name: {data['bridge_name']}")
    print(f"\nComplete Details:")
    for key, value in data['details'].items():
        if value is not None and str(value) != 'nan':
            print(f"  {key}: {value}")

def demo_predict_by_name():
    """Demo: Predict using bridge name"""
    print_section("4. PREDICT MAINTENANCE USING BRIDGE NAME")
    
    payload = {
        "bridge_name": "Napier Bridge",
        "current_condition_index": 65.0,
        "days_since_last_maintenance": 450
    }
    
    print(f"\nRequest:")
    print(json.dumps(payload, indent=2))
    
    response = requests.post(f"{BASE_URL}/predict", json=payload)
    data = response.json()
    
    print(f"\n[OK] Prediction Results:")
    print(f"  Bridge: {data['bridge_name']}")
    print(f"  Bridge ID: {data['bridge_id']}")
    print(f"  Days Until Maintenance: {data['days_until_maintenance']} days")
    print(f"  Urgency Level: {data['urgency_level']}")
    print(f"  Confidence: {data['confidence']:.1%}")
    
    print(f"\n  Top Risk Factors:")
    for factor in data['top_risk_factors']:
        print(f"    - {factor['factor']}: {factor['impact']:.4f}")
    
    print(f"\n  Recommendations:")
    for i, rec in enumerate(data['recommendations'][:3], 1):
        print(f"    {i}. {rec}")

def demo_predict_by_id():
    """Demo: Predict using bridge ID"""
    print_section("5. PREDICT MAINTENANCE USING BRIDGE ID")
    
    payload = {
        "bridge_id": "CHN-BR-001",
        "current_condition_index": 70.0
    }
    
    print(f"\nRequest:")
    print(json.dumps(payload, indent=2))
    
    response = requests.post(f"{BASE_URL}/predict", json=payload)
    data = response.json()
    
    print(f"\n[OK] Prediction Results:")
    print(f"  Bridge: {data['bridge_name']}")
    print(f"  Days Until Maintenance: {data['days_until_maintenance']} days")
    print(f"  Urgency Level: {data['urgency_level']}")
    print(f"  Confidence: {data['confidence']:.1%}")

def demo_list_infrastructure():
    """Demo: List all infrastructure"""
    print_section("6. LIST ALL INFRASTRUCTURE (First 10)")
    
    response = requests.get(f"{BASE_URL}/list?limit=10&offset=0")
    data = response.json()
    
    print(f"\nTotal Infrastructure: {data['total']}")
    print(f"Showing: {len(data['results'])} records\n")
    
    for i, bridge in enumerate(data['results'], 1):
        print(f"{i}. {bridge.get('Bridge_ID', 'N/A')} - {bridge.get('District', 'N/A')}")

def demo_statistics():
    """Demo: Get prediction statistics"""
    print_section("7. PREDICTION STATISTICS")
    
    response = requests.get(f"{BASE_URL}/statistics")
    data = response.json()
    
    print(f"\nTotal Predictions: {data['total_predictions']}")
    print(f"Average Days: {data['average_days']}")
    print(f"\nUrgency Distribution:")
    for urgency, count in data['urgency_distribution'].items():
        print(f"  {urgency}: {count}")

def demo_search_variations():
    """Demo: Different search queries"""
    print_section("8. SEARCH VARIATIONS")
    
    queries = ["Chennai", "Flyover", "Bridge", "ROB"]
    
    for query in queries:
        response = requests.get(f"{BASE_URL}/search?q={query}")
        data = response.json()
        print(f"\nSearch '{query}': Found {data['total_results']} results")
        if data['results']:
            print(f"  First result: {data['results'][0]['bridge_name']}")

def main():
    """Run all demos"""
    print("\n" + "=" * 70)
    print("  INFRASTRUCTURE PREDICTION SYSTEM - FEATURE DEMO")
    print("  Enhanced API with Bridge Search & Real Data Integration")
    print("=" * 70)
    
    try:
        # Check if API is running
        response = requests.get(f"{BASE_URL}/", timeout=2)
        if response.status_code != 200:
            print("\n[ERROR] API is not responding correctly")
            return
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] API is not running!")
        print("\nPlease start the API first:")
        print("  python -m uvicorn api.app_enhanced:app --reload")
        return
    
    # Run all demos
    demo_health_check()
    sleep(0.5)
    
    bridge_id = demo_search()
    sleep(0.5)
    
    if bridge_id:
        demo_get_by_id(bridge_id)
        sleep(0.5)
    
    demo_predict_by_name()
    sleep(0.5)
    
    demo_predict_by_id()
    sleep(0.5)
    
    demo_list_infrastructure()
    sleep(0.5)
    
    demo_search_variations()
    sleep(0.5)
    
    demo_statistics()
    
    # Final summary
    print("\n" + "=" * 70)
    print("  DEMO COMPLETE!")
    print("=" * 70)
    print("\n[OK] All features demonstrated successfully!")
    print("\nKey Features:")
    print("  1. Search infrastructure by name or ID")
    print("  2. Get detailed information for any bridge")
    print("  3. Predict maintenance using bridge name")
    print("  4. Predict maintenance using bridge ID")
    print("  5. List all infrastructure with pagination")
    print("  6. Track prediction statistics")
    print("\nAPI Documentation: http://localhost:8000/docs")
    print("=" * 70)

if __name__ == "__main__":
    main()

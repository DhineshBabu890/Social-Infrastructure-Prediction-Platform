#!/usr/bin/env python3
"""
Test script to verify the search endpoint works correctly.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    print("\n=== Testing Health Endpoint ===")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_search(query):
    """Test search endpoint."""
    print(f"\n=== Testing Search Endpoint with query: '{query}' ===")
    try:
        url = f"{BASE_URL}/search"
        params = {"query": query}
        print(f"URL: {url}")
        print(f"Params: {params}")
        
        response = requests.get(url, params=params)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Results count: {data.get('count', 0)}")
            if data.get('results'):
                print(f"First result: {json.dumps(data['results'][0], indent=2)}")
            else:
                print("No results found")
        else:
            print(f"Error response: {response.text}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_coordinate_lookup():
    """Test coordinate lookup endpoint."""
    print("\n=== Testing Coordinate Lookup Endpoint ===")
    try:
        url = f"{BASE_URL}/lookup-by-coordinates"
        payload = {
            "latitude": 10.517,
            "longitude": 78.663,
            "radius_km": 5.0,
            "limit": 10
        }
        print(f"URL: {url}")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(url, json=payload)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Results count: {len(data.get('results', []))}")
            if data.get('results'):
                print(f"First result: {json.dumps(data['results'][0], indent=2)}")
        else:
            print(f"Error response: {response.text}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("Starting API tests...")
    print(f"Base URL: {BASE_URL}")
    
    # Wait a moment for API to be ready
    time.sleep(1)
    
    # Test health
    if not test_health():
        print("\nHealth check failed. Is the API running?")
        exit(1)
    
    # Test searches
    test_search("TN-BR-00001")
    test_search("tn")
    test_search("Tiruppur")
    
    # Test coordinate lookup
    test_coordinate_lookup()
    
    print("\n=== Tests Complete ===")

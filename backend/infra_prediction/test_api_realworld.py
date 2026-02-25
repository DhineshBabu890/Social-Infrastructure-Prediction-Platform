"""
Real-World API Testing Script for Tamil Nadu Infrastructure Prediction System
Tests the API with actual bridge and road data from the dataset
No mock data - only real infrastructure testing
"""

import requests
import pandas as pd
import json
from datetime import datetime
from typing import Dict, List
import sys
import os

# API Configuration
API_BASE_URL = "http://127.0.0.1:8000"
DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "raw", "tn_highways_bridges.csv")

# ANSI color codes for better output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text: str):
    """Print formatted header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}\n")


def print_success(text: str):
    """Print success message"""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_error(text: str):
    """Print error message"""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_info(text: str):
    """Print info message"""
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")


def print_warning(text: str):
    """Print warning message"""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def load_real_data() -> pd.DataFrame:
    """Load real infrastructure data from CSV"""
    try:
        df = pd.read_csv(DATA_FILE)
        print_success(f"Loaded {len(df)} real infrastructure records from dataset")
        return df
    except Exception as e:
        print_error(f"Failed to load data: {e}")
        sys.exit(1)


def prepare_api_request(row: pd.Series) -> Dict:
    """Convert dataset row to API request format"""
    # Extract bridge type from material or use default
    bridge_type = "RCC" if "RCC" in str(row.get('Material_Type', 'RCC')) else \
                  "Steel" if "Steel" in str(row.get('Material_Type', 'Steel')) else \
                  "Arch" if "Arch" in str(row.get('Bridge_Type', 'RCC')) else "RCC"
    
    # Determine if there are structural issues
    structural_issues_text = str(row.get('Structural_Issues', 'None')).lower()
    has_issues = structural_issues_text not in ['none', 'nan', '']
    
    # Calculate heavy vehicle percentage (estimate based on traffic volume)
    traffic_volume = row.get('Annual_Traffic_Volume', 0)
    heavy_vehicle_pct = min(40, max(15, 20 + (traffic_volume / 200000)))
    
    request_data = {
        "bridge_name": row.get('Road_Name', row.get('Bridge_ID', 'Unknown')),
        "construction_year": int(row.get('Construction_Year', 2000)),
        "current_condition_index": float(row.get('Current_Condition_Index', 70)),
        "annual_traffic_volume": int(row.get('Annual_Traffic_Volume', 1000000)),
        "days_since_last_maintenance": int(row.get('Days_Since_Last_Maintenance', 180)),
        "bridge_type": bridge_type,
        "material_type": str(row.get('Material_Type', 'Reinforced Concrete')),
        "rainfall_annual_mm": float(row.get('Rainfall_Annual_mm', 1200)),
        "heavy_vehicle_percentage": float(heavy_vehicle_pct),
        "has_structural_issues": has_issues
    }
    
    return request_data


def test_api_health():
    """Test 1: API Health Check"""
    print_header("TEST 1: API Health Check")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print_success("API is healthy and running")
            print_info(f"  Status: {data.get('status')}")
            print_info(f"  Version: {data.get('version')}")
            print_info(f"  Model Loaded: {data.get('model_loaded')}")
            print_info(f"  Total Predictions: {data.get('total_predictions')}")
            return True
        else:
            print_error(f"Health check failed with status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to API. Make sure it's running at http://127.0.0.1:8000")
        print_info("Start the API with: python -m uvicorn api.app:app --reload")
        return False
    except Exception as e:
        print_error(f"Health check error: {e}")
        return False


def test_single_prediction(df: pd.DataFrame):
    """Test 2: Single Infrastructure Prediction"""
    print_header("TEST 2: Single Infrastructure Prediction (Real Data)")
    
    # Test with a critical infrastructure (low condition index)
    critical_infra = df[df['Current_Condition_Index'] < 65].iloc[0] if len(df[df['Current_Condition_Index'] < 65]) > 0 else df.iloc[0]
    
    request_data = prepare_api_request(critical_infra)
    
    print_info(f"Testing with: {request_data['bridge_name']}")
    print_info(f"  Construction Year: {request_data['construction_year']}")
    print_info(f"  Condition Index: {request_data['current_condition_index']}")
    print_info(f"  Days Since Maintenance: {request_data['days_since_last_maintenance']}")
    
    try:
        response = requests.post(f"{API_BASE_URL}/predict", json=request_data, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print_success("Prediction successful!")
            print(f"\n{Colors.BOLD}Prediction Results:{Colors.ENDC}")
            print(f"  Bridge: {result['bridge_name']}")
            print(f"  Days Until Maintenance: {Colors.BOLD}{result['days_until_maintenance']}{Colors.ENDC}")
            print(f"  Urgency Level: {Colors.WARNING if result['urgency_level'] in ['CRITICAL', 'HIGH_PRIORITY'] else Colors.OKGREEN}{result['urgency_level']}{Colors.ENDC}")
            print(f"  Confidence: {result['confidence']*100:.1f}%")
            
            print(f"\n{Colors.BOLD}Top Risk Factors:{Colors.ENDC}")
            for factor in result['top_risk_factors'][:3]:
                print(f"    • {factor['factor']}: {factor['impact']:.3f}")
            
            print(f"\n{Colors.BOLD}Recommendations:{Colors.ENDC}")
            for i, rec in enumerate(result['recommendations'][:3], 1):
                print(f"    {i}. {rec}")
            
            return True
        else:
            print_error(f"Prediction failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print_error(f"Prediction error: {e}")
        return False


def test_batch_predictions(df: pd.DataFrame):
    """Test 3: Batch Predictions with Real Data"""
    print_header("TEST 3: Batch Predictions (Multiple Real Infrastructures)")
    
    # Select diverse sample: critical, medium, and good condition
    sample_indices = []
    
    # Get one critical (condition < 65)
    critical = df[df['Current_Condition_Index'] < 65]
    if len(critical) > 0:
        sample_indices.append(critical.index[0])
    
    # Get one medium (65-80)
    medium = df[(df['Current_Condition_Index'] >= 65) & (df['Current_Condition_Index'] < 80)]
    if len(medium) > 0:
        sample_indices.append(medium.index[0])
    
    # Get one good (>80)
    good = df[df['Current_Condition_Index'] >= 80]
    if len(good) > 0:
        sample_indices.append(good.index[0])
    
    # If we don't have enough, just take first 3
    if len(sample_indices) < 3:
        sample_indices = df.index[:3].tolist()
    
    infrastructures = [prepare_api_request(df.loc[idx]) for idx in sample_indices]
    
    batch_request = {"infrastructures": infrastructures}
    
    print_info(f"Testing batch prediction with {len(infrastructures)} infrastructures:")
    for infra in infrastructures:
        print_info(f"  • {infra['bridge_name']} (Condition: {infra['current_condition_index']})")
    
    try:
        response = requests.post(f"{API_BASE_URL}/predict/batch", json=batch_request, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print_success(f"Batch prediction successful! Processed {result['total_predictions']} infrastructures")
            
            print(f"\n{Colors.BOLD}Summary:{Colors.ENDC}")
            print(f"  Critical: {result['summary']['critical_count']}")
            print(f"  High Priority: {result['summary']['high_priority_count']}")
            print(f"  Average Days: {result['summary']['average_days']}")
            
            print(f"\n{Colors.BOLD}Individual Results:{Colors.ENDC}")
            for pred in result['predictions']:
                urgency_color = Colors.FAIL if pred['urgency_level'] == 'CRITICAL' else \
                               Colors.WARNING if pred['urgency_level'] == 'HIGH_PRIORITY' else \
                               Colors.OKGREEN
                print(f"  • {pred['bridge_name'][:50]}")
                print(f"    Days: {pred['days_until_maintenance']:.1f} | Urgency: {urgency_color}{pred['urgency_level']}{Colors.ENDC}")
            
            return True
        else:
            print_error(f"Batch prediction failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Batch prediction error: {e}")
        return False


def test_urgency_levels(df: pd.DataFrame):
    """Test 4: Urgency Level Classification"""
    print_header("TEST 4: Urgency Level Classification")
    
    # Test infrastructures with different conditions
    test_cases = [
        ("Critical Infrastructure", df[df['Current_Condition_Index'] < 60].iloc[0] if len(df[df['Current_Condition_Index'] < 60]) > 0 else df.iloc[0]),
        ("Medium Condition", df[(df['Current_Condition_Index'] >= 70) & (df['Current_Condition_Index'] < 80)].iloc[0] if len(df[(df['Current_Condition_Index'] >= 70) & (df['Current_Condition_Index'] < 80)]) > 0 else df.iloc[1]),
        ("Good Condition", df[df['Current_Condition_Index'] >= 85].iloc[0] if len(df[df['Current_Condition_Index'] >= 85]) > 0 else df.iloc[2])
    ]
    
    results = []
    
    for test_name, infra_data in test_cases:
        request_data = prepare_api_request(infra_data)
        
        try:
            response = requests.post(f"{API_BASE_URL}/predict", json=request_data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                results.append({
                    'name': test_name,
                    'bridge': request_data['bridge_name'],
                    'condition': request_data['current_condition_index'],
                    'days': result['days_until_maintenance'],
                    'urgency': result['urgency_level']
                })
                print_success(f"{test_name}: {result['urgency_level']}")
            else:
                print_error(f"{test_name}: Failed")
                
        except Exception as e:
            print_error(f"{test_name}: Error - {e}")
    
    if results:
        print(f"\n{Colors.BOLD}Urgency Classification Summary:{Colors.ENDC}")
        for r in results:
            urgency_color = Colors.FAIL if r['urgency'] == 'CRITICAL' else \
                           Colors.WARNING if r['urgency'] == 'HIGH_PRIORITY' else \
                           Colors.OKGREEN
            print(f"  {r['name']}: {urgency_color}{r['urgency']}{Colors.ENDC} ({r['days']:.1f} days)")
        return True
    
    return False


def test_statistics_endpoint():
    """Test 5: Statistics Endpoint"""
    print_header("TEST 5: Statistics Endpoint")
    
    try:
        response = requests.get(f"{API_BASE_URL}/statistics", timeout=5)
        
        if response.status_code == 200:
            stats = response.json()
            print_success("Statistics retrieved successfully")
            print(f"\n{Colors.BOLD}API Statistics:{Colors.ENDC}")
            print(f"  Total Predictions: {stats['total_predictions']}")
            print(f"  Average Days: {stats['average_days']}")
            print(f"\n{Colors.BOLD}Urgency Distribution:{Colors.ENDC}")
            for urgency, count in stats['urgency_distribution'].items():
                print(f"    {urgency}: {count}")
            
            if stats.get('last_prediction_time'):
                print(f"\n  Last Prediction: {stats['last_prediction_time']}")
            
            return True
        else:
            print_error(f"Statistics request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Statistics error: {e}")
        return False


def test_model_info():
    """Test 6: Model Information"""
    print_header("TEST 6: Model Information")
    
    try:
        response = requests.get(f"{API_BASE_URL}/model/info", timeout=5)
        
        if response.status_code == 200:
            info = response.json()
            print_success("Model information retrieved")
            print(f"\n{Colors.BOLD}Model Details:{Colors.ENDC}")
            print(f"  Type: {info.get('model_type')}")
            print(f"  Version: {info.get('version')}")
            print(f"  Loaded: {info.get('loaded')}")
            print(f"  Features Count: {info.get('features_count')}")
            print(f"  Training Date: {info.get('training_date')}")
            
            return True
        else:
            print_error(f"Model info request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Model info error: {e}")
        return False


def test_real_world_scenarios(df: pd.DataFrame):
    """Test 7: Real-World Scenarios"""
    print_header("TEST 7: Real-World Scenario Testing")
    
    scenarios = []
    
    # Scenario 1: Old bridge with poor condition
    old_poor = df[(df['Construction_Year'] < 2000) & (df['Current_Condition_Index'] < 70)]
    if len(old_poor) > 0:
        scenarios.append(("Old Bridge, Poor Condition", old_poor.iloc[0]))
    
    # Scenario 2: New bridge with good condition
    new_good = df[(df['Construction_Year'] > 2010) & (df['Current_Condition_Index'] > 80)]
    if len(new_good) > 0:
        scenarios.append(("New Bridge, Good Condition", new_good.iloc[0]))
    
    # Scenario 3: High traffic bridge
    high_traffic = df[df['Annual_Traffic_Volume'] > 5000000]
    if len(high_traffic) > 0:
        scenarios.append(("High Traffic Infrastructure", high_traffic.iloc[0]))
    
    # Scenario 4: Long overdue maintenance
    overdue = df[df['Days_Since_Last_Maintenance'] > 400]
    if len(overdue) > 0:
        scenarios.append(("Overdue Maintenance", overdue.iloc[0]))
    
    print_info(f"Testing {len(scenarios)} real-world scenarios\n")
    
    success_count = 0
    
    for scenario_name, infra_data in scenarios:
        request_data = prepare_api_request(infra_data)
        
        try:
            response = requests.post(f"{API_BASE_URL}/predict", json=request_data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                print_success(f"{scenario_name}")
                print(f"  Infrastructure: {request_data['bridge_name'][:60]}")
                print(f"  Prediction: {result['days_until_maintenance']:.1f} days")
                print(f"  Urgency: {result['urgency_level']}")
                print(f"  Confidence: {result['confidence']*100:.1f}%\n")
                success_count += 1
            else:
                print_error(f"{scenario_name}: Failed")
                
        except Exception as e:
            print_error(f"{scenario_name}: Error - {e}")
    
    print_info(f"Completed {success_count}/{len(scenarios)} scenario tests")
    return success_count == len(scenarios)


def run_all_tests():
    """Run all API tests"""
    print_header("TAMIL NADU INFRASTRUCTURE PREDICTION API - REAL-WORLD TESTING")
    print_info(f"Test Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print_info(f"API URL: {API_BASE_URL}")
    print_info(f"Data Source: {DATA_FILE}\n")
    
    # Load real data
    df = load_real_data()
    
    # Run tests
    test_results = []
    
    test_results.append(("API Health Check", test_api_health()))
    
    if test_results[0][1]:  # Only continue if API is healthy
        test_results.append(("Single Prediction", test_single_prediction(df)))
        test_results.append(("Batch Predictions", test_batch_predictions(df)))
        test_results.append(("Urgency Levels", test_urgency_levels(df)))
        test_results.append(("Statistics Endpoint", test_statistics_endpoint()))
        test_results.append(("Model Information", test_model_info()))
        test_results.append(("Real-World Scenarios", test_real_world_scenarios(df)))
    else:
        print_error("\nAPI is not healthy. Skipping remaining tests.")
        print_info("Please ensure the API is running with: python -m uvicorn api.app:app --reload")
        return False
    
    # Print summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    for test_name, result in test_results:
        status = f"{Colors.OKGREEN}PASSED{Colors.ENDC}" if result else f"{Colors.FAIL}FAILED{Colors.ENDC}"
        print(f"  {test_name}: {status}")
    
    print(f"\n{Colors.BOLD}Overall Result: {passed}/{total} tests passed{Colors.ENDC}")
    
    if passed == total:
        print_success("\n🎉 All tests passed! API is working correctly with real data.")
    else:
        print_warning(f"\n⚠ {total - passed} test(s) failed. Please review the errors above.")
    
    print_info(f"\nTest Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return passed == total


if __name__ == "__main__":
    print(f"{Colors.BOLD}Real-World API Testing Script{Colors.ENDC}")
    print(f"{Colors.BOLD}No mock data - Testing with actual Tamil Nadu infrastructure data{Colors.ENDC}\n")
    
    success = run_all_tests()
    sys.exit(0 if success else 1)

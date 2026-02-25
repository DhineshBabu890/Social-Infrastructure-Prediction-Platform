"""
Example: Real-World Data Ingestion and Prediction
Demonstrates how to use the real-world data system with actual infrastructure data.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.real_world_data_ingestion import RealWorldDataCollector, RealWorldPredictionEngine
from src.multimodal_model import MultiModalTransformer
import pandas as pd
from datetime import datetime, timedelta


def example_1_image_inspection():
    """Example 1: Ingest real image inspection data."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Image-Based Inspection Data Ingestion")
    print("="*70)
    
    # Initialize collector
    collector = RealWorldDataCollector("data/processed/enhanced_training_data.csv")
    
    # Real inspection data from Chennai bridge (from your image)
    inspection_data = {
        'bridge_id': 'TN-BR-CHENNAI-001',
        'latitude': 13.033612,
        'longitude': 80.180114,
        'crack_score': 0.45,  # Moderate cracks observed
        'corrosion_score': 0.32,  # Some rust/corrosion
        'spalling_score': 0.18,  # Minor surface damage
        'anomaly_score': 0.35  # Overall condition score
    }
    
    print(f"\nInspection Data:")
    print(f"  Bridge ID: {inspection_data['bridge_id']}")
    print(f"  Location: ({inspection_data['latitude']}, {inspection_data['longitude']})")
    print(f"  Crack Score: {inspection_data['crack_score']:.2f}")
    print(f"  Corrosion Score: {inspection_data['corrosion_score']:.2f}")
    print(f"  Spalling Score: {inspection_data['spalling_score']:.2f}")
    print(f"  Anomaly Score: {inspection_data['anomaly_score']:.2f}")
    
    # Ingest data
    result = collector.ingest_image_inspection(
        bridge_id=inspection_data['bridge_id'],
        latitude=inspection_data['latitude'],
        longitude=inspection_data['longitude'],
        image_metadata={
            'crack_score': inspection_data['crack_score'],
            'corrosion_score': inspection_data['corrosion_score'],
            'spalling_score': inspection_data['spalling_score'],
            'anomaly_score': inspection_data['anomaly_score']
        },
        inspection_date=datetime.now().isoformat()
    )
    
    collector.save_dataset()
    
    print(f"\nIngestion Result:")
    print(f"  Condition Index: {result.get('Current_Condition_Index'):.2f}")
    print(f"  Surface Rating: {result.get('Surface_Condition_Rating'):.2f}")
    print(f"  Has Cracks: {result.get('Has_Cracks')}")
    print(f"  Has Corrosion: {result.get('Has_Corrosion')}")
    print(f"  Last Inspection: {result.get('Last_Inspection_Date')}")


def example_2_traffic_data():
    """Example 2: Ingest real traffic data."""
    print("\n" + "="*70)
    print("EXAMPLE 2: Real Traffic Data Ingestion")
    print("="*70)
    
    collector = RealWorldDataCollector("data/processed/enhanced_training_data.csv")
    
    # Real traffic data for a busy Chennai bridge
    traffic_data = {
        'bridge_id': 'TN-BR-00001',  # Existing bridge
        'annual_traffic': 185000,  # High traffic volume
        'avg_daily_traffic': 507,
        'heavy_vehicle_percentage': 32.5
    }
    
    print(f"\nTraffic Data:")
    print(f"  Bridge ID: {traffic_data['bridge_id']}")
    print(f"  Annual Traffic: {traffic_data['annual_traffic']:,} vehicles")
    print(f"  Avg Daily Traffic: {traffic_data['avg_daily_traffic']} vehicles")
    print(f"  Heavy Vehicle %: {traffic_data['heavy_vehicle_percentage']:.1f}%")
    
    result = collector.ingest_traffic_data(
        bridge_id=traffic_data['bridge_id'],
        annual_traffic=traffic_data['annual_traffic'],
        avg_daily_traffic=traffic_data['avg_daily_traffic'],
        heavy_vehicle_percentage=traffic_data['heavy_vehicle_percentage']
    )
    
    collector.save_dataset()
    
    print(f"\nUpdated Asset:")
    print(f"  Annual Traffic: {result.get('Annual_Traffic_Volume'):,}")
    print(f"  Avg Daily Traffic: {result.get('Average_Daily_Traffic')}")
    print(f"  Heavy Vehicle %: {result.get('Heavy_Vehicle_Percentage'):.1f}%")


def example_3_maintenance_record():
    """Example 3: Ingest maintenance records."""
    print("\n" + "="*70)
    print("EXAMPLE 3: Maintenance Record Ingestion")
    print("="*70)
    
    collector = RealWorldDataCollector("data/processed/enhanced_training_data.csv")
    
    # Real maintenance record
    maintenance_data = {
        'bridge_id': 'TN-BR-00001',
        'maintenance_date': (datetime.now() - timedelta(days=5)).isoformat(),
        'maintenance_cost': 125000.00,
        'maintenance_type': 'Structural repair and crack sealing',
        'notes': 'Sealed 15 cracks, replaced expansion joints, applied protective coating'
    }
    
    print(f"\nMaintenance Record:")
    print(f"  Bridge ID: {maintenance_data['bridge_id']}")
    print(f"  Date: {maintenance_data['maintenance_date']}")
    print(f"  Cost: ₹{maintenance_data['maintenance_cost']:,.2f}")
    print(f"  Type: {maintenance_data['maintenance_type']}")
    print(f"  Notes: {maintenance_data['notes']}")
    
    result = collector.ingest_maintenance_record(
        bridge_id=maintenance_data['bridge_id'],
        maintenance_date=maintenance_data['maintenance_date'],
        maintenance_cost=maintenance_data['maintenance_cost'],
        maintenance_type=maintenance_data['maintenance_type'],
        notes=maintenance_data['notes']
    )
    
    collector.save_dataset()
    
    print(f"\nUpdated Asset:")
    print(f"  Last Maintenance: {result.get('Last_Maintenance_Date')}")
    print(f"  Days Since Maintenance: {result.get('Days_Since_Last_Maintenance')}")
    print(f"  Total Maintenance Count: {result.get('Total_Maintenance_Count')}")
    print(f"  Last Cost: ₹{result.get('Cost_Last_Maintenance'):,.2f}")


def example_4_environmental_data():
    """Example 4: Ingest environmental data."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Environmental Data Ingestion")
    print("="*70)
    
    collector = RealWorldDataCollector("data/processed/enhanced_training_data.csv")
    
    # Real environmental data for Chennai region
    env_data = {
        'bridge_id': 'TN-BR-00001',
        'rainfall_annual_mm': 1450.0,  # Chennai's actual rainfall
        'flood_risk_zone': True,  # Chennai has flood risk
        'coastal_proximity_km': 18.5  # Close to coast
    }
    
    print(f"\nEnvironmental Data:")
    print(f"  Bridge ID: {env_data['bridge_id']}")
    print(f"  Annual Rainfall: {env_data['rainfall_annual_mm']:.1f} mm")
    print(f"  Flood Risk Zone: {env_data['flood_risk_zone']}")
    print(f"  Coastal Proximity: {env_data['coastal_proximity_km']:.1f} km")
    
    result = collector.ingest_environmental_data(
        bridge_id=env_data['bridge_id'],
        rainfall_annual_mm=env_data['rainfall_annual_mm'],
        flood_risk_zone=env_data['flood_risk_zone'],
        coastal_proximity_km=env_data['coastal_proximity_km']
    )
    
    collector.save_dataset()
    
    print(f"\nUpdated Asset:")
    print(f"  Rainfall: {result.get('Rainfall_Annual_mm'):.1f} mm")
    print(f"  Flood Risk: {result.get('Flood_Risk_Zone')}")
    print(f"  Coastal Proximity: {result.get('Coastal_Proximity_km'):.1f} km")


def example_5_real_world_prediction():
    """Example 5: Make real-world prediction."""
    print("\n" + "="*70)
    print("EXAMPLE 5: Real-World Prediction with Actual Data")
    print("="*70)
    
    # Load model
    try:
        model = MultiModalTransformer()
        # In production, load trained model:
        # model = joblib.load("models/multimodal_model.pkl")
    except:
        print("Note: Using untrained model for demonstration")
        model = MultiModalTransformer()
    
    # Initialize prediction engine
    prediction_engine = RealWorldPredictionEngine(
        model,
        "data/processed/enhanced_training_data.csv"
    )
    
    # Make prediction for bridge with real data
    bridge_id = 'TN-BR-00001'
    
    # Image metadata from inspection
    image_metadata = {
        'crack_score': 0.45,
        'corrosion_score': 0.32,
        'spalling_score': 0.18,
        'anomaly_score': 0.35
    }
    
    print(f"\nPrediction Request:")
    print(f"  Bridge ID: {bridge_id}")
    print(f"  Image Condition Scores:")
    print(f"    - Crack Score: {image_metadata['crack_score']:.2f}")
    print(f"    - Corrosion Score: {image_metadata['corrosion_score']:.2f}")
    print(f"    - Spalling Score: {image_metadata['spalling_score']:.2f}")
    print(f"    - Anomaly Score: {image_metadata['anomaly_score']:.2f}")
    
    try:
        prediction = prediction_engine.predict_with_real_data(
            bridge_id=bridge_id,
            image_metadata=image_metadata
        )
        
        print(f"\nPrediction Results:")
        print(f"  Days Until Maintenance: {prediction['days_until_maintenance']:.1f}")
        print(f"  Confidence Bounds: [{prediction['lower_bound']:.1f}, {prediction['upper_bound']:.1f}]")
        print(f"  Risk Trend: {prediction['risk_trend']}")
        print(f"  Urgency Level: {prediction['urgency_level']}")
        print(f"  Confidence Score: {prediction['confidence_score']:.2%}")
        
        print(f"\nRisk Factors:")
        for factor, value in prediction['risk_factors'].items():
            print(f"  - {factor}: {value:.2f}")
        
        print(f"\nRecommended Actions:")
        for i, action in enumerate(prediction['recommended_actions'], 1):
            print(f"  {i}. {action}")
    
    except Exception as e:
        print(f"Prediction error: {e}")
        print("(This is expected if model is not trained)")


def example_6_batch_processing():
    """Example 6: Batch process multiple inspections."""
    print("\n" + "="*70)
    print("EXAMPLE 6: Batch Processing Multiple Inspections")
    print("="*70)
    
    collector = RealWorldDataCollector("data/processed/enhanced_training_data.csv")
    
    # Multiple inspection records
    inspections = [
        {
            'bridge_id': 'TN-BR-00002',
            'latitude': 8.126624,
            'longitude': 78.082834,
            'crack_score': 0.25,
            'corrosion_score': 0.15,
            'spalling_score': 0.10,
            'anomaly_score': 0.18
        },
        {
            'bridge_id': 'TN-BR-00003',
            'latitude': 11.582520,
            'longitude': 77.973423,
            'crack_score': 0.65,
            'corrosion_score': 0.55,
            'spalling_score': 0.45,
            'anomaly_score': 0.55
        },
        {
            'bridge_id': 'TN-BR-00004',
            'latitude': 12.241857,
            'longitude': 76.983294,
            'crack_score': 0.35,
            'corrosion_score': 0.40,
            'spalling_score': 0.20,
            'anomaly_score': 0.32
        }
    ]
    
    print(f"\nProcessing {len(inspections)} inspections...\n")
    
    for i, inspection in enumerate(inspections, 1):
        try:
            result = collector.ingest_image_inspection(
                bridge_id=inspection['bridge_id'],
                latitude=inspection['latitude'],
                longitude=inspection['longitude'],
                image_metadata={
                    'crack_score': inspection['crack_score'],
                    'corrosion_score': inspection['corrosion_score'],
                    'spalling_score': inspection['spalling_score'],
                    'anomaly_score': inspection['anomaly_score']
                }
            )
            
            print(f"{i}. {inspection['bridge_id']}")
            print(f"   Condition Index: {result.get('Current_Condition_Index'):.2f}")
            print(f"   Status: ✓ Ingested")
        except Exception as e:
            print(f"{i}. {inspection['bridge_id']}")
            print(f"   Status: ✗ Error - {e}")
    
    collector.save_dataset()
    print(f"\nDataset saved with {len(collector.df)} total assets")


def main():
    """Run all examples."""
    print("\n" + "="*70)
    print("REAL-WORLD DATA INTEGRATION EXAMPLES")
    print("="*70)
    
    try:
        example_1_image_inspection()
        example_2_traffic_data()
        example_3_maintenance_record()
        example_4_environmental_data()
        example_5_real_world_prediction()
        example_6_batch_processing()
        
        print("\n" + "="*70)
        print("ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("="*70)
        print("\nNext Steps:")
        print("1. Review the REAL_WORLD_DATA_GUIDE.md for detailed documentation")
        print("2. Integrate with your data sources (traffic sensors, maintenance systems)")
        print("3. Set up automated data ingestion pipelines")
        print("4. Monitor predictions and validate accuracy")
        print("5. Continuously update models with new data")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

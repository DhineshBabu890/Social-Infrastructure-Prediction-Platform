"""
Interactive Infrastructure Prediction Script
Allows users to select infrastructure type and predict maintenance needs by name
"""

import sys
import os
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class InfrastructurePredictionCLI:
    """Interactive CLI for infrastructure maintenance prediction"""
    
    def __init__(self):
        self.model = None
        self.bridge_data = None
        self.road_data = None
        self.model_path = Path("models/best_model.pkl")
        
    def load_model(self):
        """Load the trained model"""
        try:
            if self.model_path.exists():
                self.model = joblib.load(self.model_path)
                logger.info("✓ Model loaded successfully")
                return True
            else:
                logger.warning("⚠ Model not found. Will use formula-based prediction.")
                return False
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def load_data(self):
        """Load infrastructure data"""
        try:
            # Load bridge data
            bridge_files = [
                "data/raw/chennai_bridges.csv",
                "data/raw/tn_highways_bridges.csv"
            ]
            
            bridge_dfs = []
            for file in bridge_files:
                file_path = Path(file)
                if file_path.exists():
                    try:
                        # Try reading with different options to handle malformed CSV
                        df = pd.read_csv(file, on_bad_lines='skip', encoding='utf-8')
                        if len(df) > 0:
                            bridge_dfs.append(df)
                            logger.info(f"✓ Loaded {file} ({len(df)} records)")
                        else:
                            logger.warning(f"⚠ {file} is empty")
                    except Exception as e:
                        logger.warning(f"⚠ Could not load {file}: {e}")
                        # Try with error_bad_lines=False for older pandas
                        try:
                            df = pd.read_csv(file, encoding='utf-8', quoting=3)  # QUOTE_NONE
                            if len(df) > 0:
                                bridge_dfs.append(df)
                                logger.info(f"✓ Loaded {file} ({len(df)} records) with fallback method")
                        except:
                            pass
                else:
                    logger.warning(f"⚠ File not found: {file}")
            
            if bridge_dfs:
                self.bridge_data = pd.concat(bridge_dfs, ignore_index=True)
                logger.info(f"✓ Total bridges loaded: {len(self.bridge_data)}")
            else:
                logger.error("❌ No bridge data loaded!")
                return False
            
            # Load road data (if exists)
            road_file = "data/raw/tn_roads.csv"
            if Path(road_file).exists():
                try:
                    self.road_data = pd.read_csv(road_file, on_bad_lines='skip')
                    logger.info(f"✓ Total roads loaded: {len(self.road_data)}")
                except Exception as e:
                    logger.warning(f"⚠ Could not load road data: {e}")
            
            return True
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def search_infrastructure(self, infra_type, name):
        """Search for infrastructure by name"""
        try:
            if infra_type.lower() == "bridge":
                if self.bridge_data is None or len(self.bridge_data) == 0:
                    return None
                
                # Search in bridge data
                name_lower = name.lower()
                
                # Check if Bridge_Name column exists
                if 'Bridge_Name' in self.bridge_data.columns:
                    matches = self.bridge_data[
                        self.bridge_data['Bridge_Name'].fillna('').str.lower().str.contains(name_lower, na=False, regex=False)
                    ]
                else:
                    matches = pd.DataFrame()
                
                if len(matches) == 0 and 'Bridge_ID' in self.bridge_data.columns:
                    # Try searching in Bridge_ID
                    matches = self.bridge_data[
                        self.bridge_data['Bridge_ID'].fillna('').str.lower().str.contains(name_lower, na=False, regex=False)
                    ]
                
                return matches if len(matches) > 0 else None
            
            elif infra_type.lower() == "road":
                if self.road_data is None or len(self.road_data) == 0:
                    return None
                
                # Search in road data
                name_lower = name.lower()
                
                if 'Road_Name' in self.road_data.columns:
                    matches = self.road_data[
                        self.road_data['Road_Name'].fillna('').str.lower().str.contains(name_lower, na=False, regex=False)
                    ]
                    return matches if len(matches) > 0 else None
                
                return None
            
            return None
        except Exception as e:
            logger.error(f"Error searching infrastructure: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def prepare_features(self, data_row):
        """Prepare features for prediction"""
        try:
            # Get construction year (required field)
            construction_year = data_row.get('Construction_Year')
            if pd.isna(construction_year):
                construction_year = 2000
            else:
                construction_year = int(construction_year)
            
            # Calculate age
            current_year = datetime.now().year
            age = current_year - construction_year
            
            # Estimate condition based on age if not available
            estimated_condition = max(20, 100 - (age * 1.5))
            
            # Estimate traffic based on bridge type and location
            estimated_traffic = 50000
            if 'Bridge_Type' in data_row:
                bridge_type = str(data_row.get('Bridge_Type', '')).lower()
                if 'flyover' in bridge_type:
                    estimated_traffic = 75000
                elif 'highway' in bridge_type:
                    estimated_traffic = 100000
            
            # Extract features from the data row with smart defaults
            features = {
                'Construction_Year': construction_year,
                'Current_Condition_Index': float(data_row.get('Current_Condition_Index', estimated_condition)),
                'Annual_Traffic_Volume': int(data_row.get('Annual_Traffic_Volume', estimated_traffic)),
                'Average_Daily_Traffic': int(data_row.get('Average_Daily_Traffic', estimated_traffic // 365)),
                'Rainfall_Annual_mm': float(data_row.get('Rainfall_Annual_mm', 1200)),  # Chennai average
                'Days_Since_Last_Maintenance': int(data_row.get('Days_Since_Last_Maintenance', min(age * 30, 730))),
                'Cost_Last_Maintenance': float(data_row.get('Cost_Last_Maintenance', 500000)),
                'Load_Capacity_Remaining': float(data_row.get('Load_Capacity_Remaining', estimated_condition * 0.9)),
                'Environmental_Stress': float(data_row.get('Environmental_Stress', min(age / 10, 8.0)))
            }
            
            # Calculate derived features
            features['Age'] = age
            features['Condition_Age_Ratio'] = features['Current_Condition_Index'] / max(features['Age'], 1)
            features['Traffic_Condition_Ratio'] = features['Annual_Traffic_Volume'] / max(features['Current_Condition_Index'], 1)
            
            return features
        except Exception as e:
            logger.error(f"Error preparing features: {e}")
            return None
    
    def predict_with_model(self, features):
        """Make prediction using the trained model"""
        try:
            # Create feature array in the correct order
            feature_order = [
                'Construction_Year', 'Current_Condition_Index', 'Annual_Traffic_Volume',
                'Average_Daily_Traffic', 'Rainfall_Annual_mm', 'Days_Since_Last_Maintenance',
                'Cost_Last_Maintenance', 'Load_Capacity_Remaining', 'Environmental_Stress',
                'Age', 'Condition_Age_Ratio', 'Traffic_Condition_Ratio'
            ]
            
            X = np.array([[features.get(f, 0) for f in feature_order]])
            prediction = self.model.predict(X)[0]
            
            return max(0, prediction)
        except Exception as e:
            logger.error(f"Error in model prediction: {e}")
            return None
    
    def predict_with_formula(self, features):
        """Fallback formula-based prediction"""
        try:
            condition = features['Current_Condition_Index']
            days_since = features['Days_Since_Last_Maintenance']
            traffic = features['Annual_Traffic_Volume']
            age = features['Age']
            
            # Simple formula
            base_days = 365
            condition_factor = (100 - condition) / 100
            traffic_factor = min(traffic / 50000, 2.0)
            age_factor = min(age / 50, 1.5)
            
            days_until = base_days * (1 - condition_factor) / (traffic_factor * age_factor)
            days_until = max(0, days_until - days_since)
            
            return days_until
        except Exception as e:
            logger.error(f"Error in formula prediction: {e}")
            return None
    
    def get_urgency_level(self, days):
        """Determine urgency level"""
        if days < 30:
            return "CRITICAL", "🔴"
        elif days < 90:
            return "HIGH", "🟠"
        elif days < 180:
            return "MEDIUM", "🟡"
        else:
            return "LOW", "🟢"
    
    def get_recommendations(self, urgency):
        """Get recommendations based on urgency"""
        recommendations = {
            "CRITICAL": [
                "Immediate inspection required",
                "Prepare emergency maintenance team",
                "Consider temporary traffic restrictions",
                "Allocate emergency budget"
            ],
            "HIGH": [
                "Schedule inspection within 2 weeks",
                "Plan maintenance within 1 month",
                "Review structural integrity",
                "Prepare maintenance budget"
            ],
            "MEDIUM": [
                "Schedule routine inspection",
                "Plan maintenance within 3 months",
                "Monitor condition regularly"
            ],
            "LOW": [
                "Continue regular monitoring",
                "Schedule next inspection in 6 months",
                "Maintain current maintenance schedule"
            ]
        }
        return recommendations.get(urgency, [])
    
    def display_results(self, infra_name, infra_type, data_row, prediction):
        """Display prediction results"""
        print("\n" + "="*70)
        print("🏗️  INFRASTRUCTURE MAINTENANCE PREDICTION RESULTS")
        print("="*70)
        
        print(f"\n📍 Infrastructure Details:")
        print(f"   Name: {infra_name}")
        print(f"   Type: {infra_type.upper()}")
        
        if 'Bridge_ID' in data_row:
            print(f"   ID: {data_row['Bridge_ID']}")
        if 'District' in data_row:
            print(f"   District: {data_row['District']}")
        if 'Bridge_Type' in data_row:
            print(f"   Type: {data_row['Bridge_Type']}")
        
        print(f"\n📊 Current Status:")
        print(f"   Construction Year: {data_row.get('Construction_Year', 'N/A')}")
        print(f"   Condition Index: {data_row.get('Current_Condition_Index', 'N/A')}/100")
        print(f"   Days Since Last Maintenance: {data_row.get('Days_Since_Last_Maintenance', 'N/A')}")
        print(f"   Annual Traffic Volume: {data_row.get('Annual_Traffic_Volume', 'N/A'):,}")
        
        urgency, icon = self.get_urgency_level(prediction)
        
        print(f"\n🔮 Prediction:")
        print(f"   Days Until Maintenance Required: {prediction:.0f} days")
        print(f"   Urgency Level: {icon} {urgency}")
        
        recommendations = self.get_recommendations(urgency)
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")
        
        print("\n" + "="*70 + "\n")
    
    def run(self):
        """Main interactive loop"""
        print("\n" + "="*70)
        print("🏗️  TAMIL NADU INFRASTRUCTURE MAINTENANCE PREDICTION SYSTEM")
        print("="*70 + "\n")
        
        # Load model and data
        print("Loading model and data...")
        model_loaded = self.load_model()
        data_loaded = self.load_data()
        
        if not data_loaded:
            print("\n❌ Error: Could not load infrastructure data!")
            print("Please ensure data files exist in data/raw/ directory")
            return
        
        print("\n✓ System ready!\n")
        
        while True:
            # Step 1: Select infrastructure type
            print("\n" + "-"*70)
            print("STEP 1: Select Infrastructure Type")
            print("-"*70)
            print("1. Bridge")
            print("2. Road")
            print("3. Exit")
            
            choice = input("\nEnter your choice (1-3): ").strip()
            
            if choice == "3":
                print("\n👋 Thank you for using the prediction system!")
                break
            
            if choice == "1":
                infra_type = "bridge"
            elif choice == "2":
                infra_type = "road"
            else:
                print("\n❌ Invalid choice! Please select 1, 2, or 3.")
                continue
            
            # Step 2: Get infrastructure name
            print("\n" + "-"*70)
            print(f"STEP 2: Enter {infra_type.upper()} Name")
            print("-"*70)
            
            name = input(f"\nEnter the {infra_type} name (or 'back' to return): ").strip()
            
            if name.lower() == 'back':
                continue
            
            if not name:
                print("\n❌ Name cannot be empty!")
                continue
            
            # Step 3: Search for infrastructure
            print(f"\n🔍 Searching for '{name}'...")
            matches = self.search_infrastructure(infra_type, name)
            
            if matches is None or len(matches) == 0:
                print(f"\n❌ No {infra_type} found with name '{name}'")
                print("Please try again with a different name or check the spelling.")
                continue
            
            # If multiple matches, let user select
            if len(matches) > 1:
                print(f"\n✓ Found {len(matches)} matches:")
                print("-"*70)
                for idx, row in matches.iterrows():
                    name_col = 'Bridge_Name' if infra_type == 'bridge' else 'Road_Name'
                    id_col = 'Bridge_ID' if infra_type == 'bridge' else 'Road_ID'
                    print(f"{idx + 1}. {row[name_col]} ({row.get(id_col, 'N/A')})")
                
                selection = input(f"\nSelect {infra_type} (1-{len(matches)}): ").strip()
                
                try:
                    selected_idx = int(selection) - 1
                    if 0 <= selected_idx < len(matches):
                        selected_row = matches.iloc[selected_idx]
                    else:
                        print("\n❌ Invalid selection!")
                        continue
                except ValueError:
                    print("\n❌ Invalid input!")
                    continue
            else:
                selected_row = matches.iloc[0]
                name_col = 'Bridge_Name' if infra_type == 'bridge' else 'Road_Name'
                print(f"\n✓ Found: {selected_row[name_col]}")
            
            # Step 4: Make prediction
            print(f"\n🔮 Making prediction...")
            
            features = self.prepare_features(selected_row)
            if features is None:
                print("\n❌ Error preparing features for prediction!")
                continue
            
            if model_loaded and self.model is not None:
                prediction = self.predict_with_model(features)
                if prediction is None:
                    prediction = self.predict_with_formula(features)
                    print("⚠ Using formula-based prediction (model failed)")
            else:
                prediction = self.predict_with_formula(features)
                print("⚠ Using formula-based prediction (model not available)")
            
            if prediction is None:
                print("\n❌ Error making prediction!")
                continue
            
            # Display results
            name_col = 'Bridge_Name' if infra_type == 'bridge' else 'Road_Name'
            self.display_results(
                selected_row[name_col],
                infra_type,
                selected_row,
                prediction
            )
            
            # Ask if user wants to continue
            continue_choice = input("Would you like to make another prediction? (y/n): ").strip().lower()
            if continue_choice != 'y':
                print("\n👋 Thank you for using the prediction system!")
                break


if __name__ == "__main__":
    try:
        cli = InfrastructurePredictionCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 Exiting... Thank you!")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)

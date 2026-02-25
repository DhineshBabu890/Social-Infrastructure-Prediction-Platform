"""
Data Loader Module for Tamil Nadu Infrastructure Prediction System
Handles loading, validation, and initial exploration of infrastructure datasets
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DataLoader:
    """
    Data loading and validation class for infrastructure datasets
    
    Handles:
    - Loading data from multiple formats (CSV, Excel, JSON)
    - Data validation and schema checking
    - Initial data quality assessment
    - Data sampling for development
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize DataLoader with configuration
        
        Args:
            config: Configuration dictionary with data settings
        """
        self.config = config or {}
        self.required_columns = self.config.get('data', {}).get('required_columns', [
            'Bridge_ID', 'Construction_Year', 'Current_Condition_Index',
            'Last_Inspection_Date', 'Annual_Traffic_Volume', 'Bridge_Type'
        ])
        self.data = None
        self.validation_report = {}
        
    def load_csv(self, file_path: str, **kwargs) -> pd.DataFrame:
        """
        Load data from CSV file
        
        Args:
            file_path: Path to CSV file
            **kwargs: Additional arguments for pd.read_csv
            
        Returns:
            Loaded DataFrame
        """
        try:
            df = pd.read_csv(file_path, **kwargs)
            logger.info(f"[OK] Loaded CSV: {file_path}")
            logger.info(f"  Shape: {df.shape[0]} rows, {df.shape[1]} columns")
            self.data = df
            return df
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            raise
    
    def load_excel(self, file_path: str, sheet_name: str = 0, **kwargs) -> pd.DataFrame:
        """
        Load data from Excel file
        
        Args:
            file_path: Path to Excel file
            sheet_name: Sheet name or index
            **kwargs: Additional arguments for pd.read_excel
            
        Returns:
            Loaded DataFrame
        """
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
            logger.info(f"[OK] Loaded Excel: {file_path}")
            logger.info(f"  Shape: {df.shape[0]} rows, {df.shape[1]} columns")
            self.data = df
            return df
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading Excel: {e}")
            raise
    
    def validate_schema(self, df: pd.DataFrame = None) -> Tuple[bool, List[str]]:
        """
        Validate DataFrame schema against required columns
        
        Args:
            df: DataFrame to validate (uses self.data if not provided)
            
        Returns:
            Tuple of (is_valid, list of missing columns)
        """
        if df is None:
            df = self.data
            
        if df is None:
            return False, ["No data loaded"]
            
        missing_cols = [col for col in self.required_columns if col not in df.columns]
        
        if missing_cols:
            logger.warning(f"Missing required columns: {missing_cols}")
            return False, missing_cols
            
        logger.info("[OK] Schema validation passed")
        return True, []
    
    def get_data_quality_report(self, df: pd.DataFrame = None) -> Dict:
        """
        Generate comprehensive data quality report
        
        Args:
            df: DataFrame to analyze (uses self.data if not provided)
            
        Returns:
            Dictionary containing quality metrics
        """
        if df is None:
            df = self.data
            
        if df is None:
            return {"error": "No data loaded"}
            
        report = {
            "basic_info": {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            },
            "missing_values": {},
            "data_types": {},
            "duplicates": {
                "total_duplicates": int(df.duplicated().sum()),
                "duplicate_percentage": round(df.duplicated().sum() / len(df) * 100, 2)
            },
            "numerical_summary": {},
            "categorical_summary": {}
        }
        
        # Missing values per column
        for col in df.columns:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                report["missing_values"][col] = {
                    "count": int(missing_count),
                    "percentage": round(missing_count / len(df) * 100, 2)
                }
        
        # Data types
        report["data_types"] = df.dtypes.astype(str).to_dict()
        
        # Numerical columns summary
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        for col in numerical_cols[:10]:  # Limit to first 10 for readability
            report["numerical_summary"][col] = {
                "min": float(df[col].min()) if not pd.isna(df[col].min()) else None,
                "max": float(df[col].max()) if not pd.isna(df[col].max()) else None,
                "mean": float(df[col].mean()) if not pd.isna(df[col].mean()) else None,
                "std": float(df[col].std()) if not pd.isna(df[col].std()) else None
            }
        
        # Categorical columns summary
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols[:10]:  # Limit to first 10
            report["categorical_summary"][col] = {
                "unique_values": int(df[col].nunique()),
                "top_values": df[col].value_counts().head(5).to_dict()
            }
        
        self.validation_report = report
        return report
    
    def print_data_summary(self, df: pd.DataFrame = None) -> None:
        """
        Print formatted data summary to console
        
        Args:
            df: DataFrame to summarize (uses self.data if not provided)
        """
        if df is None:
            df = self.data
            
        if df is None:
            print("No data loaded")
            return
            
        print("\n" + "="*70)
        print("  INFRASTRUCTURE DATA SUMMARY")
        print("="*70)
        print(f"\n  Total Records: {len(df):,}")
        print(f"  Total Features: {len(df.columns)}")
        print(f"  Memory Usage: {df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
        
        # Missing values
        total_missing = df.isnull().sum().sum()
        total_cells = len(df) * len(df.columns)
        print(f"\n  Missing Values: {total_missing:,} ({total_missing/total_cells*100:.2f}%)")
        
        # Duplicates
        duplicates = df.duplicated().sum()
        print(f"  Duplicate Rows: {duplicates:,} ({duplicates/len(df)*100:.2f}%)")
        
        # Data types breakdown
        print("\n  Data Types:")
        for dtype, count in df.dtypes.value_counts().items():
            print(f"    - {dtype}: {count} columns")
        
        # Column listing
        print("\n  Columns:")
        for i, col in enumerate(df.columns, 1):
            dtype = df[col].dtype
            missing = df[col].isnull().sum()
            missing_pct = f"({missing/len(df)*100:.1f}% missing)" if missing > 0 else ""
            print(f"    {i:3d}. {col:<35} [{dtype}] {missing_pct}")
        
        print("\n" + "="*70 + "\n")
    
    def sample_data(self, df: pd.DataFrame = None, n: int = 1000, 
                    random_state: int = 42) -> pd.DataFrame:
        """
        Get stratified sample of data for development
        
        Args:
            df: DataFrame to sample (uses self.data if not provided)
            n: Number of samples
            random_state: Random seed
            
        Returns:
            Sampled DataFrame
        """
        if df is None:
            df = self.data
            
        if df is None:
            raise ValueError("No data loaded")
            
        if len(df) <= n:
            return df.copy()
            
        return df.sample(n=n, random_state=random_state).reset_index(drop=True)
    
    def save_processed_data(self, df: pd.DataFrame, output_path: str) -> None:
        """
        Save processed data to file
        
        Args:
            df: DataFrame to save
            output_path: Output file path
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        if output_path.endswith('.csv'):
            df.to_csv(output_path, index=False)
        elif output_path.endswith('.parquet'):
            df.to_parquet(output_path, index=False)
        elif output_path.endswith('.pkl'):
            df.to_pickle(output_path)
        else:
            df.to_csv(output_path, index=False)
            
        logger.info(f"[OK] Data saved to {output_path}")


class SyntheticDataGenerator:
    """
    Generate synthetic infrastructure data for development and testing
    
    Creates realistic data based on Tamil Nadu infrastructure patterns
    """
    
    def __init__(self, random_state: int = 42):
        """
        Initialize generator with random state
        
        Args:
            random_state: Random seed for reproducibility
        """
        self.random_state = random_state
        np.random.seed(random_state)
        
        # Tamil Nadu specific configurations
        self.bridge_types = ['RCC', 'Steel', 'Arch', 'Cantilever', 'Suspension', 'Box Girder']
        self.material_types = ['Reinforced Concrete', 'Prestressed Concrete', 'Steel', 'Composite']
        self.road_types = ['National Highway', 'State Highway', 'Major District Road', 'Other District Road']
        self.districts = [
            'Chennai', 'Coimbatore', 'Madurai', 'Tiruchirappalli', 'Salem', 
            'Tirunelveli', 'Tiruppur', 'Vellore', 'Erode', 'Thoothukkudi',
            'Thanjavur', 'Dindigul', 'Krishnagiri', 'Kanchipuram', 'Cuddalore'
        ]
        
    def generate_bridge_data(self, n_samples: int = 1000) -> pd.DataFrame:
        """
        Generate synthetic bridge/road infrastructure data
        
        Args:
            n_samples: Number of samples to generate
            
        Returns:
            DataFrame with synthetic infrastructure data
        """
        np.random.seed(self.random_state)
        
        # Generate base data
        data = {
            'Bridge_ID': [f'TN-BR-{str(i).zfill(5)}' for i in range(1, n_samples + 1)],
            
            # Location data
            'District': np.random.choice(self.districts, n_samples),
            'Location_Latitude': np.random.uniform(8.0, 13.5, n_samples),
            'Location_Longitude': np.random.uniform(76.0, 80.5, n_samples),
            
            # Infrastructure characteristics
            'Bridge_Type': np.random.choice(self.bridge_types, n_samples, 
                                            p=[0.35, 0.20, 0.15, 0.12, 0.08, 0.10]),
            'Material_Type': np.random.choice(self.material_types, n_samples,
                                              p=[0.45, 0.30, 0.15, 0.10]),
            'Road_Type': np.random.choice(self.road_types, n_samples,
                                          p=[0.20, 0.30, 0.35, 0.15]),
            
            # Age and construction
            'Construction_Year': np.random.randint(1970, 2024, n_samples),
            'Design_Life_Years': np.random.choice([50, 75, 100], n_samples, p=[0.3, 0.5, 0.2]),
            
            # Dimensions (approximate for bridges)
            'Length_Meters': np.random.gamma(shape=3, scale=50, size=n_samples),
            'Width_Meters': np.random.uniform(5, 25, n_samples),
            'Span_Count': np.random.choice([1, 2, 3, 4, 5], n_samples, p=[0.3, 0.35, 0.2, 0.1, 0.05]),
            
            # Condition metrics (0-100 scale)
            'Current_Condition_Index': np.clip(np.random.normal(70, 15, n_samples), 20, 100),
            'Surface_Condition_Rating': np.clip(np.random.normal(6.5, 1.5, n_samples), 1, 10),
            'Structural_Rating': np.clip(np.random.normal(7.0, 1.2, n_samples), 1, 10),
            
            # Traffic data
            'Annual_Traffic_Volume': np.random.exponential(30000, n_samples).astype(int),
            'Average_Daily_Traffic': np.random.exponential(100, n_samples).astype(int),
            'Heavy_Vehicle_Percentage': np.random.uniform(10, 45, n_samples),
            
            # Environmental factors
            'Rainfall_Annual_mm': np.random.uniform(600, 2500, n_samples),
            'Flood_Risk_Zone': np.random.choice([True, False], n_samples, p=[0.25, 0.75]),
            'Coastal_Proximity_km': np.random.exponential(100, n_samples),
            
            # Maintenance history
            'Total_Maintenance_Count': np.random.poisson(5, n_samples),
            'Cost_Last_Maintenance': np.random.exponential(250000, n_samples),
            
            # Structural issues
            'Has_Cracks': np.random.choice([True, False], n_samples, p=[0.35, 0.65]),
            'Has_Corrosion': np.random.choice([True, False], n_samples, p=[0.25, 0.75]),
            'Has_Settlement': np.random.choice([True, False], n_samples, p=[0.15, 0.85]),
            'Has_Spalling': np.random.choice([True, False], n_samples, p=[0.20, 0.80]),
        }
        
        df = pd.DataFrame(data)
        
        # Calculate derived fields
        current_year = 2025
        df['Infrastructure_Age'] = current_year - df['Construction_Year']
        df['Remaining_Design_Life'] = df['Design_Life_Years'] - df['Infrastructure_Age']
        df['Load_Capacity_Remaining'] = np.clip(
            100 - (df['Infrastructure_Age'] / df['Design_Life_Years'] * 50) - 
            (100 - df['Current_Condition_Index']) * 0.3,
            20, 100
        )
        
        # Generate inspection dates (last 3 years)
        base_date = datetime(2025, 1, 1)
        days_ago = np.random.randint(30, 1095, n_samples)  # 1 month to 3 years ago
        df['Last_Inspection_Date'] = [
            (base_date - pd.Timedelta(days=int(d))).strftime('%Y-%m-%d') 
            for d in days_ago
        ]
        df['Days_Since_Inspection'] = days_ago
        
        # Generate last maintenance dates
        maintenance_days_ago = np.random.randint(90, 1825, n_samples)  # 3 months to 5 years
        df['Last_Maintenance_Date'] = [
            (base_date - pd.Timedelta(days=int(d))).strftime('%Y-%m-%d') 
            for d in maintenance_days_ago
        ]
        df['Days_Since_Last_Maintenance'] = maintenance_days_ago
        
        # Generate target variable: Days_Until_Maintenance
        # Complex formula based on multiple factors
        df['Days_Until_Maintenance'] = self._calculate_maintenance_days(df)
        
        # Round numerical columns
        df['Length_Meters'] = df['Length_Meters'].round(1)
        df['Width_Meters'] = df['Width_Meters'].round(1)
        df['Current_Condition_Index'] = df['Current_Condition_Index'].round(1)
        df['Surface_Condition_Rating'] = df['Surface_Condition_Rating'].round(1)
        df['Structural_Rating'] = df['Structural_Rating'].round(1)
        df['Heavy_Vehicle_Percentage'] = df['Heavy_Vehicle_Percentage'].round(1)
        df['Rainfall_Annual_mm'] = df['Rainfall_Annual_mm'].round(0)
        df['Coastal_Proximity_km'] = df['Coastal_Proximity_km'].round(1)
        df['Cost_Last_Maintenance'] = df['Cost_Last_Maintenance'].round(0)
        df['Load_Capacity_Remaining'] = df['Load_Capacity_Remaining'].round(1)
        
        logger.info(f"[OK] Generated {n_samples} synthetic infrastructure records")
        
        return df
    
    def _calculate_maintenance_days(self, df: pd.DataFrame) -> np.ndarray:
        """
        Calculate target variable: days until maintenance needed
        Uses a realistic formula based on multiple factors
        """
        # Base maintenance interval (365 days for well-maintained infrastructure)
        base_days = 365
        
        # Condition factor (lower condition = sooner maintenance)
        condition_factor = df['Current_Condition_Index'] / 100
        
        # Age factor (older infrastructure = sooner maintenance)
        age_factor = np.clip(1 - (df['Infrastructure_Age'] / 80), 0.2, 1.0)
        
        # Traffic factor (more traffic = sooner maintenance)
        traffic_factor = np.clip(1 - np.log1p(df['Annual_Traffic_Volume']) / 15, 0.3, 1.0)
        
        # Environmental factor
        rainfall_factor = np.clip(1 - df['Rainfall_Annual_mm'] / 3000, 0.5, 1.0)
        coastal_factor = np.where(df['Coastal_Proximity_km'] < 50, 0.8, 1.0)
        
        # Structural issues factor
        issues_count = (df['Has_Cracks'].astype(int) + df['Has_Corrosion'].astype(int) + 
                       df['Has_Settlement'].astype(int) + df['Has_Spalling'].astype(int))
        issue_factor = np.clip(1 - issues_count * 0.15, 0.4, 1.0)
        
        # Days since last maintenance factor
        maintenance_factor = np.clip(1 - df['Days_Since_Last_Maintenance'] / 2000, 0.3, 1.0)
        
        # Combined calculation
        days = (base_days * 
                condition_factor * 
                age_factor * 
                traffic_factor * 
                rainfall_factor * 
                coastal_factor * 
                issue_factor * 
                maintenance_factor)
        
        # Add some noise
        noise = np.random.normal(0, 20, len(df))
        days = days + noise
        
        # Clip to reasonable range (15 days to 2 years)
        days = np.clip(days, 15, 730)
        
        return days.round(0).astype(int)


if __name__ == "__main__":
    # Test data generation
    print("Testing DataLoader and SyntheticDataGenerator...")
    
    # Generate synthetic data
    generator = SyntheticDataGenerator(random_state=42)
    df = generator.generate_bridge_data(n_samples=1500)
    
    # Test DataLoader
    loader = DataLoader()
    loader.data = df
    
    # Print summary
    loader.print_data_summary()
    
    # Get quality report
    report = loader.get_data_quality_report()
    print(f"\nData Quality Report Generated: {len(report)} sections")
    
    # Save to file
    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/synthetic_infrastructure_data.csv", index=False)
    print("\n[OK] Synthetic data saved to data/processed/synthetic_infrastructure_data.csv")

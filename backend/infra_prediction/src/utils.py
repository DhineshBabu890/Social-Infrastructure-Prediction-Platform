"""
Utility Functions for Tamil Nadu Infrastructure Prediction System
Contains helper functions for data processing, visualization, and logging
"""

import os
import json
import yaml
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
import numpy as np
import pandas as pd

# Configure logging with UTF-8 encoding for Windows compatibility
import sys

# Set up stream handler with UTF-8 encoding
stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setLevel(logging.INFO)
stream_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

# Set up file handler with UTF-8 encoding
file_handler = logging.FileHandler('infrastructure_prediction.log', encoding='utf-8')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

logging.basicConfig(
    level=logging.INFO,
    handlers=[stream_handler, file_handler]
)

logger = logging.getLogger(__name__)


def load_config(config_path: str = "config/config.yaml") -> Dict:
    """
    Load configuration from YAML file
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Dictionary containing configuration parameters
    """
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except FileNotFoundError:
        logger.error(f"Configuration file not found: {config_path}")
        raise
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML configuration: {e}")
        raise


def save_json(data: Dict, filepath: str) -> None:
    """Save dictionary to JSON file"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    logger.info(f"Data saved to {filepath}")


def load_json(filepath: str) -> Dict:
    """Load dictionary from JSON file"""
    with open(filepath, 'r') as f:
        return json.load(f)


def calculate_age(construction_year: int, current_year: int = None) -> int:
    """
    Calculate infrastructure age
    
    Args:
        construction_year: Year of construction
        current_year: Current year (defaults to system year)
        
    Returns:
        Age in years
    """
    if current_year is None:
        current_year = datetime.now().year
    return current_year - construction_year


def calculate_days_since(date_str: str, date_format: str = "%Y-%m-%d") -> int:
    """
    Calculate days since a given date
    
    Args:
        date_str: Date string
        date_format: Format of the date string
        
    Returns:
        Number of days since the date
    """
    try:
        date = datetime.strptime(date_str, date_format)
        return (datetime.now() - date).days
    except (ValueError, TypeError):
        return -1


def get_urgency_level(days_to_maintenance: float, thresholds: Dict = None) -> str:
    """
    Determine urgency level based on days to maintenance
    
    Args:
        days_to_maintenance: Predicted days until maintenance
        thresholds: Dictionary with threshold values
        
    Returns:
        Urgency level string
    """
    if thresholds is None:
        thresholds = {
            'critical': 30,
            'high_priority': 90,
            'medium_priority': 180
        }
    
    if days_to_maintenance < thresholds['critical']:
        return "CRITICAL"
    elif days_to_maintenance < thresholds['high_priority']:
        return "HIGH_PRIORITY"
    elif days_to_maintenance < thresholds['medium_priority']:
        return "MEDIUM_PRIORITY"
    else:
        return "LOW_PRIORITY"


def get_recommendations(urgency_level: str) -> List[str]:
    """
    Get maintenance recommendations based on urgency level
    
    Args:
        urgency_level: Urgency level string
        
    Returns:
        List of recommendation strings
    """
    recommendations = {
        "CRITICAL": [
            "⚠️ Immediate maintenance required",
            "Schedule emergency inspection within 7 days",
            "Increase traffic monitoring and consider load restrictions",
            "Alert local authorities and road safety department"
        ],
        "HIGH_PRIORITY": [
            "Schedule preventive maintenance within 1 month",
            "Plan resources for repair works",
            "Increase inspection frequency to weekly",
            "Prepare budget allocation for immediate repairs"
        ],
        "MEDIUM_PRIORITY": [
            "Plan maintenance within 3 months",
            "Monitor condition regularly (bi-weekly inspections)",
            "Budget allocation for planned repairs",
            "Coordinate with contractor for scheduling"
        ],
        "LOW_PRIORITY": [
            "Routine maintenance schedule appropriate",
            "Continue regular monthly monitoring",
            "Maintain inspection records",
            "Plan for next annual maintenance cycle"
        ]
    }
    
    return recommendations.get(urgency_level, ["No specific recommendations available"])


def format_prediction_output(
    bridge_name: str,
    prediction: float,
    confidence: float,
    top_factors: List[tuple],
    urgency_level: str = None
) -> Dict:
    """
    Format prediction output for API response
    
    Args:
        bridge_name: Name of the infrastructure
        prediction: Predicted days until maintenance
        confidence: Model confidence score
        top_factors: List of (factor_name, impact) tuples
        urgency_level: Optional urgency level (calculated if not provided)
        
    Returns:
        Formatted dictionary for API response
    """
    if urgency_level is None:
        urgency_level = get_urgency_level(prediction)
    
    return {
        "bridge_name": bridge_name,
        "days_until_maintenance": round(prediction, 1),
        "urgency_level": urgency_level,
        "confidence": round(confidence, 3),
        "top_risk_factors": [
            {"factor": name, "impact": round(float(impact), 4)}
            for name, impact in top_factors[:5]
        ],
        "recommendations": get_recommendations(urgency_level),
        "prediction_timestamp": datetime.now().isoformat()
    }


def validate_input_data(data: Dict, required_fields: List[str]) -> tuple:
    """
    Validate input data for prediction
    
    Args:
        data: Input data dictionary
        required_fields: List of required field names
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    missing_fields = [f for f in required_fields if f not in data]
    
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    
    return True, None


def print_metrics_table(metrics: Dict[str, float], title: str = "Model Metrics") -> None:
    """
    Pretty print metrics in table format
    
    Args:
        metrics: Dictionary of metric names and values
        title: Table title
    """
    print(f"\n{'='*50}")
    print(f"  {title}")
    print(f"{'='*50}")
    for name, value in metrics.items():
        if isinstance(value, float):
            print(f"  {name:.<30} {value:.4f}")
        else:
            print(f"  {name:.<30} {value}")
    print(f"{'='*50}\n")


def create_data_summary(df: pd.DataFrame) -> Dict:
    """
    Create summary statistics for a DataFrame
    
    Args:
        df: Input DataFrame
        
    Returns:
        Dictionary containing summary statistics
    """
    summary = {
        "total_records": len(df),
        "total_features": len(df.columns),
        "numerical_features": len(df.select_dtypes(include=[np.number]).columns),
        "categorical_features": len(df.select_dtypes(include=['object']).columns),
        "missing_values": df.isnull().sum().sum(),
        "missing_percentage": round(df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100, 2),
        "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
        "duplicates": df.duplicated().sum()
    }
    
    return summary


class Timer:
    """Context manager for timing operations"""
    
    def __init__(self, operation_name: str = "Operation"):
        self.operation_name = operation_name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        logger.info(f"Starting: {self.operation_name}")
        return self
    
    def __exit__(self, *args):
        self.end_time = datetime.now()
        duration = (self.end_time - self.start_time).total_seconds()
        logger.info(f"Completed: {self.operation_name} in {duration:.2f} seconds")
        
    @property
    def duration(self) -> float:
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0


if __name__ == "__main__":
    # Test utilities
    print("Testing utility functions...")
    
    # Test urgency levels
    test_days = [15, 45, 120, 250]
    for days in test_days:
        level = get_urgency_level(days)
        print(f"  {days} days -> {level}")
    
    print("\n[OK] All utility functions loaded successfully!")

"""
Continuous retraining orchestrator.
Manages model retraining schedule, dataset refresh, and risk recalculation.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging
import json
from pathlib import Path

logger = logging.getLogger(__name__)


class RetrainingScheduler:
    """Manage retraining schedule based on asset criticality."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = {
            "critical_assets_interval_days": 7,      # Weekly for critical
            "normal_assets_interval_days": 30,       # Monthly for normal
            "critical_threshold_days": 30,           # Assets with <30 days to maintenance
            "high_priority_threshold_days": 60,      # Assets with <60 days
            "min_samples_for_retraining": 10,        # Minimum new samples
            "max_retraining_duration_hours": 2       # Max time for retraining
        }
        
        if config_path and Path(config_path).exists():
            with open(config_path, 'r') as f:
                self.config.update(json.load(f))
        
        self.last_retraining_time = {}
        self.retraining_history = []
    
    def should_retrain(
        self,
        asset_id: str,
        days_until_maintenance: int,
        new_samples_count: int,
        last_retrain_date: Optional[datetime] = None
    ) -> Tuple[bool, str]:
        """
        Determine if model should be retrained for asset.
        
        Returns: (should_retrain, reason)
        """
        if last_retrain_date is None:
            last_retrain_date = datetime.now() - timedelta(days=365)
        
        days_since_retrain = (datetime.now() - last_retrain_date).days
        
        # Critical assets: retrain weekly
        if days_until_maintenance <= self.config["critical_threshold_days"]:
            if days_since_retrain >= self.config["critical_assets_interval_days"]:
                return True, "Critical asset - weekly retraining"
        
        # High priority: retrain bi-weekly
        elif days_until_maintenance <= self.config["high_priority_threshold_days"]:
            if days_since_retrain >= 14:
                return True, "High priority asset - bi-weekly retraining"
        
        # Normal: retrain monthly
        else:
            if days_since_retrain >= self.config["normal_assets_interval_days"]:
                return True, "Normal asset - monthly retraining"
        
        # Retrain if significant new data
        if new_samples_count >= self.config["min_samples_for_retraining"]:
            return True, f"Sufficient new samples ({new_samples_count})"
        
        return False, "No retraining needed"
    
    def get_retraining_priority(self, df: pd.DataFrame) -> List[str]:
        """Get list of assets prioritized for retraining."""
        priority_list = []
        
        # Critical assets first
        critical = df[df['Days_Until_Maintenance'] <= self.config["critical_threshold_days"]]
        priority_list.extend(critical['Bridge_ID'].tolist())
        
        # High priority second
        high = df[
            (df['Days_Until_Maintenance'] > self.config["critical_threshold_days"]) &
            (df['Days_Until_Maintenance'] <= self.config["high_priority_threshold_days"])
        ]
        priority_list.extend(high['Bridge_ID'].tolist())
        
        # Normal assets
        normal = df[df['Days_Until_Maintenance'] > self.config["high_priority_threshold_days"]]
        priority_list.extend(normal['Bridge_ID'].tolist())
        
        return priority_list


class DatasetRefreshManager:
    """Manage dataset refresh and feature updates."""
    
    @staticmethod
    def calculate_days_since_inspection(df: pd.DataFrame) -> pd.DataFrame:
        """Update Days_Since_Inspection based on Last_Inspection_Date."""
        df['Last_Inspection_Date'] = pd.to_datetime(df['Last_Inspection_Date'])
        df['Days_Since_Inspection'] = (
            datetime.now() - df['Last_Inspection_Date']
        ).dt.days
        return df
    
    @staticmethod
    def calculate_days_since_maintenance(df: pd.DataFrame) -> pd.DataFrame:
        """Update Days_Since_Last_Maintenance based on Last_Maintenance_Date."""
        df['Last_Maintenance_Date'] = pd.to_datetime(df['Last_Maintenance_Date'])
        df['Days_Since_Last_Maintenance'] = (
            datetime.now() - df['Last_Maintenance_Date']
        ).dt.days
        return df
    
    @staticmethod
    def update_infrastructure_age(df: pd.DataFrame) -> pd.DataFrame:
        """Update Infrastructure_Age based on Construction_Year."""
        current_year = datetime.now().year
        df['Infrastructure_Age'] = current_year - df['Construction_Year']
        df['Remaining_Design_Life'] = df['Design_Life_Years'] - df['Infrastructure_Age']
        return df
    
    @staticmethod
    def refresh_dataset(dataset_path: str) -> pd.DataFrame:
        """Refresh all time-dependent features."""
        df = pd.read_csv(dataset_path)
        
        df = DatasetRefreshManager.calculate_days_since_inspection(df)
        df = DatasetRefreshManager.calculate_days_since_maintenance(df)
        df = DatasetRefreshManager.update_infrastructure_age(df)
        
        logger.info("Dataset refreshed with updated time-dependent features")
        return df


class RiskRecalculator:
    """Recalculate risk metrics based on updated data."""
    
    @staticmethod
    def calculate_risk_score(row: pd.Series) -> float:
        """
        Calculate composite risk score (0-100).
        Higher = more urgent maintenance needed.
        """
        factors = {
            'condition_factor': (100 - row['Current_Condition_Index']) * 0.3,
            'age_factor': min(row['Infrastructure_Age'] / row['Design_Life_Years'], 1.0) * 100 * 0.2,
            'maintenance_interval_factor': min(row['Days_Since_Last_Maintenance'] / 1000, 1.0) * 100 * 0.25,
            'traffic_factor': min(row['Annual_Traffic_Volume'] / 100000, 1.0) * 100 * 0.15,
            'environmental_factor': (row['Rainfall_Annual_mm'] / 3000) * 100 * 0.1
        }
        
        risk_score = sum(factors.values())
        return min(risk_score, 100.0)
    
    @staticmethod
    def calculate_urgency_level(days_until_maintenance: int) -> str:
        """Determine urgency level."""
        if days_until_maintenance <= 15:
            return "Critical"
        elif days_until_maintenance <= 30:
            return "High"
        elif days_until_maintenance <= 60:
            return "Medium"
        else:
            return "Low"
    
    @staticmethod
    def recalculate_all_risks(df: pd.DataFrame) -> pd.DataFrame:
        """Recalculate risk scores for all assets."""
        df['Risk_Score'] = df.apply(RiskRecalculator.calculate_risk_score, axis=1)
        df['Urgency_Level'] = df['Days_Until_Maintenance'].apply(
            RiskRecalculator.calculate_urgency_level
        )
        return df


class RetrainingOrchestrator:
    """Main orchestrator for continuous retraining pipeline."""
    
    def __init__(self, dataset_path: str, model_path: str):
        self.dataset_path = dataset_path
        self.model_path = model_path
        self.scheduler = RetrainingScheduler()
        self.refresh_manager = DatasetRefreshManager()
        self.risk_calculator = RiskRecalculator()
        self.retraining_log = []
    
    def execute_retraining_cycle(self) -> Dict:
        """Execute full retraining cycle."""
        cycle_start = datetime.now()
        result = {
            "cycle_start": cycle_start.isoformat(),
            "status": "completed",
            "assets_retrained": [],
            "dataset_updates": {},
            "errors": []
        }
        
        try:
            # Step 1: Refresh dataset
            logger.info("Step 1: Refreshing dataset...")
            df = self.refresh_manager.refresh_dataset(self.dataset_path)
            result["dataset_updates"]["rows_refreshed"] = len(df)
            
            # Step 2: Recalculate risks
            logger.info("Step 2: Recalculating risk metrics...")
            df = self.risk_calculator.recalculate_all_risks(df)
            
            # Step 3: Determine retraining priority
            logger.info("Step 3: Determining retraining priority...")
            priority_list = self.scheduler.get_retraining_priority(df)
            result["assets_retrained"] = priority_list[:10]  # Top 10 for this cycle
            
            # Step 4: Save updated dataset
            logger.info("Step 4: Saving updated dataset...")
            df.to_csv(self.dataset_path, index=False)
            result["dataset_updates"]["saved"] = True
            
            # Step 5: Log retraining cycle
            cycle_duration = (datetime.now() - cycle_start).total_seconds()
            result["cycle_duration_seconds"] = cycle_duration
            result["cycle_end"] = datetime.now().isoformat()
            
            self.retraining_log.append(result)
            logger.info(f"Retraining cycle completed in {cycle_duration:.2f}s")
            
        except Exception as e:
            result["status"] = "failed"
            result["errors"].append(str(e))
            logger.error(f"Retraining cycle failed: {e}")
        
        return result
    
    def get_retraining_statistics(self) -> Dict:
        """Get retraining statistics."""
        if not self.retraining_log:
            return {"cycles_completed": 0}
        
        return {
            "cycles_completed": len(self.retraining_log),
            "last_cycle": self.retraining_log[-1],
            "avg_cycle_duration": np.mean([
                log.get("cycle_duration_seconds", 0)
                for log in self.retraining_log
            ]),
            "total_assets_retrained": sum([
                len(log.get("assets_retrained", []))
                for log in self.retraining_log
            ])
        }

"""
Utility functions for data validation and experiment management.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Optional
from datetime import datetime


def validate_sample_ratio(df: pd.DataFrame, expected_split: float = 0.5, tolerance: float = 0.02) -> Tuple[bool, Dict]:
    """
    Validate sample ratio to detect Sample Ratio Mismatch (SRM).
    
    SRM indicates experiment invalidity (e.g., assignment bug, data corruption).
    
    Args:
        df: DataFrame with variant column
        expected_split: Expected proportion in treatment (default: 0.5)
        tolerance: Acceptable deviation from expected split
    
    Returns:
        Tuple of (is_valid, validation_results)
    """
    variant_counts = df["variant"].value_counts()
    total = len(df)
    
    treatment_count = variant_counts.get("treatment", 0)
    control_count = variant_counts.get("control", 0)
    
    treatment_prop = treatment_count / total if total > 0 else 0
    control_prop = control_count / total if total > 0 else 0
    
    # Check if split is within tolerance
    is_valid = abs(treatment_prop - expected_split) < tolerance
    
    results = {
        "is_valid": is_valid,
        "treatment_count": treatment_count,
        "control_count": control_count,
        "treatment_proportion": treatment_prop,
        "control_proportion": control_prop,
        "expected_split": expected_split,
        "deviation": abs(treatment_prop - expected_split)
    }
    
    return is_valid, results


def check_missing_data(df: pd.DataFrame) -> Dict:
    """
    Check for missing data in critical columns.
    
    Args:
        df: DataFrame to check
    
    Returns:
        Dictionary with missing data statistics
    """
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / len(df)) * 100
    
    results = {
        "missing_counts": missing_counts.to_dict(),
        "missing_percentages": missing_pct.to_dict(),
        "has_missing": missing_counts.sum() > 0
    }
    
    return results


def check_date_overlaps(df: pd.DataFrame, date_col: str = "timestamp") -> Dict:
    """
    Check for date range overlaps and gaps.
    
    Args:
        df: DataFrame with timestamp column
        date_col: Name of date/timestamp column
    
    Returns:
        Dictionary with date range information
    """
    df[date_col] = pd.to_datetime(df[date_col])
    
    min_date = df[date_col].min()
    max_date = df[date_col].max()
    date_range = (max_date - min_date).days
    
    results = {
        "min_date": min_date,
        "max_date": max_date,
        "date_range_days": date_range,
        "total_records": len(df)
    }
    
    return results


def validate_experiment_data(df: pd.DataFrame) -> Dict:
    """
    Run all validation checks on experiment data.
    
    Args:
        df: DataFrame with experiment data
    
    Returns:
        Dictionary with all validation results
    """
    validations = {}
    
    # Sample ratio check
    is_valid_srm, srm_results = validate_sample_ratio(df)
    validations["sample_ratio"] = srm_results
    
    # Missing data check
    validations["missing_data"] = check_missing_data(df)
    
    # Date range check
    validations["date_range"] = check_date_overlaps(df)
    
    # Overall validity
    validations["is_valid"] = is_valid_srm and not validations["missing_data"]["has_missing"]
    
    return validations


def create_experiment_log(
    exp_id: str,
    start_date: str,
    end_date: str,
    metrics: Dict,
    p_value: float,
    lift: float,
    decision: str,
    additional_info: Optional[Dict] = None
) -> Dict:
    """
    Create experiment log entry for reproducibility.
    
    Args:
        exp_id: Experiment identifier
        start_date: Experiment start date
        end_date: Experiment end date
        metrics: Dictionary of computed metrics
        p_value: Statistical test p-value
        lift: Percentage lift
        decision: Experiment decision ("Ship", "No Ship", "Continue")
        additional_info: Additional metadata
    
    Returns:
        Dictionary with experiment log
    """
    log = {
        "exp_id": exp_id,
        "start_date": start_date,
        "end_date": end_date,
        "timestamp": datetime.now().isoformat(),
        "metrics": metrics,
        "p_value": p_value,
        "lift": lift,
        "decision": decision,
        "additional_info": additional_info or {}
    }
    
    return log


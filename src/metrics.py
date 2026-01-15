"""
Metric computation module.

Computes primary and guardrail metrics for A/B experiments.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple


def compute_ctr(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute Click-Through Rate (CTR) by variant.
    
    CTR = clicks / impressions
    
    Args:
        df: DataFrame with columns: variant, event_type
    
    Returns:
        DataFrame with CTR metrics by variant
    """
    metrics = (
        df.groupby("variant")
        .agg(
            impressions=("event_type", lambda x: (x == "view").sum()),
            clicks=("event_type", lambda x: (x == "click").sum())
        )
        .reset_index()
    )
    
    metrics["ctr"] = metrics["clicks"] / metrics["impressions"]
    metrics["ctr"] = metrics["ctr"].fillna(0)
    
    return metrics


def compute_session_duration(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute average session duration by variant.
    
    Args:
        df: DataFrame with columns: variant, session_duration
    
    Returns:
        DataFrame with session duration metrics by variant
    """
    metrics = (
        df.groupby("variant")
        .agg(
            mean_duration=("session_duration", "mean"),
            median_duration=("session_duration", "median"),
            count=("session_duration", "count")
        )
        .reset_index()
    )
    
    return metrics


def compute_conversion_rate(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute conversion rate by variant.
    
    Conversion Rate = purchases / users
    
    Args:
        df: DataFrame with columns: variant, event_type, user_id
    
    Returns:
        DataFrame with conversion rate metrics by variant
    """
    # Get unique users per variant
    users = df.groupby("variant")["user_id"].nunique().reset_index()
    users.columns = ["variant", "unique_users"]
    
    # Count purchases per variant
    purchases = (
        df[df["event_type"] == "purchase"]
        .groupby("variant")
        .size()
        .reset_index(name="purchases")
    )
    
    metrics = users.merge(purchases, on="variant", how="left")
    metrics["purchases"] = metrics["purchases"].fillna(0)
    metrics["conversion_rate"] = metrics["purchases"] / metrics["unique_users"]
    
    return metrics


def compute_bounce_rate(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute bounce rate (guardrail metric).
    
    Bounce Rate = single-event sessions / total sessions
    
    Args:
        df: DataFrame with columns: variant, user_id, timestamp
    
    Returns:
        DataFrame with bounce rate by variant
    """
    # Count events per user (simplified: users with only 1 event = bounced)
    user_event_counts = (
        df.groupby(["variant", "user_id"])
        .size()
        .reset_index(name="event_count")
    )
    
    total_users = user_event_counts.groupby("variant").size().reset_index(name="total_users")
    bounced_users = (
        user_event_counts[user_event_counts["event_count"] == 1]
        .groupby("variant")
        .size()
        .reset_index(name="bounced_users")
    )
    
    metrics = total_users.merge(bounced_users, on="variant", how="left")
    metrics["bounced_users"] = metrics["bounced_users"].fillna(0)
    metrics["bounce_rate"] = metrics["bounced_users"] / metrics["total_users"]
    
    return metrics


def compute_error_rate(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute error rate (guardrail metric).
    
    Error Rate = error events / total events
    
    Args:
        df: DataFrame with columns: variant, event_type
    
    Returns:
        DataFrame with error rate by variant
    """
    total_events = df.groupby("variant").size().reset_index(name="total_events")
    
    error_events = (
        df[df["event_type"] == "error"]
        .groupby("variant")
        .size()
        .reset_index(name="error_events")
    )
    
    metrics = total_events.merge(error_events, on="variant", how="left")
    metrics["error_events"] = metrics["error_events"].fillna(0)
    metrics["error_rate"] = metrics["error_events"] / metrics["total_events"]
    
    return metrics


def compute_all_metrics(df: pd.DataFrame, primary_metric: str = "ctr") -> Dict[str, pd.DataFrame]:
    """
    Compute all metrics (primary + guardrails).
    
    Args:
        df: DataFrame with experiment data
        primary_metric: Primary metric to compute ("ctr", "conversion_rate", "session_duration")
    
    Returns:
        Dictionary of metric DataFrames
    """
    results = {}
    
    # Primary metric
    if primary_metric == "ctr":
        results["primary"] = compute_ctr(df)
    elif primary_metric == "conversion_rate":
        results["primary"] = compute_conversion_rate(df)
    elif primary_metric == "session_duration":
        results["primary"] = compute_session_duration(df)
    
    # Guardrail metrics
    results["bounce_rate"] = compute_bounce_rate(df)
    results["error_rate"] = compute_error_rate(df)
    
    return results


def calculate_lift(control_value: float, treatment_value: float) -> float:
    """
    Calculate percentage lift.
    
    Lift = (treatment - control) / control * 100
    
    Args:
        control_value: Metric value for control group
        treatment_value: Metric value for treatment group
    
    Returns:
        Percentage lift
    """
    if control_value == 0:
        return 0.0
    return ((treatment_value - control_value) / control_value) * 100


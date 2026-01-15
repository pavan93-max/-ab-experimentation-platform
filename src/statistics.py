"""
Statistical hypothesis testing module.

Implements Z-test, t-test, and bootstrap methods for A/B testing.
"""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.weightstats import ttest_ind
from typing import Tuple, Dict, Optional


def z_test_proportion(
    clicks_treatment: int,
    impressions_treatment: int,
    clicks_control: int,
    impressions_control: int,
    alternative: str = "two-sided"
) -> Tuple[float, float]:
    """
    Perform Z-test for proportions (e.g., CTR, conversion rate).
    
    H0: p_treatment = p_control
    H1: p_treatment != p_control (or > for one-sided)
    
    Args:
        clicks_treatment: Number of clicks in treatment
        impressions_treatment: Number of impressions in treatment
        clicks_control: Number of clicks in control
        impressions_control: Number of impressions in control
        alternative: "two-sided", "larger", or "smaller"
    
    Returns:
        Tuple of (z_statistic, p_value)
    """
    count = [clicks_treatment, clicks_control]
    nobs = [impressions_treatment, impressions_control]
    
    z_stat, p_value = proportions_ztest(count, nobs, alternative=alternative)
    
    return z_stat, p_value


def t_test_means(
    treatment_values: np.ndarray,
    control_values: np.ndarray,
    alternative: str = "two-sided"
) -> Tuple[float, float]:
    """
    Perform t-test for means (e.g., session duration).
    
    Args:
        treatment_values: Array of values from treatment group
        control_values: Array of values from control group
        alternative: "two-sided", "larger", or "smaller"
    
    Returns:
        Tuple of (t_statistic, p_value)
    """
    t_stat, p_value, _ = ttest_ind(
        treatment_values,
        control_values,
        alternative=alternative
    )
    
    return t_stat, p_value


def bootstrap_ci(
    treatment_values: np.ndarray,
    control_values: np.ndarray,
    n_bootstrap: int = 10000,
    confidence_level: float = 0.95,
    statistic: str = "mean"
) -> Tuple[float, float, float]:
    """
    Compute bootstrap confidence interval for difference in means.
    
    Args:
        treatment_values: Array of values from treatment group
        control_values: Array of values from control group
        n_bootstrap: Number of bootstrap samples
        confidence_level: Confidence level (default: 0.95)
        statistic: Statistic to compute ("mean", "median")
    
    Returns:
        Tuple of (difference, lower_ci, upper_ci)
    """
    if statistic == "mean":
        stat_func = np.mean
    elif statistic == "median":
        stat_func = np.median
    else:
        stat_func = np.mean
    
    # Compute observed difference
    observed_diff = stat_func(treatment_values) - stat_func(control_values)
    
    # Bootstrap sampling
    bootstrap_diffs = []
    n_treatment = len(treatment_values)
    n_control = len(control_values)
    
    for _ in range(n_bootstrap):
        # Resample with replacement
        treatment_sample = np.random.choice(treatment_values, size=n_treatment, replace=True)
        control_sample = np.random.choice(control_values, size=n_control, replace=True)
        
        diff = stat_func(treatment_sample) - stat_func(control_sample)
        bootstrap_diffs.append(diff)
    
    # Compute confidence interval
    alpha = 1 - confidence_level
    lower_percentile = (alpha / 2) * 100
    upper_percentile = (1 - alpha / 2) * 100
    
    lower_ci = np.percentile(bootstrap_diffs, lower_percentile)
    upper_ci = np.percentile(bootstrap_diffs, upper_percentile)
    
    return observed_diff, lower_ci, upper_ci


def test_hypothesis(
    df: pd.DataFrame,
    metric_type: str = "ctr",
    alternative: str = "two-sided"
) -> Dict[str, float]:
    """
    Perform hypothesis test based on metric type.
    
    Args:
        df: DataFrame with experiment data
        metric_type: Type of metric ("ctr", "conversion_rate", "session_duration")
        alternative: "two-sided", "larger", or "smaller"
    
    Returns:
        Dictionary with test results (statistic, p_value, etc.)
    """
    results = {}
    
    if metric_type in ["ctr", "conversion_rate"]:
        # Z-test for proportions
        if metric_type == "ctr":
            treatment_data = df[df["variant"] == "treatment"]
            control_data = df[df["variant"] == "control"]
            
            clicks_t = (treatment_data["event_type"] == "click").sum()
            impressions_t = (treatment_data["event_type"] == "view").sum()
            clicks_c = (control_data["event_type"] == "click").sum()
            impressions_c = (control_data["event_type"] == "view").sum()
            
            z_stat, p_value = z_test_proportion(
                clicks_t, impressions_t, clicks_c, impressions_c, alternative
            )
            results["test_type"] = "z_test"
            results["statistic"] = z_stat
            results["p_value"] = p_value
            
        elif metric_type == "conversion_rate":
            treatment_data = df[df["variant"] == "treatment"]
            control_data = df[df["variant"] == "control"]
            
            users_t = treatment_data["user_id"].nunique()
            purchases_t = (treatment_data["event_type"] == "purchase").sum()
            users_c = control_data["user_id"].nunique()
            purchases_c = (control_data["event_type"] == "purchase").sum()
            
            z_stat, p_value = z_test_proportion(
                purchases_t, users_t, purchases_c, users_c, alternative
            )
            results["test_type"] = "z_test"
            results["statistic"] = z_stat
            results["p_value"] = p_value
    
    elif metric_type == "session_duration":
        # t-test for means
        treatment_values = df[df["variant"] == "treatment"]["session_duration"].values
        control_values = df[df["variant"] == "control"]["session_duration"].values
        
        t_stat, p_value = t_test_means(treatment_values, control_values, alternative)
        results["test_type"] = "t_test"
        results["statistic"] = t_stat
        results["p_value"] = p_value
    
    return results


def compute_confidence_interval_proportion(
    clicks: int,
    impressions: int,
    confidence_level: float = 0.95
) -> Tuple[float, float, float]:
    """
    Compute confidence interval for proportion using normal approximation.
    
    Args:
        clicks: Number of successes
        impressions: Number of trials
        confidence_level: Confidence level (default: 0.95)
    
    Returns:
        Tuple of (proportion, lower_ci, upper_ci)
    """
    if impressions == 0:
        return 0.0, 0.0, 0.0
    
    p = clicks / impressions
    z = stats.norm.ppf((1 + confidence_level) / 2)
    
    se = np.sqrt(p * (1 - p) / impressions)
    margin = z * se
    
    lower_ci = max(0, p - margin)
    upper_ci = min(1, p + margin)
    
    return p, lower_ci, upper_ci


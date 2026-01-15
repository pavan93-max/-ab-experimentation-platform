"""
Quick script to generate synthetic data for the A/B testing platform.
Run this from the project root: python generate_data.py
"""

from src.generate_data import generate_synthetic_data
import pandas as pd
from pathlib import Path

# Create data directory if it doesn't exist
Path("data").mkdir(exist_ok=True)

# Generate data
print("Generating synthetic experiment data...")
df = generate_synthetic_data(n_users=10000, days=14, treatment_effect=0.1)

# Save to CSV
df.to_csv("data/raw_events.csv", index=False)
print(f"Generated {len(df)} events for {df['user_id'].nunique()} users")
print(f"Saved to data/raw_events.csv")

# Create users summary
users_df = (
    df.groupby("user_id")
    .agg({
        "variant": "first",
        "timestamp": ["min", "max"]
    })
    .reset_index()
)
users_df.columns = ["user_id", "variant", "first_seen", "last_seen"]
users_df.to_csv("data/users.csv", index=False)
print(f"Saved user summary to data/users.csv")


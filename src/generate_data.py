"""
Generate synthetic user-event dataset for A/B testing.

Creates realistic experiment data with:
- user_id, timestamp, variant, event_type, session_duration
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.assignment import assign_variant


def generate_synthetic_data(
    n_users: int = 10000,
    days: int = 14,
    treatment_effect: float = 0.1,
    seed: int = 42
) -> pd.DataFrame:
    """
    Generate synthetic experiment data.
    
    Args:
        n_users: Number of unique users
        days: Number of days in experiment
        treatment_effect: Relative lift in CTR for treatment (e.g., 0.1 = 10% lift)
        seed: Random seed for reproducibility
    
    Returns:
        DataFrame with experiment events
    """
    np.random.seed(seed)
    
    # Generate user IDs
    user_ids = [f"user_{i:06d}" for i in range(1, n_users + 1)]
    
    # Assign variants deterministically
    user_variants = {user_id: assign_variant(user_id) for user_id in user_ids}
    
    # Generate events
    events = []
    start_date = datetime(2024, 1, 1)
    
    for day in range(days):
        current_date = start_date + timedelta(days=day)
        
        # Each user has some probability of being active each day
        active_users = np.random.choice(
            user_ids,
            size=int(n_users * np.random.uniform(0.3, 0.7)),
            replace=False
        )
        
        for user_id in active_users:
            variant = user_variants[user_id]
            
            # Base CTR for control
            base_ctr = 0.05
            
            # Treatment has higher CTR
            if variant == "treatment":
                ctr = base_ctr * (1 + treatment_effect)
            else:
                ctr = base_ctr
            
            # Generate session
            session_duration = np.random.exponential(120)  # Mean 2 minutes
            
            # Generate view event
            events.append({
                "user_id": user_id,
                "timestamp": current_date + timedelta(
                    seconds=np.random.randint(0, 86400)
                ),
                "variant": variant,
                "event_type": "view",
                "session_duration": session_duration
            })
            
            # Generate click with probability = CTR
            if np.random.random() < ctr:
                events.append({
                    "user_id": user_id,
                    "timestamp": current_date + timedelta(
                        seconds=np.random.randint(0, 86400)
                    ),
                    "variant": variant,
                    "event_type": "click",
                    "session_duration": session_duration
                })
                
                # Some clicks lead to purchases (conversion)
                if np.random.random() < 0.15:  # 15% conversion rate
                    events.append({
                        "user_id": user_id,
                        "timestamp": current_date + timedelta(
                            seconds=np.random.randint(0, 86400)
                        ),
                        "variant": variant,
                        "event_type": "purchase",
                        "session_duration": session_duration
                    })
            
            # Small chance of error events
            if np.random.random() < 0.01:  # 1% error rate
                events.append({
                    "user_id": user_id,
                    "timestamp": current_date + timedelta(
                        seconds=np.random.randint(0, 86400)
                    ),
                    "variant": variant,
                    "event_type": "error",
                    "session_duration": session_duration
                })
    
    df = pd.DataFrame(events)
    df = df.sort_values("timestamp").reset_index(drop=True)
    
    return df


if __name__ == "__main__":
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


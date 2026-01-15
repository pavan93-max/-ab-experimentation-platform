"""
Deterministic user assignment module.

Ensures users always see the same variant using hash-based assignment.
This prevents Sample Ratio Mismatch (SRM) and ensures reproducibility.
"""

import hashlib
from typing import Literal


def assign_variant(user_id: str, split: float = 0.5) -> Literal["control", "treatment"]:
    """
    Assign a user to control or treatment variant deterministically.
    
    Args:
        user_id: Unique identifier for the user
        split: Proportion of users in treatment (default: 0.5 for 50/50 split)
    
    Returns:
        "control" or "treatment"
    
    Example:
        >>> assign_variant("user_123", split=0.5)
        'treatment'
        >>> assign_variant("user_123", split=0.5)  # Same user, same result
        'treatment'
    """
    # Create deterministic hash from user_id
    hash_val = int(hashlib.md5(str(user_id).encode()).hexdigest(), 16)
    
    # Assign based on hash modulo 100
    threshold = int(split * 100)
    return "treatment" if (hash_val % 100) < threshold else "control"


def assign_variants_batch(user_ids: list) -> dict:
    """
    Assign multiple users to variants in batch.
    
    Args:
        user_ids: List of user identifiers
    
    Returns:
        Dictionary mapping user_id -> variant
    """
    return {user_id: assign_variant(user_id) for user_id in user_ids}


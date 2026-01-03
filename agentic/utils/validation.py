"""Validation utilities"""

import re
from typing import Any


def validate_agent_name(name: str) -> bool:
    """
    Validate agent name format
    
    Rules:
    - Alphanumeric and underscores only
    - No spaces
    - Must start with letter
    - Length between 1 and 50 characters
    """
    if not name:
        return False
    
    pattern = r'^[a-zA-Z][a-zA-Z0-9_]{0,49}$'
    return bool(re.match(pattern, name))


def validate_model_string(model: str) -> bool:
    """Validate model string format"""
    if not model:
        return False
    
    # Can be "model_name" or "provider/model_name"
    parts = model.split("/")
    return len(parts) in [1, 2] and all(part.strip() for part in parts)

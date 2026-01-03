"""Environment variable utilities"""

import os
from typing import Optional
from dotenv import load_dotenv


def load_env(env_file: str = ".env"):
    """Load environment variables from file"""
    load_dotenv(env_file)


def get_env(key: str, default: Optional[str] = None, required: bool = False) -> Optional[str]:
    """
    Get environment variable with validation
    
    Args:
        key: Environment variable name
        default: Default value if not found
        required: Raise error if not found and no default
        
    Returns:
        str: Environment variable value
        
    Raises:
        ValueError: If required and not found
    """
    value = os.getenv(key, default)
    
    if required and value is None:
        raise ValueError(f"Required environment variable not set: {key}")
    
    return value

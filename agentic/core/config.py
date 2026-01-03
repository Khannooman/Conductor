"""
Configuration classes
"""

from typing import Optional, Literal
from dataclasses import dataclass

@dataclass
class RuntimeConfig:
    """Runtime configuration for agent execution"""

    debug: bool = False
    max_turns: int = 10
    stream: bool = False
    timeout: Optional[int] = None

     # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_to_file: bool = False
    log_file_path: Optional[str] = None

@dataclass
class LLMConfig:
    """Configuration for LLM providers"""
    
    provider: str
    model: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    api_version: Optional[str] = None
    
    # Model parameters
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    top_p: Optional[float] = None
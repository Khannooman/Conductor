"""
Guardrails safety and validation layer for agents
"""

from typing import Any, Dict, List, Callable, Optional
from dataclasses import dataclass
from abc import ABC, abstractclassmethod

from agentic.exceptions import GuardrailViolation

class Guardrail(ABC):
    """
    Base class for guardrails
    Guardrails can be agents themselves (for complex checks) or simple functions
    Examples:
        Simple function guardrail:
        >>> def check_length(messages: List) -> bool:
        ...     return len(messages[-1]["content"]) < 1000
        >>> 
        >>> length_guard = Guardrail.from_function(check_length, "Input too long")
        
        Agent-based guardrail (complex checks):
        >>> pii_detector = Agent(
        ...     name="pii_detector",
        ...     instructions="Detect PII in the input. Return 'PASS' or 'FAIL: reason'",
        ...     llm=LLMManager(model="gpt-4o-mini")
        ... )
        >>> pii_guard = Guardrail.from_agent(pii_detector)
    """

    @abstractclassmethod
    def check(self, context: Dict[str, Any], data: Any) -> None:
        """
        Check if data passes the guardrail
        
        Args:
            context: Execution context
            data: Data to check (messages for input, output for output guardrails)
            
        Returns:
            bool: True if check passes
            
        Raises:
            GuardrailViolation: If check fails
        """
        pass

    @property
    @abstractclassmethod
    def name(self) -> str:
        """Guardrail name"""
        pass


@dataclass
class FunctionalGuardrail(Guardrail):
    """
    Guardrail based on a simple function
    
    Examples:
        >>> def no_pii(context, data):
        ...     if detect_pii(data):
        ...         raise GuardrailViolation("PII detected")
        ...     return True
        >>> 
        >>> guard = FunctionGuardrail(
        ...     check_func=no_pii,
        ...     guardrail_name="pii_check"
        ... )
    """

    check_func: Callable[[Dict[str, Any], Any], bool]
    guardrail_name: str
    error_message: Optional[str] = None

    def check(self, context: Dict[str, Any], data: Any) -> None:
        """Execute function check"""
        try:
            result = self.check_func(context, data)
            if not result:
                raise GuardrailViolation(self.error_message or f"Guardrail '{self.guardrail_name}' failed")
            return True
        
        except GuardrailViolation:
            raise

        except Exception as e:
            raise GuardrailViolation(f"Guardrail '{self.guardrail_name}' error: {e}") from e
        
    @property
    def name(self) -> str:
        """Guardrail name"""
        return self.guardrail_name
    

@dataclass
class AgentGuardrail(Guardrail):
    """
    Guardrail based on an agent
    
    The agent receives the data and returns PASS/FAIL
    Useful for complex checks that need LLM reasoning
    
    Examples:
        >>> checker_agent = Agent(
        ...     name="content_policy_checker",
        ...     instructions="Check if content violates policy. Return 'PASS' or 'FAIL: reason'",
        ...     response_schema="PolicyCheckResponse",
        ...     llm=OpenAI(model="gpt-4o-mini")
        ... )
        >>> 
        >>> policy_guard = AgentGuardrail(
        ...     agent=checker_agent,
        ...     guardrail_name="content_policy"
        ... )
    """
    pass


    

        
        



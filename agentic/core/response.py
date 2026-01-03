"""
Response objects for agent execution
"""

from typing import Any, Dict, Optional, List
from dataclasses import dataclass

@dataclass
class Response:
    """
    Response from agent execution

    Attributes:
        messages: List of conversation messages
        agent: Name of the final agent that produced the response
        context_variables: Updated context variables after execution
        structured_outputs: Dictionary mapping agent names to their structured outputs
    """

    messages: List[Dict[str, Any]]
    agent: str
    context_variables: Dict[str, Any]
    structured_outputs: Dict[str, Any]

    def get_last_message(self) -> Optional[Dict[str, Any]]:
        """Get the last message in the conversation"""
        return self.messages[-1] if self.messages else None
    
    def get_agent_output(self, agent_name: str) -> Optional[Any]:
        """Get structured output from a specific agent"""
        return self.structured_outputs.get(agent_name)
    
    def __repr__(self) -> str:
        return (
            f"Response(agent='{self.agent}', "
            f"messages={len(self.messages)}, "
            f"outputs={list(self.structured_outputs.keys())})"
        )

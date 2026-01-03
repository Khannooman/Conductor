"""
Node abstractions for custom execution flow in agents.
"""

from typing import Any, Dict, Optional, Callable, TypedDict
from dataclasses import dataclass, field
from enum import Enum

from agentic.exceptions import ValidationError


class NodeType(Enum):
    """Types of nodes that can be added to an agent's execution flow"""
    LLM = "llm"  # Standard LLM call
    TOOL = "tool"  # Tool execution
    HUMAN = "human"  # Human-in-the-loop
    CUSTOM = "custom"  # Custom function
    CONDITIONAL = "conditional"  # Conditional routing
    PARALLEL = "parallel"  # Parallel execution


@dataclass
class Node:
    """
    Custom execution node that can be added to agent's workflow
    
    A node represents a single step in the agent's execution flow.
    It can be a custom function, a conditional router, or any other
    processing step.
    
    Examples:
        >>> def validate_output(state):
        ...     if len(state['messages'][-1]) > 100:
        ...         return state
        ...     raise ValueError("Output too short")
        
        >>> validation_node = Node(
        ...     name="validator",
        ...     func=validate_output,
        ...     node_type=NodeType.CUSTOM
        ... )
        
        >>> def route_by_priority(state):
        ...     if state.get('priority') == 'high':
        ...         return 'priority_handler'
        ...     return 'normal_handler'
        
        >>> router_node = Node(
        ...     name="priority_router",
        ...     func=route_by_priority,
        ...     node_type=NodeType.CONDITIONAL
        ... )
    """
    name: str
    func: Callable[[Dict[str, Any]], Any]
    node_type: NodeType = NodeType.CUSTOM
    description: Optional[str] = None
    
    # Conditional routing (for CONDITIONAL nodes)
    next_nodes: Optional[Dict[str, str]] = None  # {condition: next_node_name}
    default_next: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate node configuration"""
        if not self.name:
            raise ValidationError("Node name cannot be empty")
        
        if not isinstance(self.name, str):
            raise ValidationError("Node name must be a string")
            
        if not callable(self.func):
            raise ValidationError(f"Node '{self.name}' func must be callable")
        
        # Validate node type
        if not isinstance(self.node_type, NodeType):
            raise ValidationError(f"Node '{self.name}' node_type must be a NodeType enum")
    
    def execute(self, state: TypedDict[str, Any]) -> TypedDict[str, Any]:
        """
        Execute the node function
        
        Args:
            state: Current execution state
            
        Returns:
            Result of node execution (usually modified state or routing decision)
        """
        try:
            return self.func(state)
        except Exception as e:
            raise RuntimeError(f"Error executing node '{self.name}': {e}") from e
    
    def __call__(self, state: TypedDict[str, Any]) -> TypedDict[str, Any]:
        """Make node callable directly"""
        return self.execute(state)
    
    def __repr__(self) -> str:
        return f"Node(name='{self.name}', type={self.node_type.value})"
    
    def __str__(self) -> str:
        return f"Node({self.name})"


# Convenience aliases for backward compatibility
CustomNode = Node  # Alias for the old name

"""
Agent State Management
"""

from typing import TypedDict, Annotated, List, Dict, Any, Optional, Sequence
from operator import add
from datetime import datetime

from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, BaseMessage


def merge_dicts(left: Dict[str, Any], right: Dict[str, Any]) -> Dict[str, Any]:
    """Merge two dictionaries, with right taking precedence"""
    return {**left, **right}


def append_unique(left: List[str], right: List[str]) -> List[str]:
    """Append items to list, avoiding duplicates"""
    result = left.copy()
    for item in right:
        if item not in result:
            result.append(item)
    return result


# Shared State (Global)

class AgentState(TypedDict, total=False):
    """
    Shared state for the entire agent workflow
    
    This is the single source of truth that all agents/nodes can access.
    Based on LangGraph best practices for multi-agent systems.
    
    Key Design Principles:
    1. Minimal - Only essential information
    2. Explicit - Clear types and purpose
    3. Reducers - Controlled updates via operators
    4. Persistence - Can be checkpointed
    
    Fields:
        messages: Conversation history (auto-merged with add_messages)
        context_variables: Shared context across agents (merged)
        
        # Session tracking
        session_id: Unique session identifier
        user_id: User identifier
        thread_id: Conversation thread identifier
        
        # Agent orchestration
        current_agent: Name of currently executing agent
        next_agent: Name of next agent to execute
        agent_history: List of agents that have executed
        
        # Execution control
        turn_count: Number of turns taken
        max_turns: Maximum allowed turns
        is_complete: Whether workflow is complete
        
        # Outputs and results
        agent_outputs: Structured outputs per agent
        final_output: Final result of the workflow
        
        # HITL (Human-in-the-Loop)
        requires_human_approval: Whether human approval is needed
        human_approved: Whether human has approved
        human_feedback: Feedback from human
        pending_approval: Details of pending approval
        
        # Error handling
        errors: List of errors encountered
        last_error: Most recent error
        
        # Metadata
        metadata: Additional metadata
        created_at: Timestamp of creation
        updated_at: Timestamp of last update
    """
    
    # Core State
    # Messages with auto-merge reducer
    messages: Annotated[Sequence[BaseMessage], add_messages]
    
    # Context variables with merge reducer
    context_variables: Annotated[Dict[str, Any], merge_dicts]
    
    # Session Tracking
    session_id: str
    user_id: Optional[str]
    thread_id: Optional[str]
    
    # Agent Orchestration
    current_agent: str
    next_agent: Optional[str]
    agent_history: Annotated[List[str], append_unique]
    
    # Execution Control
    turn_count: int
    max_turns: int
    is_complete: bool
    
    # Outputs
    agent_outputs: Annotated[Dict[str, Any], merge_dicts]
    final_output: Optional[Any]
    
    # HITL
    requires_human_approval: bool
    human_approved: Optional[bool]
    human_feedback: Optional[str]
    pending_approval: Optional[Dict[str, Any]]
    
    # Error Handling
    errors: Annotated[List[Dict[str, Any]], add]
    last_error: Optional[str]
    
    # Metadata
    metadata: Annotated[Dict[str, Any], merge_dicts]
    created_at: Optional[str]
    updated_at: Optional[str]


# Agent Private State (Subgraph)
class AgentPrivateState(TypedDict, total=False):
    """
    Private state for individual agent subgraphs
    
    This state is isolated to each agent's execution and not visible
    to other agents. It inherits key fields from the shared state but
    adds agent-specific fields.
    
    Use this for:
    - Agent-specific scratchpad/working memory
    - Tool execution results
    - Iteration tracking
    - Temporary computations
    
    Fields:
        # Inherited from shared state
        messages: Conversation messages
        context_variables: Shared context
        session_id: Session identifier
        
        # Agent-specific
        scratchpad: Agent's working memory
        tool_results: Results from tool executions
        tool_calls: Tool calls made by agent
        iteration: Current iteration number
        max_iterations: Maximum iterations allowed
        memory_context: Retrieved memory context
        structured_output: Structured output from agent
        intermediate_steps: Step-by-step execution trace
    """
    
    # Inherited from Shared State
    messages: Annotated[Sequence[BaseMessage], add_messages]
    context_variables: Annotated[Dict[str, Any], merge_dicts]
    session_id: str
    
    # Agent-Specific
    scratchpad: Annotated[List[str], add]
    tool_results: Annotated[Dict[str, Any], merge_dicts]
    tool_calls: Annotated[List[Dict[str, Any]], add]
    iteration: int
    max_iterations: int
    memory_context: Dict[str, Any]
    structured_output: Optional[Any]
    intermediate_steps: Annotated[List[Dict[str, Any]], add]


# Initialize State
def create_initial_state(
    session_id: str,
    user_id: Optional[str] = None,
    max_turns: int = 10,
    context_variables: Optional[Dict[str, Any]] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> AgentState:
    """
    Create initial agent state with defaults
    
    Args:
        session_id: Unique session identifier
        user_id: Optional user identifier
        max_turns: Maximum number of turns allowed
        context_variables: Initial context variables
        metadata: Additional metadata
        
    Returns:
        Initialized AgentState
    """
    now = datetime.utcnow().isoformat()
    
    return AgentState(
        messages=[],
        context_variables=context_variables or {},
        session_id=session_id,
        user_id=user_id,
        thread_id=None,
        current_agent="",
        next_agent=None,
        agent_history=[],
        turn_count=0,
        max_turns=max_turns,
        is_complete=False,
        agent_outputs={},
        final_output=None,
        requires_human_approval=False,
        human_approved=None,
        human_feedback=None,
        pending_approval=None,
        errors=[],
        last_error=None,
        metadata=metadata or {},
        created_at=now,
        updated_at=now
    )


def create_agent_private_state(
    session_id: str,
    max_iterations: int = 10
) -> AgentPrivateState:
    """
    Create initial private state for an agent
    
    Args:
        session_id: Session identifier
        max_iterations: Maximum iterations for agent
        
    Returns:
        Initialized AgentPrivateState
    """
    return AgentPrivateState(
        messages=[],
        context_variables={},
        session_id=session_id,
        scratchpad=[],
        tool_results={},
        tool_calls=[],
        iteration=0,
        max_iterations=max_iterations,
        memory_context={},
        structured_output=None,
        intermediate_steps=[]
    )


# ============ Legacy Aliases ============

# For backward compatibility
SharedState = AgentState

def create_shared_state() -> type[AgentState]:
    """Factory function to create AgentState class (legacy)"""
    return AgentState


def create_agent_state() -> type[AgentPrivateState]:
    """Factory function to create AgentPrivateState class (legacy)"""
    return AgentPrivateState



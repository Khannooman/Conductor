"""
Core Agent class - Main abstraction for building agents with custom nodes and HITL support.
"""

from typing import Any, Dict, List, Optional, Union, Callable
from dataclasses import dataclass, field
from pydantic import BaseModel

from agentic.exceptions import AgentError, ValidationError
from agentic.llm.base import BaseLLMManager
from agentic.core.node import Node, NodeType
from agentic.core.hitl import HITLConfig
from agentic.core.tools import Tool
from agentic.core.guardrails import Guardrail
from agentic.core.mcp import MCPServer

from agentic.execution.runner import run


@dataclass
class Agent:
    """
    Core Agent abstraction - Simple API that compiles to LangGraph
    
    Supports:
    - Custom execution nodes
    - Human-in-the-loop (HITL)
    - Flexible routing and conditional logic
    - Tool integration
    - Multi-agent handoffs
    - Guardrails and validation

    Examples:
        Basic agent:
        >>> agent = Agent(
        ...     name="helper",
        ...     instructions="You are a helpful assistant",
        ...     llm=llm_manager
        ... )
        
        Agent with tools and handoffs:
        >>> agent = Agent(
        ...     name="researcher",
        ...     instructions=lambda ctx: f"Research {ctx['domain']}",
        ...     tools=[search_tool, scrape_tool],
        ...     handoffs=["analyzer", "writer"],
        ...     llm=llm_manager
        ... )
        
        Agent with custom nodes:
        >>> agent = Agent(
        ...     name="processor",
        ...     instructions="Process data",
        ...     custom_nodes=[validation_node, transform_node],
        ...     llm=llm_manager
        ... )
        
        Agent with HITL:
        >>> agent = Agent(
        ...     name="email_sender",
        ...     instructions="Draft and send emails",
        ...     tools=[send_email_tool],
        ...     hitl_config=HITLConfig(
        ...         enabled=True,
        ...         approval_required=["send_email"]
        ...     ),
        ...     llm=llm_manager
        ... )
    """

    # REQUIRED FIELDS (Only 3)
    name: str
    instructions: Union[str, Callable[[Dict[str, Any]], str]]
    llm: Optional[BaseLLMManager] = None
    
    # OPTIONAL FIELDS (All have defaults)
    
    # Tools & Handoffs
    tools: List[Union[Tool, Callable]] = field(default_factory=list)
    handoffs: List[Union[str, 'Agent']] = field(default_factory=list)
    handoff_descriptions: Optional[Dict[str, str]] = field(default=None)

    # Custom Execution Flow
    custom_nodes: List[Node] = field(default_factory=list)
    execution_order: Optional[List[str]] = field(default=None)
    router: Optional[Callable[[Dict[str, Any]], str]] = field(default=None)
    conditional_edges: Optional[Dict[str, Callable[[Dict[str, Any]], str]]] = field(default=None)

    # Human-in-the-Loop
    hitl_config: Optional[HITLConfig] = field(default=None)

    # State Management
    context_variables: Dict[str, Any] = field(default_factory=dict)
    required_context: List[str] = field(default_factory=list)
    
    # Output Configuration
    output_schema: Optional[Union[BaseModel, type[BaseModel]]] = field(default=None)
    return_intermediate_steps: bool = field(default=False)

    # Guardrails
    input_guardrails: List[Guardrail] = field(default_factory=list)
    output_guardrails: List[Guardrail] = field(default_factory=list)

    # MCP Integration
    mcp_servers: List[MCPServer] = field(default_factory=list)

    # Advanced Configuration
    max_iterations: int = field(default=10)
    parallel_tool_calls: bool = field(default=False)
    
    # Callbacks
    on_start: Optional[Callable[[Dict[str, Any]], None]] = field(default=None)
    on_end: Optional[Callable[[Dict[str, Any]], None]] = field(default=None)
    on_error: Optional[Callable[[Exception, Dict[str, Any]], None]] = field(default=None)
    
    # Internal state (not set by user)
    _validated: bool = field(default=False, init=False, repr=False)
    _compiled_graph: Optional[Any] = field(default=None, init=False, repr=False)

    def __post_init__(self):
        """Validate agent configuration after initialization"""
        self._validate()
        self._validated = True

    def _validate(self):
        """Validate agent configuration"""
        # Validate name
        if not self.name or not isinstance(self.name, str):
            raise ValidationError("Agent name must be a non-empty string")
        
        if not self.name.replace('_', '').replace('-', '').isalnum():
            raise ValidationError(
                f"Agent name '{self.name}' must be alphanumeric (underscores and hyphens allowed)"
            )

        # Validate instructions
        if not self.instructions:
            raise ValidationError(f"Agent '{self.name}' must have instructions")
        
        if not isinstance(self.instructions, (str, Callable)):
            raise ValidationError(
                f"Agent '{self.name}' instructions must be a string or callable"
            )

        # Validate LLM (warning only, can be set later)
        if self.llm is None:
            import warnings
            warnings.warn(
                f"Agent '{self.name}' has no LLM configured. "
                "Set it before execution or provide a default LLM to the runner."
            )

        # Validate custom nodes
        for node in self.custom_nodes:
            if not isinstance(node, Node):
                raise ValidationError(
                    f"Agent '{self.name}' custom_nodes must be Node instances"
                )

        # Validate execution order
        if self.execution_order:
            node_names = {node.name for node in self.custom_nodes}
            for node_name in self.execution_order:
                if node_name not in node_names and node_name not in ['llm', 'tools', 'human']:
                    raise ValidationError(
                        f"Agent '{self.name}' execution_order references unknown node: {node_name}"
                    )

        # Validate HITL config
        if self.hitl_config and not isinstance(self.hitl_config, HITLConfig):
            raise ValidationError(
                f"Agent '{self.name}' hitl_config must be a HITLConfig instance"
            )

        # Validate handoff descriptions
        if self.handoff_descriptions:
            handoff_names = {h if isinstance(h, str) else h.name for h in self.handoffs}
            for agent_name in self.handoff_descriptions.keys():
                if agent_name not in handoff_names:
                    raise ValidationError(
                        f"Agent '{self.name}' handoff_descriptions references unknown agent: {agent_name}"
                    )
                    
    def run(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """
        Synchronous wrapper to run the agent workflow
        
        Args:
            prompt: Input prompt string
            **kwargs: Additional runner arguments
            
        Returns:
            Final state dictionary
        """
        import asyncio
        return asyncio.run(run(self, prompt, **kwargs))

    def get_instructions(self, context: Dict[str, Any]) -> str:
        """
        Get instructions for the agent (supports dynamic instructions)
        
        Args:
            context: Current execution context
            
        Returns:
            Instruction string
        """
        if callable(self.instructions):
            return self.instructions(context)
        return self.instructions

    def add_custom_node(
        self,
        name: str,
        func: Callable[[Dict[str, Any]], Dict[str, Any]],
        node_type: NodeType = NodeType.CUSTOM,
        **kwargs
    ) -> 'Agent':
        """
        Add a custom execution node to the agent
        
        Args:
            name: Node name
            func: Node function
            node_type: Type of node
            **kwargs: Additional node configuration
            
        Returns:
            Self for chaining
        """
        node = Node(name=name, func=func, node_type=node_type, **kwargs)
        self.custom_nodes.append(node)
        return self

    def add_hitl(
        self,
        approval_required: Optional[List[str]] = None,
        always_review: bool = False,
        **kwargs
    ) -> 'Agent':
        """
        Enable human-in-the-loop for this agent
        
        Args:
            approval_required: List of tool names requiring approval
            always_review: If True, review every response
            **kwargs: Additional HITL configuration
            
        Returns:
            Self for chaining
        """
        self.hitl_config = HITLConfig(
            enabled=True,
            approval_required=approval_required or [],
            always_review=always_review,
            **kwargs
        )
        return self

    def add_tool(self, tool: Callable) -> 'Agent':
        """Add a tool to the agent"""
        self.tools.append(tool)
        return self

    def add_handoff(self, agent: Union[str, 'Agent'], description: Optional[str] = None) -> 'Agent':
        """
        Add a handoff to another agent
        
        Args:
            agent: Agent name or Agent instance
            description: Optional description of when to handoff
            
        Returns:
            Self for chaining
        """
        self.handoffs.append(agent)
        
        if description:
            if self.handoff_descriptions is None:
                self.handoff_descriptions = {}
            agent_name = agent if isinstance(agent, str) else agent.name
            self.handoff_descriptions[agent_name] = description
            
        return self

    def set_router(self, router: Callable[[Dict[str, Any]], str]) -> 'Agent':
        """
        Set a custom routing function
        
        Args:
            router: Function that takes state and returns next node name
            
        Returns:
            Self for chaining
        """
        self.router = router
        return self

    def requires_human_approval(self, tool_name: str) -> bool:
        """Check if a tool requires human approval"""
        if not self.hitl_config or not self.hitl_config.enabled:
            return False
        return tool_name in self.hitl_config.approval_required

    def __repr__(self) -> str:
        tools_count = len(self.tools)
        handoffs_count = len(self.handoffs)
        nodes_count = len(self.custom_nodes)
        hitl_status = "enabled" if self.hitl_config and self.hitl_config.enabled else "disabled"
        
        return (
            f"Agent(name='{self.name}', "
            f"tools={tools_count}, "
            f"handoffs={handoffs_count}, "
            f"custom_nodes={nodes_count}, "
            f"hitl={hitl_status})"
        )

    def __str__(self) -> str:
        return f"Agent({self.name})"


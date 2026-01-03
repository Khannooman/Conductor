# Core Module Structure

## Overview

The core module now uses **proper type classes** instead of basic datatypes. All components are properly separated into their own files for better organization and maintainability.

## File Structure

```
agentic/core/
├── __init__.py          # Module exports
├── agent.py             # Agent class (uses all other types)
├── node.py              # Node and NodeType
├── hitl.py              # HITLConfig and HITLRequest
├── tools.py             # Tool class and @tool decorator
├── guardrails.py        # Guardrail, FunctionalGuardrail, AgentGuardrail
├── mcp.py               # MCPServer
├── state.py             # SharedState, AgentPrivateState
├── response.py          # Response
└── config.py            # RuntimeConfig, LLMConfig
```

## Type Relationships

### Agent Class Uses:

```python
from agentic.core.node import Node, NodeType
from agentic.core.hitl import HITLConfig
from agentic.core.tools import Tool
from agentic.core.guardrails import Guardrail
from agentic.core.mcp import MCPServer
```

### Field Types:

```python
@dataclass
class Agent:
    # Tools
    tools: List[Union[Tool, Callable]]  # Tool objects or callables
    
    # Custom nodes
    custom_nodes: List[Node]  # Node objects
    
    # HITL
    hitl_config: Optional[HITLConfig]  # HITLConfig object
    
    # Guardrails
    input_guardrails: List[Guardrail]  # Guardrail objects
    output_guardrails: List[Guardrail]
    
    # MCP
    mcp_servers: List[MCPServer]  # MCPServer objects
```

## Usage Examples

### 1. Using Node (not dict or basic types)

```python
from agentic.core import Agent, Node, NodeType

# Create a custom node
validation_node = Node(
    name="validator",
    func=lambda state: validate(state),
    node_type=NodeType.CUSTOM,
    description="Validates input"
)

# Add to agent
agent = Agent(
    name="my_agent",
    instructions="...",
    custom_nodes=[validation_node]  # List[Node]
)
```

### 2. Using Tool (not just Callable)

```python
from agentic.core import Agent, Tool, tool

# Method 1: Using @tool decorator
@tool
def search(query: str) -> str:
    """Search the web"""
    return f"Results for {query}"

# Method 2: Creating Tool object
search_tool = Tool(
    name="search",
    description="Search the web",
    func=lambda q: f"Results for {q}"
)

# Add to agent (both work)
agent = Agent(
    name="my_agent",
    instructions="...",
    tools=[search, search_tool]  # List[Union[Tool, Callable]]
)
```

### 3. Using HITLConfig (not dict)

```python
from agentic.core import Agent, HITLConfig

# Create HITL config
hitl = HITLConfig(
    enabled=True,
    approval_required=["send_email", "delete_file"],
    timeout=300,
    fallback="error"
)

# Add to agent
agent = Agent(
    name="my_agent",
    instructions="...",
    hitl_config=hitl  # HITLConfig object
)
```

### 4. Using Guardrails (not basic functions)

```python
from agentic.core import Agent, FunctionalGuardrail

# Create guardrail
def check_pii(context, data):
    # Check logic
    return True

pii_guard = FunctionalGuardrail(
    check_func=check_pii,
    guardrail_name="pii_check",
    error_message="PII detected"
)

# Add to agent
agent = Agent(
    name="my_agent",
    instructions="...",
    input_guardrails=[pii_guard]  # List[Guardrail]
)
```

### 5. Using MCPServer (not dict)

```python
from agentic.core import Agent, MCPServer

# Create MCP server
fs_server = MCPServer.from_package(
    "@modelcontextprotocol/server-filesystem"
)

# Add to agent
agent = Agent(
    name="my_agent",
    instructions="...",
    mcp_servers=[fs_server]  # List[MCPServer]
)
```

## Benefits of Proper Types

### 1. **Type Safety**
- IDE autocomplete works properly
- Type checkers (mypy) can validate code
- Catch errors at development time

### 2. **Better Documentation**
- Clear what each field expects
- Self-documenting code
- Easier to understand API

### 3. **Validation**
- Each class validates itself on creation
- Consistent error messages
- Fail fast with clear errors

### 4. **Extensibility**
- Easy to add new features to each type
- Methods on classes (e.g., `node.execute()`, `hitl.requires_approval()`)
- Better encapsulation

### 5. **Maintainability**
- Changes to one type don't affect others
- Clear separation of concerns
- Easier to test individual components

## Import Patterns

### For Users (Recommended)

```python
# Import from core module
from agentic.core import (
    Agent,
    Node,
    NodeType,
    HITLConfig,
    Tool,
    tool,
    Guardrail,
    FunctionalGuardrail,
    MCPServer
)
```

### For Internal Use

```python
# Import from specific modules
from agentic.core.agent import Agent
from agentic.core.node import Node, NodeType
from agentic.core.hitl import HITLConfig, HITLRequest
from agentic.core.tools import Tool, tool
from agentic.core.guardrails import Guardrail, FunctionalGuardrail
from agentic.core.mcp import MCPServer
```

## Validation Flow

```
User creates Agent
    ↓
Agent.__post_init__() called
    ↓
Agent._validate() checks:
    ├── Name is valid
    ├── Instructions exist
    ├── LLM configured (warning)
    ├── custom_nodes are Node instances ✓
    ├── execution_order references valid nodes
    ├── hitl_config is HITLConfig instance ✓
    └── handoff_descriptions match handoffs
    ↓
Each component validates itself:
    ├── Node.__post_init__() validates node
    ├── HITLConfig.__post_init__() validates HITL
    ├── Tool.__post_init__() validates tool
    └── etc.
```

## Migration Guide

### Old Way (Basic Types)
```python
agent = Agent(
    name="my_agent",
    instructions="...",
    tools=[some_function],  # Just a callable
    custom_nodes=[{"name": "validator", "func": validate}],  # Dict
    hitl_config={"enabled": True}  # Dict
)
```

### New Way (Proper Types)
```python
from agentic.core import Agent, Node, NodeType, HITLConfig, tool

@tool
def some_function(x: str) -> str:
    return x

validation_node = Node(
    name="validator",
    func=validate,
    node_type=NodeType.CUSTOM
)

hitl = HITLConfig(enabled=True)

agent = Agent(
    name="my_agent",
    instructions="...",
    tools=[some_function],  # Tool object (from @tool)
    custom_nodes=[validation_node],  # List[Node]
    hitl_config=hitl  # HITLConfig object
)
```

## Next Steps

With proper types in place, the orchestration and execution modules can now:

1. **Type-check** all components
2. **Compile** agents to LangGraph with confidence
3. **Execute** with proper validation
4. **Handle HITL** with the HITLRequest class
5. **Route** using Node types
6. **Guard** using Guardrail classes

All components are now ready for the orchestration and execution layers!

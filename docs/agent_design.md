# Agent Design Documentation

## Overview

The `Agent` class is the core abstraction of the agentic framework, designed to be:
- **Simple** for basic use cases
- **Powerful** for advanced workflows
- **Flexible** with custom nodes and routing
- **Safe** with built-in HITL (Human-in-the-Loop)

## Key Features

### 1. **Custom State Nodes**

Users can add custom execution nodes to their agent's workflow:

```python
from agentic.core import Agent, CustomNode, NodeType

def validate_output(state: dict) -> dict:
    """Custom validation logic"""
    # Your custom logic here
    return state

validation_node = CustomNode(
    name="validator",
    func=validate_output,
    node_type=NodeType.CUSTOM
)

agent = Agent(
    name="my_agent",
    instructions="...",
    custom_nodes=[validation_node],
    execution_order=["input_validator", "llm", "validator"]
)
```

**Node Types:**
- `LLM` - Standard LLM call
- `TOOL` - Tool execution
- `HUMAN` - Human-in-the-loop
- `CUSTOM` - Custom function
- `CONDITIONAL` - Conditional routing
- `PARALLEL` - Parallel execution

### 2. **Human-in-the-Loop (HITL)**

Built-in support for human approval and review:

```python
from agentic.core import HITLConfig

hitl_config = HITLConfig(
    enabled=True,
    approval_required=["send_email", "delete_file"],  # Tools requiring approval
    always_review=False,  # Review every response
    timeout=300,  # 5 minutes
    fallback="error",  # What to do on timeout
    custom_handler=my_approval_handler,  # Custom approval logic
    notification_callback=notify_user  # Notification function
)

agent = Agent(
    name="email_agent",
    instructions="...",
    tools=[send_email, delete_file],
    hitl_config=hitl_config
)
```

**HITL Features:**
- ✅ Tool-specific approval (only certain tools need approval)
- ✅ Always-review mode (review every agent response)
- ✅ Configurable timeout with fallback behavior
- ✅ Custom approval handlers
- ✅ Notification callbacks for UI integration

### 3. **Custom Routing & Conditional Logic**

Define custom routing logic for complex workflows:

```python
def custom_router(state: dict) -> str:
    """Route based on state"""
    if "error" in state.get("last_message", ""):
        return "error_handler"
    elif state.get("priority") == "high":
        return "priority_processor"
    else:
        return "END"

agent = Agent(
    name="smart_router",
    instructions="...",
    router=custom_router,
    custom_nodes=[error_handler_node, priority_node]
)
```

### 4. **Flexible Execution Flow**

Control the order of execution:

```python
agent = Agent(
    name="processor",
    instructions="...",
    custom_nodes=[validator, transformer, logger],
    execution_order=[
        "validator",      # First validate
        "llm",           # Then call LLM
        "transformer",   # Transform output
        "logger"         # Finally log
    ]
)
```

### 5. **Fluent API (Method Chaining)**

Build agents progressively:

```python
agent = (
    Agent(name="my_agent", instructions="...", llm=llm)
    .add_tool(search_tool)
    .add_tool(email_tool)
    .add_custom_node("validator", validate_func)
    .add_hitl(approval_required=["email_tool"])
    .add_handoff("specialist", "Hand off for complex queries")
    .set_router(custom_router)
)
```

## Architecture

### Agent Execution Flow

```
┌─────────────────────────────────────────────────────┐
│                   Agent Execution                    │
└─────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────┐
│  1. Input Guardrails (optional)                     │
└─────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────┐
│  2. Custom Nodes (in execution_order)               │
│     - Validation                                     │
│     - Preprocessing                                  │
│     - Custom logic                                   │
└─────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────┐
│  3. LLM Call                                         │
│     - Get instructions (static or dynamic)          │
│     - Call LLM with tools                           │
└─────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────┐
│  4. Tool Execution (if LLM requests tools)          │
│     ┌─────────────────────────────────────┐        │
│     │ HITL Check                           │        │
│     │ - Is approval required?              │        │
│     │ - Wait for human approval            │        │
│     │ - Timeout handling                   │        │
│     └─────────────────────────────────────┘        │
└─────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────┐
│  5. Custom Router (optional)                        │
│     - Decide next node based on state               │
│     - Conditional routing                           │
└─────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────┐
│  6. Output Guardrails (optional)                    │
└─────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────┐
│  7. Handoff (if needed) or END                      │
└─────────────────────────────────────────────────────┘
```

### State Management

Each agent operates on a shared state:

```python
{
    "messages": [...],              # Conversation history
    "context_variables": {...},     # Shared context
    "session_id": "...",            # Session identifier
    "current_agent": "...",         # Current agent name
    "agent_outputs": {...},         # Structured outputs per agent
    "human_approved": True/False,   # HITL approval status
    # ... custom fields from custom nodes
}
```

## Use Cases

### 1. **Simple Assistant**
```python
agent = Agent(
    name="helper",
    instructions="You are a helpful assistant",
    llm=llm
)
```

### 2. **Tool-Using Agent**
```python
agent = Agent(
    name="researcher",
    instructions="Research topics",
    llm=llm,
    tools=[search_web, scrape_page]
)
```

### 3. **Agent with Validation**
```python
agent = Agent(
    name="validator",
    instructions="Process and validate data",
    llm=llm,
    custom_nodes=[input_validator, output_validator],
    execution_order=["input_validator", "llm", "output_validator"]
)
```

### 4. **Agent with HITL for Sensitive Operations**
```python
agent = Agent(
    name="admin",
    instructions="Manage system operations",
    llm=llm,
    tools=[delete_user, send_notification, update_database],
    hitl_config=HITLConfig(
        enabled=True,
        approval_required=["delete_user", "update_database"]
    )
)
```

### 5. **Multi-Agent Orchestration**
```python
orchestrator = Agent(
    name="orchestrator",
    instructions="Coordinate specialized agents",
    llm=llm,
    handoffs=[researcher, writer, reviewer],
    handoff_descriptions={
        "researcher": "Research needed",
        "writer": "Content creation needed",
        "reviewer": "Review needed"
    }
)
```

### 6. **Complex Workflow with Custom Routing**
```python
agent = Agent(
    name="workflow_manager",
    instructions="Manage complex workflows",
    llm=llm,
    custom_nodes=[
        validator_node,
        priority_checker_node,
        error_handler_node,
        success_handler_node
    ],
    router=workflow_router,  # Custom routing logic
    hitl_config=HITLConfig(always_review=True)
)
```

## Best Practices

### 1. **Keep Custom Nodes Focused**
Each custom node should do one thing well:
```python
# ✅ Good - focused
def validate_input(state): ...
def transform_output(state): ...

# ❌ Bad - does too much
def validate_and_transform_and_log(state): ...
```

### 2. **Use HITL for Sensitive Operations**
Always require human approval for:
- Deleting data
- Sending emails/notifications
- Financial transactions
- System modifications

### 3. **Provide Clear Handoff Descriptions**
```python
agent.add_handoff(
    "specialist",
    description="Hand off when query requires domain expertise"
)
```

### 4. **Use Dynamic Instructions for Context-Aware Behavior**
```python
agent = Agent(
    name="contextual",
    instructions=lambda ctx: f"You are helping with {ctx['task']} in {ctx['domain']}",
    llm=llm
)
```

### 5. **Implement Proper Error Handling in Custom Nodes**
```python
def safe_custom_node(state: dict) -> dict:
    try:
        # Your logic
        return state
    except Exception as e:
        state["error"] = str(e)
        return state
```

## Integration with LangGraph

The Agent class compiles to LangGraph under the hood:
- Custom nodes → LangGraph nodes
- Execution order → Graph edges
- Router → Conditional edges
- HITL → Interrupt nodes
- Handoffs → Subgraph transitions

This abstraction allows users to work with a simple API while leveraging LangGraph's power.

## Next Steps

See `examples/agent_advanced_examples.py` for complete working examples of all features.

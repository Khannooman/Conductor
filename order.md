Phase 1: Single Agent (No handoffs)

execution/runner.py - Basic run() method
orchestration/graph_builder.py - AgentSubgraphBuilder only
orchestration/compiler.py - compile_single_agent() method
execution/executor.py - Basic execute()

Phase 2: Handoffs
5. orchestration/handoffs.py - Handoff tool generation
6. orchestration/discovery.py - Topology analysis
7. orchestration/compiler.py - Pattern detection
8. orchestration/graph_builder.py - Multi-agent patterns
Phase 3: Advanced
9. HITL support
10. Custom nodes
11. Guardrails
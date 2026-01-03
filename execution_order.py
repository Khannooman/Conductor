# 1. USER CODE
agent = Agent(
    name="researcher",
    instructions=lambda ctx: f"Research {ctx['domain']}",
    tools=[search_tool, scrape_tool],
    handoffs=["analyzer", "writer"],
    llm=llm_manager
)

result = agent.run(input="Find latest AI news", domain="AI")

# 2. agent.run() [core/agent.py]
def run(self, input: str, **kwargs):
    runner = AgentRunner(agent=self)
    return runner.run(input=input, **kwargs)

# 3. runner.run() [execution/runner.py]
def run(self, input: str, **kwargs):
    state = create_initial_state(...)
    graph = self._compile()  # Calls compiler
    executor = AgentExecutor(graph)
    return executor.execute(state)

# 4. runner._compile() → AgentCompiler [orchestration/compiler.py]
def compile(self, agents):
    pattern = self._detect_pattern(agents)  # Analyzes handoffs
    graph = GraphBuilder().build_for_pattern(pattern, agents)
    return graph

# 5. GraphBuilder [orchestration/graph_builder.py]
def build_supervisor_graph(self, agents):
    # Build main graph
    # Build subgraph for each agent
    # Wire with handoffs
    return compiled_graph

# 6. executor.execute() [execution/executor.py]
def execute(self, state):
    result = self.graph.invoke(state)  # LangGraph execution
    return result["final_output"]
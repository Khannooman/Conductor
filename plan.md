
## Phase-1
 agentic-framework/
│   ├── README.md
│   ├── .gitignore
│   ├── .env.example
│   ├── pyproject.toml
│   ├── setup.py
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── Makefile
│   ├── docker-compose.yml
│   ├── Dockerfile
│   └── .pre-commit-config.yaml
├── agentic/
│   │   ├── __init__.py
│   │   ├── version.py
│   │   └── exceptions.py
│   ├── core/
│   │       ├── __init__.py
│   │       ├── agent.py
│   │       ├── base.py
│   │       ├── config.py
│   │       ├── state.py
│   │       ├── tools.py
│   │       └── response.py
│   ├── orchestration/
│   │       ├── __init__.py
│   │       ├── compiler.py
│   │       ├── graph_builder.py
│   │       ├── discovery.py
│   │       └── handoffs.py
│   ├── execution/
│   │       ├── __init__.py
│   │       ├── runner.py
│   │       ├── executor.py
│   │       └── context.py
│   ├── llm/
│   │   │   ├── __init__.py
│   │   │   ├── factory.py
│   │   │   ├── base.py
│   │   │   └── registry.py
│   │   └── providers/
│   │           ├── __init__.py
│   │           ├── openai.py
│   │           ├── azure.py
│   │           ├── anthropic.py
│   │           └── ollama.py
│   └── utils/
│           ├── __init__.py
│           ├── logging.py
│           ├── validation.py
│           ├── serialization.py
│           └── env.py
├── tests/
│   │   ├── __init__.py
│   │   └── conftest.py
│   ├── unit/
│   │       ├── __init__.py
│   │       ├── test_agent.py
│   │       ├── test_compiler.py
│   │       ├── test_runner.py
│   │       └── test_llm_factory.py
│   ├── integration/
│   │       ├── __init__.py
│   │       ├── test_basic_flow.py
│   │       ├── test_handoffs.py
│   │       └── test_multi_agent.py
│   └── fixtures/
│           ├── __init__.py
│           ├── agents.py
│           └── tools.py
├── examples/
│   │   └── README.md
│   ├── 01_simple_agent/
│   │       ├── main.py
│   │       └── README.md
│   ├── 02_multi_agent/
│   │       ├── main.py
│   │       ├── agents.py
│   │       └── README.md
│   └── 03_custom_tools/
│           ├── main.py
│           ├── tools.py
│           └── README.md
├── docs/
│   │   ├── index.md
│   │   ├── quickstart.md
│   │   ├── architecture.md
│   │   └── api-reference.md
│   └── guides/
│           ├── agents.md
│           ├── orchestration.md
│           └── llm-providers.md
└── scripts/
        ├── setup_dev.sh
        ├── run_tests.sh
        ├── format_code.sh
        └── build.sh
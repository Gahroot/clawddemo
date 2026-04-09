# RESEARCH: Python AI Personal Assistant Agent
Generated: 2026-04-09
Stack: Pydantic AI + Python 3.13 + uv

## FRAMEWORK DECISION

Evaluated: Pydantic AI, OpenAI Agents SDK, Claude Agent SDK, ezcoder, LangGraph

**Winner: Pydantic AI** (v1.77.0, 16k+ GitHub stars, weekly releases)
- Model-agnostic: works with Claude, OpenAI, Gemini, local models
- Type-safe streaming via `run_stream()` with structured output
- Native tool calling via `@agent.tool` decorator with Pydantic validation
- Built-in agentic loop for turn-based reasoning
- MCP (Model Context Protocol) support
- Clean, Pythonic API with dependency injection

**Why not the others:**
- OpenAI Agents SDK: locked to OpenAI models
- Claude Agent SDK: locked to Claude models
- ezcoder: not a verified framework
- LangGraph: overkill graph abstraction for single-agent assistant; 126k stars but steeper learning curve and verbose boilerplate

## INSTALL

```bash
# Install uv (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Initialize project
uv init --python 3.13
uv add pydantic-ai lancedb sentence-transformers httpx textual pydantic-settings aiosqlite structlog

# Dev dependencies
uv add --dev pytest pytest-asyncio pytest-cov ruff pyright
```

## DEPENDENCIES

| package | version | purpose |
|---------|---------|---------|
| pydantic-ai | 1.77.0 | AI agent framework |
| lancedb | 0.30.2 | Local vector memory database |
| sentence-transformers | 5.4.0 | Local semantic embeddings |
| httpx | 0.28.1 | Async HTTP with streaming |
| textual | 8.2.3 | Terminal UI framework |
| pydantic-settings | 2.13.1 | Type-validated env config |
| aiosqlite | 0.19.0 | Async SQLite for chat history |
| structlog | 24.1.0 | Structured logging |

## DEV DEPENDENCIES

| package | version | purpose |
|---------|---------|---------|
| ruff | latest | Linter and formatter |
| pyright | 1.1.408 | Type checker |
| pytest | 9.0.3 | Test framework |
| pytest-asyncio | latest | Async test support |
| pytest-cov | latest | Coverage reports |

## CONFIG FILES TO CREATE

### pyproject.toml
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "clawddemo"
version = "0.1.0"
description = "AI personal assistant agent with streaming, tools, and memory"
requires-python = ">=3.13"
dependencies = [
    "pydantic-ai>=1.77.0",
    "lancedb>=0.30.0",
    "sentence-transformers>=5.4.0",
    "httpx>=0.28.0",
    "textual>=8.2.0",
    "pydantic-settings>=2.13.0",
    "aiosqlite>=0.19.0",
    "structlog>=24.1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=9.0.0",
    "pytest-asyncio>=0.21.0",
    "pytest-cov>=4.1.0",
    "ruff>=0.1.0",
    "pyright>=1.1.400",
]

[tool.ruff]
line-length = 88
target-version = "py313"

[tool.ruff.lint]
select = ["E4", "E7", "E9", "F", "B", "I", "W"]

[tool.ruff.format]
quote-style = "double"

[tool.pyright]
pythonVersion = "3.13"
typeCheckingMode = "basic"
include = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
addopts = "-v --tb=short"
```

### .env.example
```bash
ANTHROPIC_API_KEY=sk-ant-your-key-here
OPENAI_API_KEY=sk-your-key-here
AGENT_MODEL=claude-sonnet-4-6
LOG_LEVEL=INFO
MEMORY_DB_PATH=./data/memory.db
```

### .gitignore
```gitignore
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
.env
.mypy_cache/
.pyright/
.ruff_cache/
.pytest_cache/
htmlcov/
.coverage
data/
*.db
.DS_Store
.idea/
.vscode/
```

## PROJECT STRUCTURE

```
clawddemo/
├── pyproject.toml
├── .env.example
├── .gitignore
├── RESEARCH.md
│
├── src/
│   ├── __init__.py
│   ├── main.py                  # Entry point: asyncio.run(main())
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py          # Pydantic BaseSettings
│   │
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── core.py              # Agent factory & initialization
│   │   └── dependencies.py      # DI container for RunContext
│   │
│   ├── tools/
│   │   ├── __init__.py          # Re-exports all tools
│   │   ├── web_search.py        # Web search tool
│   │   ├── file_ops.py          # File read/write tools
│   │   └── recall.py            # Memory recall tool
│   │
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── store.py             # SQLite chat history
│   │   ├── vector.py            # LanceDB vector memory
│   │   └── models.py            # Memory Pydantic models
│   │
│   ├── streaming/
│   │   ├── __init__.py
│   │   └── handler.py           # Stream event processing
│   │
│   └── ui/
│       ├── __init__.py
│       └── app.py               # Textual TUI app
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_tools.py
│   ├── test_memory.py
│   └── test_agent.py
│
└── data/                        # Runtime data (gitignored)
    ├── memory.db
    └── vectors/
```

## SETUP STEPS

1. `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. `cd clawddemo && uv init --python 3.13`
3. `uv add pydantic-ai lancedb sentence-transformers httpx textual pydantic-settings aiosqlite structlog`
4. `uv add --dev pytest pytest-asyncio pytest-cov ruff pyright`
5. `mkdir -p src/{config,agent,tools,memory,streaming,ui} tests data`
6. `touch src/__init__.py src/{config,agent,tools,memory,streaming,ui}/__init__.py`
7. `cp .env.example .env` and fill in API keys
8. `uv run python -m src.main`

## KEY PATTERNS

- **Async-first**: All I/O is async, use `asyncio.run()` at entry point
- **Dependency injection**: `RunContext[Dependencies]` passes memory/config to tools
- **Tool decorator**: `@agent.tool` with `Annotated` type hints for LLM descriptions
- **Streaming**: `async with agent.run_stream()` yields partial results
- **Memory dual-layer**: SQLite for chat history, LanceDB for semantic vector search
- **Embeddings**: `sentence-transformers` with `all-MiniLM-L6-v2` model for local embedding (no API needed)
- **Config**: `pydantic-settings` loads from `.env` with type validation
- **Structured logging**: `structlog` for JSON-formatted, queryable logs

## SOURCES

### Framework Evaluation
- https://pydantic.dev/docs/ai/overview/
- https://openai.github.io/openai-agents-python/
- https://code.claude.com/docs/en/agent-sdk/overview
- https://www.langchain.com/langgraph
- https://dev.to/linou518/the-2026-ai-agent-framework-decision-guide-langgraph-vs-crewai-vs-pydantic-ai-b2h
- https://www.kdnuggets.com/top-7-python-frameworks-for-ai-agents

### Dependencies
- https://pypi.org/project/pydantic-ai/
- https://pypi.org/project/lancedb/
- https://pypi.org/project/sentence-transformers/
- https://pypi.org/project/httpx/
- https://pypi.org/project/textual/
- https://encore.dev/articles/best-vector-databases

### Dev Tooling
- https://docs.astral.sh/ruff/
- https://github.com/microsoft/pyright
- https://docs.astral.sh/uv/
- https://scopir.com/posts/best-python-package-managers-2026/

### Architecture
- https://github.com/pydantic/pydantic-ai
- https://vectorize.io/articles/best-ai-agent-memory-systems

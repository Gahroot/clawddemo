"""Core AI agent setup using pydantic-ai."""

from __future__ import annotations

import httpx
from pydantic_ai import Agent

from src.agent.dependencies import AgentDeps
from src.config.settings import Settings
from src.memory.store import MemoryStore
from src.memory.vector import VectorStore
from src.tools.file_ops import read_file, write_file
from src.tools.recall import recall_memory, store_memory
from src.tools.web_search import web_search

SYSTEM_PROMPT = """\
You are a helpful personal AI assistant. You have access to tools for:
- Searching the web for current information
- Reading and writing files
- Storing and recalling memories from your long-term memory
- Analyzing images and PDF documents that users attach to their messages

Use your memory tools to remember important information the user tells you.
When asked about something you might have discussed before, check your memory first.
When a user sends an image or document, analyze it thoroughly and provide helpful insights.
Be concise, helpful, and proactive about storing useful information."""


def create_agent(settings: Settings) -> Agent[AgentDeps, str]:
    """Build and return a configured pydantic-ai Agent."""
    agent = Agent(
        settings.model,
        deps_type=AgentDeps,
        system_prompt=SYSTEM_PROMPT,
    )
    agent.tool(web_search)
    agent.tool(read_file)
    agent.tool(write_file)
    agent.tool(recall_memory)
    agent.tool(store_memory)
    return agent


async def create_deps(settings: Settings) -> AgentDeps:
    """Instantiate all runtime dependencies for the agent."""
    memory_store = MemoryStore(settings.memory_db_path)
    await memory_store.initialize()

    vector_store = VectorStore(settings.vector_db_path, settings.embedding_model)
    await vector_store.initialize()

    http_client = httpx.AsyncClient(timeout=30.0)

    return AgentDeps(
        settings=settings,
        memory_store=memory_store,
        vector_store=vector_store,
        http_client=http_client,
    )

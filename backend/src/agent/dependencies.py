from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from src.config.settings import Settings


@dataclass
class AgentDeps:
    """Dependencies injected into the AI agent at runtime."""

    settings: Settings
    memory_store: Any  # will be MemoryStore
    vector_store: Any  # will be VectorStore
    http_client: httpx.AsyncClient

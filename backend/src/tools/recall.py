"""Memory recall and storage tools for the AI agent."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic_ai import RunContext

from src.agent.dependencies import AgentDeps


async def recall_memory(ctx: RunContext[AgentDeps], query: str) -> str:
    """Search long-term memory for information related to a query.

    Use this tool when the user asks about something you may have discussed
    before, or when you need to look up previously stored facts. Provide a
    clear, descriptive query for the best results.

    Args:
        ctx: The run context with dependencies.
        query: A natural-language query describing what to search for.

    Returns:
        Formatted search results with relevance scores, or a message if
        nothing was found.
    """
    try:
        max_results = ctx.deps.settings.max_memory_results
        results = await ctx.deps.vector_store.search(query, limit=max_results)
    except Exception as exc:
        return f"Error searching memory: {exc}"

    if not results:
        return "No relevant memories found."

    lines: list[str] = ["Recalled memories:\n"]
    for i, result in enumerate(results, 1):
        score_pct = result.score * 100
        lines.append(f"{i}. [relevance {score_pct:.0f}%] {result.content}")
        if result.metadata:
            meta_str = ", ".join(f"{k}: {v}" for k, v in result.metadata.items())
            lines.append(f"   ({meta_str})")
        lines.append("")

    return "\n".join(lines)


async def store_memory(
    ctx: RunContext[AgentDeps], content: str, note: str = ""
) -> str:
    """Store important information in long-term memory for later recall.

    Use this tool proactively when the user shares facts, preferences, or
    important details that might be useful in future conversations. Include
    a brief note to help with later retrieval.

    Args:
        ctx: The run context with dependencies.
        content: The information to remember.
        note: An optional short note or tag describing the memory.

    Returns:
        A confirmation message, or an error description.
    """
    try:
        metadata: dict[str, str] = {
            "stored_at": datetime.now(timezone.utc).isoformat(),
        }
        if note:
            metadata["note"] = note

        await ctx.deps.vector_store.store(content, metadata=metadata)
        return f"Stored memory: {content[:120]}{'...' if len(content) > 120 else ''}"
    except Exception as exc:
        return f"Error storing memory: {exc}"

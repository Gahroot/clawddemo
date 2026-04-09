"""File read/write tools for the AI agent."""

from __future__ import annotations

from pathlib import Path

from pydantic_ai import RunContext

from src.agent.dependencies import AgentDeps

_MAX_READ_CHARS = 10_000


async def read_file(ctx: RunContext[AgentDeps], file_path: str) -> str:
    """Read the contents of a file and return them as a string.

    Use this tool when you need to examine the contents of a file on disk.
    The output is limited to the first 10 000 characters to avoid overwhelming
    context.

    Args:
        ctx: The run context with dependencies.
        file_path: Absolute or relative path to the file to read.

    Returns:
        The file contents (possibly truncated) or an error message.
    """
    try:
        path = Path(file_path).expanduser().resolve()
        if not path.is_file():
            return f"Error: '{file_path}' is not a file or does not exist."
        text = path.read_text(encoding="utf-8", errors="replace")
        if len(text) > _MAX_READ_CHARS:
            return (
                text[:_MAX_READ_CHARS]
                + f"\n\n... [truncated — file is {len(text)} chars, showing first {_MAX_READ_CHARS}]"
            )
        return text
    except Exception as exc:
        return f"Error reading file: {exc}"


async def write_file(
    ctx: RunContext[AgentDeps], file_path: str, content: str
) -> str:
    """Write content to a file, creating parent directories if needed.

    Use this tool when you need to save text to a file on disk. If the file
    already exists it will be overwritten.

    Args:
        ctx: The run context with dependencies.
        file_path: Absolute or relative path to the file to write.
        content: The text content to write into the file.

    Returns:
        A success message with the number of characters written, or an error.
    """
    try:
        path = Path(file_path).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f"Successfully wrote {len(content)} characters to {path}."
    except Exception as exc:
        return f"Error writing file: {exc}"

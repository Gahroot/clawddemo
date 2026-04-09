"""FastAPI server with Vercel AI SDK-compatible streaming for the AI agent."""

from __future__ import annotations

import base64
import json
import re
import uuid
from contextlib import asynccontextmanager
from typing import Any, Optional, Union

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pydantic_ai.messages import BinaryContent
from starlette.responses import StreamingResponse

from src.agent.core import create_agent, create_deps
from src.config.settings import get_settings, update_settings
from src.memory.models import ChatMessage

# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

# Vercel AI SDK sends messages with a `parts` array.
# Each part is either {"type":"text","text":"..."} or
# {"type":"file","mediaType":"image/png","url":"data:image/png;base64,..."}


class MessagePart(BaseModel):
    type: str
    text: Optional[str] = None
    mediaType: Optional[str] = None
    url: Optional[str] = None
    filename: Optional[str] = None


class MessageItem(BaseModel):
    role: str
    content: Optional[str] = None
    parts: Optional[list[MessagePart]] = None


class ChatRequest(BaseModel):
    messages: list[MessageItem]
    session_id: Optional[str] = None
    # The AI SDK also sends id, trigger, messageId — we ignore them.
    id: Optional[str] = None
    trigger: Optional[str] = None
    messageId: Optional[str] = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_DATA_URL_RE = re.compile(r"^data:([^;]+);base64,(.+)$", re.DOTALL)


def _parse_data_url(url: str) -> tuple[str, bytes] | None:
    """Extract (media_type, raw_bytes) from a data URL."""
    m = _DATA_URL_RE.match(url)
    if not m:
        return None
    return m.group(1), base64.b64decode(m.group(2))


def _extract_prompt(msg: MessageItem) -> Union[str, list[Any]]:
    """Convert a MessageItem into a pydantic-ai compatible prompt.

    Returns a plain string for text-only messages, or a list of
    str / BinaryContent for multimodal messages.
    """
    if msg.parts:
        text_parts: list[str] = []
        file_parts: list[BinaryContent] = []

        for part in msg.parts:
            if part.type == "text" and part.text:
                text_parts.append(part.text)
            elif part.type == "file" and part.url:
                parsed = _parse_data_url(part.url)
                if parsed:
                    media_type, data = parsed
                    file_parts.append(
                        BinaryContent(data=data, media_type=media_type)
                    )

        if file_parts:
            # Multimodal: return list of text + binary content
            prompt: list[Any] = []
            combined_text = "\n".join(text_parts)
            if combined_text:
                prompt.append(combined_text)
            prompt.extend(file_parts)
            return prompt

        return "\n".join(text_parts) if text_parts else ""

    return msg.content or ""


# ---------------------------------------------------------------------------
# Lifespan – initialise agent + deps on startup, clean up on shutdown
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.agent = create_agent(settings)
    app.state.deps = await create_deps(settings)
    yield
    await app.state.deps.http_client.aclose()


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(title="Clawd AI Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/chat")
async def chat(body: ChatRequest, request: Request):
    session_id = body.session_id or str(uuid.uuid4())
    agent = request.app.state.agent
    deps = request.app.state.deps

    # Extract the latest user message
    last_message = body.messages[-1]
    user_prompt = _extract_prompt(last_message)

    # For storage, keep the text portion only
    text_content = (
        user_prompt
        if isinstance(user_prompt, str)
        else next(
            (p for p in user_prompt if isinstance(p, str)),
            "[attachment]",
        )
    )

    # Persist the user message
    user_msg = ChatMessage(
        role="user",
        content=text_content,
        session_id=session_id,
    )
    await deps.memory_store.add_message(user_msg)

    # Stream using SSE format expected by DefaultChatTransport.
    # Events: text-start, text-delta*, text-end, finish-step, finish
    msg_id = str(uuid.uuid4())

    def sse(data: dict) -> str:
        return f"data: {json.dumps(data)}\n\n"

    async def generate():
        full_response: list[str] = []

        yield sse({"type": "text-start", "id": msg_id})

        async with agent.run_stream(user_prompt, deps=deps) as result:
            async for chunk in result.stream_text(delta=True):
                full_response.append(chunk)
                yield sse({"type": "text-delta", "id": msg_id, "delta": chunk})

        yield sse({"type": "text-end", "id": msg_id})
        yield sse({"type": "finish-step"})
        yield sse({"type": "finish"})

        # Persist the assistant response
        assistant_msg = ChatMessage(
            role="assistant",
            content="".join(full_response),
            session_id=session_id,
        )
        await deps.memory_store.add_message(assistant_msg)

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


# ---------------------------------------------------------------------------
# Settings routes
# ---------------------------------------------------------------------------


def _mask_key(key: str) -> str:
    """Show only last 4 characters of an API key."""
    if not key or len(key) <= 4:
        return ""
    return "•" * (len(key) - 4) + key[-4:]


@app.get("/api/settings")
async def get_settings_route():
    settings = get_settings()
    return {
        "anthropic_api_key": _mask_key(settings.anthropic_api_key),
        "openai_api_key": _mask_key(settings.openai_api_key),
        "zhipuai_api_key": _mask_key(settings.zhipuai_api_key),
        "agent_model": settings.agent_model,
        "has_anthropic_key": bool(
            settings.anthropic_api_key
            and settings.anthropic_api_key != "sk-ant-your-key-here"
        ),
        "has_openai_key": bool(
            settings.openai_api_key
            and settings.openai_api_key != "sk-your-key-here"
        ),
        "has_zhipuai_key": bool(settings.zhipuai_api_key),
        "is_configured": bool(
            (
                settings.anthropic_api_key
                and settings.anthropic_api_key != "sk-ant-your-key-here"
            )
            or (
                settings.openai_api_key
                and settings.openai_api_key != "sk-your-key-here"
            )
            or settings.zhipuai_api_key
        ),
    }


class SettingsUpdate(BaseModel):
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    zhipuai_api_key: Optional[str] = None
    agent_model: Optional[str] = None


@app.post("/api/settings")
async def update_settings_route(body: SettingsUpdate, request: Request):
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        return {"status": "no changes"}

    updated = update_settings(**updates)

    # Re-create agent with new settings
    request.app.state.agent = create_agent(updated)
    old_deps = request.app.state.deps
    request.app.state.deps = await create_deps(updated)
    await old_deps.http_client.aclose()

    return {"status": "ok"}

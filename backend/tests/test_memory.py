import pytest
from src.memory.store import MemoryStore
from src.memory.models import ChatMessage


@pytest.mark.asyncio
async def test_memory_store_add_and_get(tmp_db_path):
    store = MemoryStore(tmp_db_path)
    await store.initialize()

    msg = ChatMessage(role="user", content="Hello!", session_id="test-session")
    await store.add_message(msg)

    history = await store.get_history("test-session")
    assert len(history) == 1
    assert history[0].content == "Hello!"
    assert history[0].role == "user"


@pytest.mark.asyncio
async def test_memory_store_clear_session(tmp_db_path):
    store = MemoryStore(tmp_db_path)
    await store.initialize()

    msg1 = ChatMessage(role="user", content="msg1", session_id="s1")
    msg2 = ChatMessage(role="user", content="msg2", session_id="s1")
    await store.add_message(msg1)
    await store.add_message(msg2)

    await store.clear_session("s1")
    history = await store.get_history("s1")
    assert len(history) == 0

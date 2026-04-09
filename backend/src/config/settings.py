from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    openai_api_key: str = ""
    zhipuai_api_key: str = ""
    agent_model: str = "claude-sonnet-4-6"
    log_level: str = "INFO"
    memory_db_path: str = "./data/memory.db"
    vector_db_path: str = "./data/vectors"
    embedding_model: str = "all-MiniLM-L6-v2"
    max_memory_results: int = 5

    @property
    def model(self) -> str:
        return self.agent_model


_settings: Settings | None = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def update_settings(**kwargs: str) -> Settings:
    """Update settings and persist to .env file."""
    global _settings
    current = get_settings()
    updated = current.model_copy(update=kwargs)
    _settings = updated

    # Persist to .env file
    env_lines: list[str] = []
    for field_name in updated.model_fields:
        value = getattr(updated, field_name)
        env_key = field_name.upper()
        env_lines.append(f"{env_key}={value}")

    with open(".env", "w") as f:
        f.write("\n".join(env_lines) + "\n")

    return updated

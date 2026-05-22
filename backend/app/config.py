from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://ollive:ollive@localhost:5432/ollive_db"

    # Redis
    redis_url: str = "redis://localhost:6379"
    redis_log_queue: str = "inference_logs"

    # LLM provider — 'ollama' | 'openai'
    llm_provider: str = "ollama"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    # OpenAI (optional)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    class Config:
        env_file = ".env"
        extra = "ignore"


# Single shared instance — import this everywhere
settings = Settings()

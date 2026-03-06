from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://docuser:docpass@db:5432/docclassifier"
    OPENAI_API_KEY: str
    FILE_STORAGE_PATH: str = "/app/storage"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    CHAT_MODEL: str = "gpt-4o"
    SIMILARITY_TOP_K: int = 3

    class Config:
        env_file = ".env"


settings = Settings()

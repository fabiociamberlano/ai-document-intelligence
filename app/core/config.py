from pathlib import Path

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class Settings(BaseSettings):

    postgres_db: str
    postgres_user: str
    postgres_password: str
    postgres_host: str = "127.0.0.1"
    postgres_port: int = 5432

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    document_storage_path: Path = Path(
        "storage/documents"
    )

    max_upload_size_mb: int = 20

    redis_url: str = (
        "redis://localhost:6379/0"
    )

    celery_task_always_eager: bool = False

    embedding_model: str = (
        "sentence-transformers/"
        "paraphrase-multilingual-"
        "MiniLM-L12-v2"
    )

    embedding_device: str = "cpu"

    embedding_dimensions: int = 384

    chunk_size_tokens: int = 100

    chunk_overlap_tokens: int = 20

    llm_model: str = (
        "Qwen/Qwen2.5-0.5B-Instruct"
    )

    llm_device: str = "cpu"

    llm_max_new_tokens: int = 256

    rag_top_k: int = 5

    log_level: str = "INFO"

    @property
    def max_upload_size_bytes(
        self,
    ) -> int:

        return (
            self.max_upload_size_mb
            * 1024
            * 1024
        )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
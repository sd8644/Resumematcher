from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg2://resume:resume@localhost:5432/resume_matcher"
    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 720
    cors_origins: str = "http://localhost:5173"
    embedding_model: str = "all-MiniLM-L6-v2"  # 384 dimensions
    embedding_dim: int = 384
    max_upload_mb: int = 5


settings = Settings()

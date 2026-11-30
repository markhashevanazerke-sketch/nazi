from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV_PATH = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    app_name: str = "Қадам (Проект-тест) API"
    ENVIRONMENT: str = "local"
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    POSTGRES_USER: str = "qadam"
    POSTGRES_PASSWORD: str = "your-password"
    POSTGRES_DB: str = "qadam"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"

    keycloak_issuer: str = "http://localhost:8080/realms/qadam"
    keycloak_jwks_url: str | None = None
    keycloak_audience: str = "qadam-api"
    keycloak_client_id: str = "qadam-web"

    model_config = SettingsConfigDict(
        env_file=str(ROOT_ENV_PATH),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def jwks_url(self) -> str:
        if self.keycloak_jwks_url:
            return self.keycloak_jwks_url
        return f"{self.keycloak_issuer.rstrip('/')}/protocol/openid-connect/certs"


settings = Settings()

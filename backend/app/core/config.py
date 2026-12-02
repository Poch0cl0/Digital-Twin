"""Application configuration."""

from pathlib import Path

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR.parent / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ROOT_DIR.parent / ".env"), extra="ignore")

    app_name: str = "MCEDT"
    app_env: str = "development"
    debug: bool = Field(default=True, validation_alias="MCEDT_DEBUG")
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    database_url: str = "postgresql+asyncpg://mcedt:mcedt@127.0.0.1:5432/mcedt"
    simulation_seed: int = 42
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4.1-mini"
    coupling_interval: float = 1.0
    data_config_path: str = str(DATA_DIR / "config")

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @field_validator("database_url")
    @classmethod
    def postgres_url(cls, value: str) -> str:
        url = make_url(value)
        if url.drivername not in {"postgres", "postgresql", "postgresql+asyncpg"}:
            raise ValueError("DATABASE_URL must point to PostgreSQL")
        url = url.set(drivername="postgresql+asyncpg")
        if "sslmode" in url.query:
            url = url.update_query_dict({"ssl": url.query["sslmode"]}).difference_update_query(["sslmode"])
        return url.render_as_string(hide_password=False)

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def simulation_params_path(self) -> Path:
        return Path(self.data_config_path) / "simulation_params.yaml"

    @property
    def scenarios_path(self) -> Path:
        return Path(self.data_config_path) / "mce_scenarios.yaml"


settings = Settings()

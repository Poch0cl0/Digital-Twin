"""Application configuration."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR.parent / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ROOT_DIR.parent / ".env"), extra="ignore")

    app_name: str = "MCEDT"
    app_env: str = "development"
    debug: bool = True
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    database_url: str = "sqlite+aiosqlite:///./mcedt.db"
    simulation_seed: int = 42
    coupling_interval: float = 1.0
    data_config_path: str = str(DATA_DIR / "config")

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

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

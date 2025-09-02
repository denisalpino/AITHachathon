"""
Application settings for the Calculator API application.

Uses Pydantic's BaseSettings to manage configuration and environment variables.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """
    Application settings for the Calculator API.

    Attributes:
        name (str): Name of the application.
        port (int): Port on which the application runs.
        log_level (str): Logging level for the application.
        cors_origins (str): Comma-separated list of allowed CORS origins.
        cors_origins_list (List[str]): Parsed list of allowed CORS origins.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="APP_",
        extra="ignore",
    )

    name: str = "Calculator API"
    port: int = 8000
    log_level: str = "info"
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


class Settings(BaseSettings):
    """
    Main settings class that holds all application settings.

    Attributes:
        app (AppSettings): Instance of AppSettings containing application-specific settings.
    """

    app: AppSettings = AppSettings()


# Singleton instance of Settings
settings = Settings()


__all__ = ["settings"]

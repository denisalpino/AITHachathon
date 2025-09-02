"""
Application settings for the Calculator API application.

Uses Pydantic's BaseSettings to manage configuration and environment variables.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class YandexGPTSettings(BaseSettings):
    """
    Settings for Yandex GPT API integration.
    """

    api_key: str
    folder_id: str
    model_name: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="YANDEX_GPT_",
        extra="ignore",
    )


class Settings(BaseSettings):
    """
    Main settings class that holds all application settings.

    Attributes:
        yandex_gpt (YandexGPTSettings): Instance of YandexGPTSettings containing Yandex GPT API settings.
    """

    yandex_gpt: YandexGPTSettings = YandexGPTSettings()


# Singleton instance of Settings
settings = Settings()


__all__ = ["settings"]

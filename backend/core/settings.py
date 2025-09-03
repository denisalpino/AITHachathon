"""
Application settings for the Calculator API application.

Uses Pydantic's BaseSettings to manage configuration and environment variables.
"""

from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class YandexGPTSettings(BaseSettings):
    """
    Settings for Yandex GPT API integration.

    Attributes:
        api_key (str): API key for Yandex GPT.
        folder_id (str): Folder ID for Yandex GPT.
        model_name (str): Model name for Yandex GPT.
    """

    api_key: str
    base_url: str
    folder_id: str
    model: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="YANDEX_GPT_",
        extra="ignore",
    )

    @property
    def model_name(self) -> str:
        """
        Get the model name for Yandex GPT in format of gpt://{folder_id}/{model}.

        Returns:
            str: The model name for Yandex GPT.
        """
        return f"gpt://{self.folder_id}/{self.model}"


class YandexEmbedderSettings(BaseSettings):
    """
    Settings for Yandex Embedder API integration.

    Attributes:
        api_key (str): API key for Yandex Embedder.
        folder_id (str): Folder ID for Yandex Embedder.
        model_name (str): Model name for Yandex Embedder.
    """

    api_key: str
    base_url: str
    folder_id: str
    model: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="YANDEX_EMBEDDER_",
        extra="ignore",
    )

    @property
    def model_name(self) -> str:
        """
        Get the model name for Yandex Embedder in format of emb://{folder_id}/{model}.

        Returns:
            str: The model name for Yandex Embedder.
        """
        return f"emb://{self.folder_id}/{self.model}"


class LangfuseSettings(BaseSettings):
    """
    Settings for LangFuse AI-tracing integration

    Attributes:
        public_key (Optional[str]): Public key for LangFuse API.
        secret_key (Optional[str]): Secret key for LangFuse API.
        host (Optional[str]): Host URL for LangFuse API. Defaults to "http://localhost:3000".
        is_enabled (bool): Whether LangFuse integration is enabled. Defaults to False.
    """

    public_key: Optional[str] = None
    secret_key: Optional[str] = None
    host: Optional[str] = "http://localhost:3000"
    enabled: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        env_prefix="LANGFUSE_",
        env_ignore_empty=True,
    )


class Settings(BaseSettings):
    """
    Main settings class that holds all application settings.

    Attributes:
        yandex_gpt (YandexGPTSettings): Instance of YandexGPTSettings containing Yandex GPT API settings.
        yandex_embedder (YandexEmbedderSettings): Instance of YandexEmbedderSettings containing Yandex Embedder API settings.
        langfuse (LangfuseSettings): Instance of LangfuseSettings containing LangFuse API settings.
    """

    yandex_gpt: YandexGPTSettings = YandexGPTSettings()
    yandex_embedder: YandexEmbedderSettings = YandexEmbedderSettings()
    langfuse: LangfuseSettings = LangfuseSettings()


# Singleton instance of Settings
settings = Settings()


__all__ = ["settings"]

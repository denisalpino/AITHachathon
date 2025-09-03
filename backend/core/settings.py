"""
Application settings for the Calculator API application.

Uses Pydantic's BaseSettings to manage configuration and environment variables.
"""

from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class QdrantSettings(BaseSettings):
    """
    Settings for Qdrant vector store.

    Attributes:
        host (str): Host for Qdrant.
        port (int): Port for Qdrant.
    """

    host: str = "localhost"
    port: int = 6333

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="QDRANT_",
        extra="ignore",
    )


class Neo4jSettings(BaseSettings):
    """
    Settings for Neo4j graph store.

    Attributes:
        url (str): URL for Neo4j.
        username (str): Username for Neo4j.
        password (str): Password for Neo4j.
    """

    url: str
    username: str = "neo4j"
    password: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="NEO4J_",
        extra="ignore",
    )


class Mem0Settings(BaseSettings):
    """
    Settings for Mem0.

    Attributes:
        history_db_path (str): Path to history database.
        version (str): Version of Mem0.
        custom_fact_extraction_prompt (Optional[str]): Custom prompt for fact extraction.
        custom_update_memory_prompt (Optional[str]): Custom prompt for update memory.
    """

    history_db_path: str = "/tmp/mem0_history.db"
    version: str = "v1.1"
    custom_fact_extraction_prompt: Optional[str] = None
    custom_update_memory_prompt: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="MEM0_",
        extra="ignore",
    )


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
        openai_llm (OpenAILLMSettings): Instance of OpenAILLMSettings containing OpenAI LLM settings.
        openai_embedder (OpenAIEmbedderSettings): Instance of OpenAIEmbedderSettings containing OpenAI Embedder settings.
        qdrant (QdrantSettings): Instance of QdrantSettings containing Qdrant settings.
        neo4j (Neo4jSettings): Instance of Neo4jSettings containing Neo4j settings.
        mem0 (Mem0Settings): Instance of Mem0Settings containing Mem0 settings.
    """

    yandex_gpt: YandexGPTSettings = YandexGPTSettings()
    yandex_embedder: YandexEmbedderSettings = YandexEmbedderSettings()
    langfuse: LangfuseSettings = LangfuseSettings()
    qdrant: QdrantSettings = QdrantSettings()
    neo4j: Neo4jSettings = Neo4jSettings()
    mem0: Mem0Settings = Mem0Settings()


# Singleton instance of Settings
settings = Settings()


__all__ = ["settings"]

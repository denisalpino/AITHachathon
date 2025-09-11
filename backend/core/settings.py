"""
Application settings for the Calculator API application.

Uses Pydantic's BaseSettings to manage configuration and environment variables.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# ============ FastAPI backend app ============


class AppPostgresSettings(BaseSettings):
    """
    Settings for FastAPI application PostgreSQL database connection.

    Attributes:
        db (str): Database name.
        user (str): Database user.
        password (str): Database password.
        host (str): Database host.
        port (int): Database port.
        connection_string (str): Constructed PostgreSQL connection string.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        env_prefix="APP_POSTGRES_",
        validate_by_alias=True,
    )

    db: str
    user: str = Field(..., alias="POSTGRES_USER")
    password: str = Field(..., alias="POSTGRES_PASSWORD")
    host: str = Field(..., alias="POSTGRES_HOST")
    port: int = Field(..., alias="POSTGRES_PORT")

    @property
    def connection_string(self) -> str:
        """Constructs a PostgreSQL connection string from the settings."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.db}"


class AppCORSSettings(BaseSettings):
    """
    Settings for FastAPI application CORS configuration.

    Attributes:
        origins (list[str]): List of allowed CORS origins.
        allow_credentials (bool): Whether to allow credentials in CORS.
        allow_methods (list[str]): List of allowed HTTP methods for CORS.
        allow_headers (list[str]): List of allowed HTTP headers for CORS.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="APP_CORS_",
        extra="ignore",
    )

    origins: list[str]
    allow_credentials: bool
    allow_methods: list[str]
    allow_headers: list[str]


class AppSettings(BaseSettings):
    """
    Settings for FastAPI application.

    Attributes:
        postgres (AppPostgresSettings): PostgreSQL database settings.
        cors (AppCORSSettings): CORS configuration settings.
    """

    postgres: AppPostgresSettings = AppPostgresSettings()
    cors: AppCORSSettings = AppCORSSettings()


# ============ AI-related integrations ============


class YandexGPTSettings(BaseSettings):
    """
    Settings for Yandex GPT API integration.

    Attributes:
        api_key (str): API key for Yandex GPT.
        base_url (str): Base URL for Yandex GPT API.
        folder_id (str): Folder ID for Yandex GPT.
        model (str): Model name for Yandex GPT.
        model_version (str): Model version for Yandex GPT (default: "latest").
        model_name (str): Constructed model name in format gpt://{folder_id}/{
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="YANDEX_GPT_",
        extra="ignore",
    )

    api_key: str
    base_url: str
    folder_id: str
    model: str
    model_version: str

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
        base_url (str): Base URL for Yandex Embedder API.
        folder_id (str): Folder ID for Yandex Embedder.
        doc_model (str): Model name for document embeddings.
        query_model (str): Model name for query embeddings.
        doc_model_version (str): Model version for document embeddings (default: "latest").
        query_model_version (str): Model version for query embeddings (default: "latest").
        embedding_dims (int): Embedding dimensions (256 for Yandex).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="YANDEX_EMBEDDER_",
        extra="ignore",
    )

    api_key: str
    base_url: str
    folder_id: str
    doc_model: str
    query_model: str
    doc_model_version: str
    query_model_version: str
    embedding_dims: int

    
class Mem0aiSettings(BaseSettings):
    """
    Settings for Mem0ai long-term memory layer.

    Attributes:
        history_db_path (str): Path to history database.
        version (str): Version of Mem0ai.
        custom_fact_extraction_prompt (Optional[str]): Custom prompt for fact extraction.
        custom_update_memory_prompt (Optional[str]): Custom prompt for update memory.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="MEM0AI_",
        extra="ignore",
    )

    history_db_path: str
    version: str
    custom_fact_extraction_prompt: str | None = None
    custom_update_memory_prompt: str | None = None


class LangfuseSettings(BaseSettings):
    """
    Settings for LangFuse AI-tracing integration.

    Attributes:
        public_key (str): Public key for LangFuse.
        secret_key (str): Secret
        host (str): Host for LangFuse.
        port (int): Port for LangFuse.
        enabled (bool): Whether LangFuse integration is enabled.
        base_url (str): Constructed base URL for LangFuse API.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        env_prefix="LANGFUSE_",
    )

    public_key: str
    secret_key: str
    host: str
    port: int
    enabled: bool

    @property
    def base_url(self) -> str:
        """Get the base URL for LangFuse API."""
        return f"http://{self.host}:{self.port}"


class LanggraphCheckpointerPostgresSettings(BaseSettings):
    """
    Settings for Langgraph Checkpointer PostgreSQL connection.

    Attributes:
        db (str): Database name.
        user (str): Database user.
        password (str): Database password.
        host (str): Database host.
        port (int): Database port.
        connection_string (str): Constructed PostgreSQL connection string.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        env_prefix="LANGGRAPH_CHECKPOINTER_POSTGRES_",
        validate_by_alias=True,
    )

    db: str
    user: str = Field(..., alias="POSTGRES_USER")
    password: str = Field(..., alias="POSTGRES_PASSWORD")
    host: str = Field(..., alias="POSTGRES_HOST")
    port: int = Field(..., alias="POSTGRES_PORT")

    @property
    def connection_string(self) -> str:
        """Constructs a PostgreSQL connection string from the settings."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.db}"


class QdrantSettings(BaseSettings):
    """
    Settings for Qdrant vector store.

    Attributes:
        host (str): Host for Qdrant.
        port (int): Port for Qdrant.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="QDRANT_",
        extra="ignore",
    )

    host: str = "localhost"
    port: int = 6333

    
class Neo4jSettings(BaseSettings):
    """
    Settings for Neo4j graph store.

    Attributes:
        username (str): Username for Neo4j.
        password (str): Password for Neo4j.
        host (str): Host for Neo4j.
        port (int): Port for Neo4j.
        url (str): Constructed Neo4j connection URL.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="NEO4J_",
        extra="ignore",
    )

    username: str = "neo4j"
    password: str
    host: str = "localhost"
    http_port: int = 7474
    bolt_port: int = 7687

    @property
    def url(self) -> str:
        """Get the Neo4j connection URL."""
        return f"neo4j://{self.host}:{self.bolt_port}"
    

class AISettings(BaseSettings):
    """
    Settings for AI-related configurations.

    Attributes:
        yandex_gpt (YandexGPTSettings): Yandex GPT API settings.
        yandex_embedder (YandexEmbedderSettings): Yandex Embedder API settings.
        langfuse (LangfuseSettings): LangFuse API settings.
        qdrant (QdrantSettings): Qdrant vector store settings.
        neo4j (Neo4jSettings): Neo4j graph store settings.
        mem0ai (Mem0aiSettings): Mem0ai long-term memory layer settings.
    """

    yandex_gpt: YandexGPTSettings = YandexGPTSettings()
    yandex_embedder: YandexEmbedderSettings = YandexEmbedderSettings()
    langgraph_checkpointer: LanggraphCheckpointerPostgresSettings = LanggraphCheckpointerPostgresSettings()
    langfuse: LangfuseSettings = LangfuseSettings()
    qdrant: QdrantSettings = QdrantSettings()
    neo4j: Neo4jSettings = Neo4jSettings()
    mem0ai: Mem0aiSettings = Mem0aiSettings()


# ============ Main Settings Aggregator ============


class Settings(BaseSettings):
    """
    Main settings class that holds all application settings.

    Attributes:
        app (AppSettings): Instance of AppSettings containing application server settings.
        ai (AISettings): Instance of AISettings containing AI-related settings.
    """

    app: AppSettings = AppSettings()
    ai: AISettings = AISettings()


# Singleton instance of Settings
settings = Settings()


__all__ = ["settings"]

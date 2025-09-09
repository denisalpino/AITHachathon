"""
Application settings for the Calculator API application.

Uses Pydantic's BaseSettings to manage configuration and environment variables.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class CORSSettings(BaseSettings):
    """
    FastAPI CORS settings.

    Attributes:
        origins (list[str]): List of allowed CORS origins.
        allow_credentials (bool): Whether to allow credentials in CORS.
        allow_methods (list[str]): List of allowed HTTP methods for CORS.
        allow_headers (list[str]): List of allowed HTTP headers for CORS.
    """

    origins: list[str] = Field(default=["http://localhost:80", "http://localhost:5173"])
    allow_credentials: bool = True
    allow_methods: list[str] = Field(default=["*"])
    allow_headers: list[str] = Field(default=["*"])

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="CORS_",
        extra="ignore",
    )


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
        username (str): Username for Neo4j.
        password (str): Password for Neo4j.
        host (str): Host for Neo4j.
        port (int): Port for Neo4j.
    """

    username: str = "neo4j"
    password: str
    host: str = "localhost"
    http_port: int = 7474
    bolt_port: int = 7687

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="NEO4J_",
        extra="ignore",
    )

    @property
    def url(self) -> str:
        """Get the Neo4j connection URL."""
        return f"neo4j://{self.host}:{self.bolt_port}"


class Mem0Settings(BaseSettings):
    """
    Settings for Mem0.

    Attributes:
        history_db_path (str): Path to history database.
        version (str): Version of Mem0.
        custom_fact_extraction_prompt (Optional[str]): Custom prompt for fact extraction.
        custom_update_memory_prompt (Optional[str]): Custom prompt for update memory.
    """

    history_db_path: str = "./mem0_history.db"
    version: str = "v1.1"
    custom_fact_extraction_prompt: str | None = None
    custom_update_memory_prompt: str | None = None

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
        model (str): Model name for Yandex GPT.
        model_version (str): Model version for Yandex GPT.
    """

    api_key: str
    base_url: str
    folder_id: str
    model: str = Field(alias="YANDEX_GPT_MODEL_NAME")
    model_version: str = Field(alias="YANDEX_GPT_MODEL_VERSION", default="latest")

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
        base_url (str): Base URL for Yandex Embedder API.
        folder_id (str): Folder ID for Yandex Embedder.
        doc_model (str): Model name for document embeddings.
        query_model (str): Model name for query embeddings.
        doc_model_version (str): Model version for document embeddings (default: "latest").
        query_model_version (str): Model version for query embeddings (default: "latest").
        embedding_dims (int): Embedding dimensions (256 for Yandex).
    """

    api_key: str
    base_url: str
    folder_id: str
    doc_model: str = Field(alias="DOC_MODEL", default="text-search-doc")
    query_model: str = Field(alias="QUERY_MODEL", default="text-search-query")
    doc_model_version: str = Field(alias="DOC_MODEL_VERSION", default="latest")
    query_model_version: str = Field(alias="QUERY_MODEL_VERSION", default="latest")
    embedding_dims: int = Field(alias="EMBEDDING_DIMS", default=256)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="YANDEX_EMBEDDER_",
        extra="ignore",
    )


class LangfuseSettings(BaseSettings):
    """
    Settings for LangFuse AI-tracing integration.

    Attributes:
        public_key (Optional[str]): Public key for LangFuse API.
        secret_key (Optional[str]): Secret key for LangFuse API.
        host (Optional[str]): Host URL for LangFuse API. Defaults to "http://localhost:3000".
        is_enabled (bool): Whether LangFuse integration is enabled. Defaults to False.
    """

    public_key: str | None = None
    secret_key: str | None = None
    host: str | None = "localhost"
    port: int | None = 3000
    enabled: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        env_prefix="LANGFUSE_",
        env_ignore_empty=True,
    )

    @property
    def base_url(self) -> str | None:
        """Get the base URL for LangFuse API."""
        return f"http://{self.host}:{self.port}"


class LanggraphCheckpointerSettings(BaseSettings):
    """
    Settings for LangGraph Checkpointer integration with PostgreSQL.

    This configuration enables LangGraph's memory persistence by storing conversation
    state and history in a PostgreSQL database. The setup uses a single PostgreSQL
    container that hosts multiple databases, including this one for LangGraph
    checkpointer and others for related services.

    Attributes:
        postgres_db (str): Postgres database name for LangGraph Checkpointer.
        postgres_user (str): PostgreSQL username.
        postgres_password (str): PostgreSQL password.
        postgres_host (str): PostgreSQL host address.
        postgres_port (int): PostgreSQL port number.
    """

    postgres_db: str = Field(
        alias="LANGGRAPH_CHECKPOINTER_POSTGRES_DB", default="langgraph_checkpointer"
    )
    postgres_user: str = Field(alias="POSTGRES_USER", default="postgres")
    postgres_password: str = Field(alias="POSTGRES_PASSWORD", default="password")
    postgres_host: str = Field(alias="POSTGRES_HOST", default="localhost")
    postgres_port: int = Field(alias="POSTGRES_PORT", default=5433)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        validate_by_alias=True,
    )

    @property
    def postgres_connection_string(self) -> str:
        """
        Get the PostgreSQL connection string for LangGraph Checkpointer.

        Returns:
            str: The connection string in the format postgresql://user:password@host:port/database
                  This connects to the shared PostgreSQL container hosting multiple databases.
        """
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"


class UserDatabaseSettings(BaseSettings):
    """
    Settings for User Database integration with PostgreSQL.

    This configuration enables user profile data persistence by storing user
    profiles and related data in a PostgreSQL database.

    Attributes:
        postgres_db (str): Postgres database name for user data.
        postgres_user (str): PostgreSQL username.
        postgres_password (str): PostgreSQL password.
        postgres_host (str): PostgreSQL host address.
        postgres_port (int): PostgreSQL port number.
    """

    postgres_db: str = Field(alias="USER_POSTGRES_DB", default="user_data")
    postgres_user: str = Field(alias="POSTGRES_USER", default="postgres")
    postgres_password: str = Field(alias="POSTGRES_PASSWORD", default="password")
    postgres_host: str = Field(alias="POSTGRES_HOST", default="localhost")
    postgres_port: int = Field(alias="POSTGRES_PORT", default=5433)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        validate_by_alias=True,
    )

    @property
    def postgres_connection_string(self) -> str:
        """
        Get the PostgreSQL connection string for user database.

        Returns:
            str: The connection string in the format postgresql://user:password@host:port/database
        """
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"


class Settings(BaseSettings):
    """
    Main settings class that holds all application settings.

    Attributes:
        app (CorsSettings): Instance of CorsSettings containing application server settings.
        yandex_gpt (YandexGPTSettings): Instance of YandexGPTSettings containing
            Yandex GPT API settings.
        yandex_embedder (YandexEmbedderSettings): Instance of YandexEmbedderSettings
            containing Yandex Embedder API settings.
        langfuse (LangfuseSettings): Instance of LangfuseSettings containing
            LangFuse API settings.
        qdrant (QdrantSettings): Instance of QdrantSettings containing Qdrant settings.
        neo4j (Neo4jSettings): Instance of Neo4jSettings containing Neo4j settings.
        mem0 (Mem0Settings): Instance of Mem0Settings containing Mem0 settings.
        langgraph_checkpointer (LanggraphCheckpointerSettings): Instance of
            LanggraphCheckpointerSettings containing LangGraph Checkpointer settings.
        user_database (UserDatabaseSettings): Instance of UserDatabaseSettings containing
            user database settings.
    """

    cors: CORSSettings = CORSSettings()
    yandex_gpt: YandexGPTSettings = YandexGPTSettings()
    yandex_embedder: YandexEmbedderSettings = YandexEmbedderSettings()
    langfuse: LangfuseSettings = LangfuseSettings()
    qdrant: QdrantSettings = QdrantSettings()
    neo4j: Neo4jSettings = Neo4jSettings()
    mem0: Mem0Settings = Mem0Settings()
    langgraph_checkpointer: LanggraphCheckpointerSettings = LanggraphCheckpointerSettings()
    user_database: UserDatabaseSettings = UserDatabaseSettings()


# Singleton instance of Settings
settings = Settings()


__all__ = ["settings"]

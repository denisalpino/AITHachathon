"""
Main FastAPI application module.

This module sets up the FastAPI application with lifespan management,
logging, and API endpoints.
"""

import json
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.tools.structured import StructuredTool
from langchain_openai import ChatOpenAI
from langfuse._client.client import Langfuse
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.postgres.aio import AsyncConnectionPool, AsyncPostgresSaver
from langgraph.prebuilt import create_react_agent
from langgraph_supervisor import create_supervisor
from ai.agents.user_profile_updater import user_profile_updater_agent
from ai.agents.user_questionnaire_agent import user_questionnaire_agent_prompt_template
from ai.llm import llm
from models.user_profile import UserProfile
from ai.state.start_questionnaire_state import StartQuestionnaireState

# Add parent directory to sys.path for local imports
sys.path.insert(0, "..")

from core.logging import setup_logger
from core.settings import settings


# TODO: Move all agent-related code to a separate module
async def sum_two_integers(a: int, b: int) -> int:
    """Sum up two integers and return the result."""
    return a + b


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan context manager for FastAPI application.

    Handles startup and shutdown events.
    """
    global logger
    global settings

    # Setup logging
    logger = await setup_logger(__name__)
    app.state.logger = logger

    # Startup
    await app.state.logger.info("Starting up application...")

    # Initialize LangFuse for tracing and monitoring
    await app.state.logger.info("Initializing LangFuse client for tracing...")
    app.state.langfuse_client = Langfuse(
        public_key=settings.langfuse.public_key,
        secret_key=settings.langfuse.secret_key,
        host=settings.langfuse.base_url,
        tracing_enabled=settings.langfuse.enabled,
    )
    app.state.langfuse_callback_handler = CallbackHandler(
        public_key=settings.langfuse.public_key,
    )

    # Initialize agentic components
    await app.state.logger.info("Setting up PostgreSQL checkpointer for memory persistence...")
    async with AsyncConnectionPool(
        conninfo=settings.langgraph_checkpointer.postgres_connection_string,
        kwargs={"autocommit": True},
    ) as pool:
        postgres_saver = AsyncPostgresSaver(pool)
        await postgres_saver.setup()

        # Set up the base language model (YandexGPT)
        await app.state.logger.info("Setting up base YandexGPT wrapper...")
        llm = ChatOpenAI(
            api_key=settings.yandex_gpt.api_key,
            base_url=settings.yandex_gpt.base_url,
            model_name=settings.yandex_gpt.model_name,
        )

        # Set up the base agent with tools and memory
        await app.state.logger.info("Setting up base agent...")
        base_agent_tools = [
            StructuredTool.from_function(
                name=sum_two_integers.__name__,
                description=sum_two_integers.__doc__,
                coroutine=sum_two_integers,  # Use coroutine for async execution
            )
        ]
        app.state.base_agent = create_react_agent(
            model=llm,
            tools=base_agent_tools,
            checkpointer=postgres_saver,  # Enables memory across interactions
        )

        app.state.questionnaire_finalizer_agent = create_supervisor(
            model=llm,
            agents=[user_profile_updater_agent],
            prompt=user_questionnaire_agent_prompt_template,
            state_schema=StartQuestionnaireState,
            add_handoff_messages=False,
        ).compile(
            checkpointer=postgres_saver,
        )

        # Finalize startup
        await app.state.logger.info("Application startup complete!")
        yield

    # Shutdown
    await app.state.logger.info("Application shutdown")
    await app.state.logger.shutdown()


# Initialize FastAPI application with lifespan management
app = FastAPI(lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors.origins,
    allow_credentials=settings.cors.allow_credentials,
    allow_methods=settings.cors.allow_methods,
    allow_headers=settings.cors.allow_headers,
)


@app.post("/chat_base_agent")
async def chat_base_agent(message: str, thread_id: str, user_id: str) -> StreamingResponse:
    """Chat with the base agent."""
    logger = app.state.logger
    await logger.info(f"Received chat message: {message}")

    # Prepare inputs and configuration for the agent call
    inputs = {"messages": [{"role": "user", "content": message}]}
    config = {
        "configurable": {"thread_id": thread_id, "user_id": user_id},
        "callbacks": [app.state.langfuse_callback_handler],
        "run_name": "process-base-agent-chat-message",
        "metadata": {
            "langfuse_session_id": thread_id,
            "langfuse_user_id": user_id,
            "langfuse_tags": ["chat", "fastapi", "base_agent"],
        },
    }

    async def generate():
        # Stream events from the agent call
        async for event in app.state.base_agent.astream(
            inputs,
            config=config,
            stream_mode="messages",
        ):
            await logger.debug(event)
            # Serialize the event
            message_obj = event[0]
            metadata = event[1]
            message_dict = message_obj.dict() if hasattr(message_obj, "dict") else str(message_obj)
            # Yield as newline-delimited JSON
            yield json.dumps({"message": message_dict, "metadata": metadata}) + "\n"

    return StreamingResponse(generate(), media_type="application/x-ndjson")


@app.post("/chat_start_questionnaire_finalizer")
async def chat_start_questionnaire_finalizer(message: str, thread_id: str, user_id: str) -> StreamingResponse:
    """Chat with the questionnaire finalizer agent."""
    logger = app.state.logger
    await logger.info(f"Received questionnaire finalizer chat message: {message}")

    # Prepare inputs and configuration for the agent call
    inputs = {
        "messages": [{"role": "user", "content": message}],
        "user_profile": {
            "soft_skills": [],
            "hard_skills": [],
            "tools": [],
        },
    }
    config = {
        "configurable": {"thread_id": thread_id, "user_id": user_id},
        "callbacks": [app.state.langfuse_callback_handler],
        "run_name": "process-questionnaire-finalizer-chat-message",
        "metadata": {
            "langfuse_session_id": thread_id,
            "langfuse_user_id": user_id,
            "langfuse_tags": ["chat", "fastapi", "questionnaire_finalizer"],
        },
    }

    async def generate():
        # Stream events from the agent call
        async for event in app.state.questionnaire_finalizer_agent.astream(
            inputs,
            context={"user_profile": {
                "soft_skills": [],
                "hard_skills": [],
                "tools": [],
            }},
            config=config,
            stream_mode="messages",
        ):
            await logger.info(event)
            # Serialize the event
            message_obj = event[0]
            metadata = event[1]
            message_dict = message_obj.dict() if hasattr(message_obj, "dict") else str(message_obj)
            # Yield as newline-delimited JSON
            yield json.dumps({"message": message_dict, "metadata": metadata}) + "\n"

    return StreamingResponse(generate(), media_type="application/x-ndjson")


@app.post("/process_resume")
async def process_resume(resume: UploadFile = File(...)):
    """Process uploaded resume PDF and extract information."""
    logger = app.state.logger
    await logger.info(f"Received resume upload: {resume.filename}")

    try:
        # Read the PDF content
        content = await resume.read()

        # Try to extract text, but handle binary data gracefully
        try:
            pdf_text = content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                pdf_text = content.decode('latin-1')
            except UnicodeDecodeError:
                pdf_text = f"Binary PDF content ({len(content)} bytes)"

        await logger.info(f"Extracted PDF text: {pdf_text[:500]}...")  # Log first 500 chars

        # Mock response - in real implementation, this would extract actual fields
        # For now, simulate partial extraction
        response = {
            "extractedFields": ["name", "email"],  # Fields that were extracted
            "missingFields": ["phone", "experience", "skills"],  # Fields that need to be filled
            "isFull": False  # Whether all required fields are extracted
        }

        return response

    except Exception as e:
        await logger.error(f"Error processing resume: {str(e)}")
        return {"error": "Failed to process resume", "extractedFields": [], "missingFields": ["all"], "isFull": False}


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {"message": "Backend API is running"}

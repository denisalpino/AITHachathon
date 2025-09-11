"""
Main FastAPI application module.

This module sets up the FastAPI application with lifespan management,
logging, and API endpoints.
"""

import json
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import pdfplumber  # Added for PDF text extraction
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.tools.structured import StructuredTool
from langchain_openai import ChatOpenAI
from langfuse._client.client import Langfuse
from langgraph.checkpoint.postgres.aio import AsyncConnectionPool, AsyncPostgresSaver
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from ai.agentic.cv_builder import user_cv_builder
from ai.agentic.onboarding import onboarding_prompt_template, onboarding_tools, OnboardingState
from ai.llm import llm

# Add parent directory to sys.path for local imports
sys.path.insert(0, "..")

from core.logging import setup_logger
from core.settings import settings

# Global in-memory storage for users
users = {}


# TODO: Move all agent-related code to a separate module


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan context manager for FastAPI application.

    Handles startup and shutdown events.
    """
    # Setup logging
    app.state.logger = await setup_logger(__name__)

    # Startup
    await app.state.logger.info("Starting up application...")

    # Initialize LangFuse for tracing and monitoring
    await app.state.logger.info("Initializing LangFuse client for tracing...")
    app.state.langfuse_client = Langfuse(
        public_key=settings.ai.langfuse.public_key,
        secret_key=settings.ai.langfuse.secret_key,
        host=settings.ai.langfuse.base_url,
        tracing_enabled=settings.ai.langfuse.enabled,
    )
    app.state.langfuse_callback_handler = CallbackHandler(
        public_key=settings.ai.langfuse.public_key,
    )

    # Initialize agentic components
    await app.state.logger.info("Setting up PostgreSQL checkpointer for memory persistence...")
    async with AsyncConnectionPool(
        conninfo=settings.ai.langgraph_checkpointer.connection_string,
        kwargs={"autocommit": True},
    ) as pool:
        postgres_saver = AsyncPostgresSaver(pool)
        await postgres_saver.setup()

        # Set up the base language model (YandexGPT)
        await app.state.logger.info("Setting up base YandexGPT wrapper...")
        llm = ChatOpenAI(
            api_key=settings.ai.yandex_gpt.api_key,
            base_url=settings.ai.yandex_gpt.base_url,
            model_name=settings.ai.yandex_gpt.model_name,
        )

        # Set up CV builder agent
        await app.state.logger.info("Setting up CV builder agent...")
        app.state.cv_builder = user_cv_builder.compile()

        # Set up onboarding agent
        await app.state.logger.info("Setting up onboarding agent...")
        app.state.onboarding = create_react_agent(
            model=llm,
            tools=onboarding_tools,
            prompt=onboarding_prompt_template,
            state_schema=OnboardingState,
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
    allow_origins=settings.app.cors.origins,
    allow_credentials=settings.app.cors.allow_credentials,
    allow_methods=settings.app.cors.allow_methods,
    allow_headers=settings.app.cors.allow_headers,
)


@app.post("/init_user")
async def init_user(user_id: str):
    """Initialize a user if they don't exist."""
    logger = app.state.logger
    await logger.info(f"Initializing user: {user_id}")

    if user_id not in users:
        users[user_id] = {"user_id": user_id, "profile": {}}

    return {
        "success": True,
        "user_id": user_id,
        "message": "User initialized successfully",
    }


@app.get("/user_profile/{user_id}")
async def get_user_profile(user_id: str):
    """Get user profile by user_id."""
    logger = app.state.logger
    await logger.info(f"Getting user profile for: {user_id}")

    if user_id not in users:
        users[user_id] = {
            "user_id": user_id,
            "profile": {
                "hard_skills": [],
                "soft_skills": [],
                "tools": [],
                "achievements": [],
                "education": [],
                "portfolio": [],
                "experience": [],
            }
        }

    profile_data = users[user_id]["profile"]
    profile_data["user_id"] = user_id

    return {"success": True, "profile": profile_data}


@app.post("/process_resume")
async def process_resume(resume: UploadFile = File(...)):
    """Process uploaded resume PDF and extract information."""
    logger = app.state.logger
    await logger.info(f"Received resume upload: {resume.filename}")

    try:
        # Extract text from PDF using pdfplumber
        with pdfplumber.open(resume.file) as pdf:
            pdf_text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pdf_text += page_text + "\n"

        await logger.info(f"Extracted PDF text: {pdf_text[:500]}...")  # Log first 500 chars

        # Use CV builder agent to extract structured data
        result = await app.state.cv_builder.ainvoke({
            "text": pdf_text,
            "iterations_left": 3
        })

        cv = result.get("cv")
        if cv:
            # Return the extracted CV
            response = {
                "cv": cv.model_dump(),
                "isFull": True,  # Assume full if extracted
                "extractedFields": list(cv.model_dump().keys()),
                "missingFields": []
            }
        else:
            response = {
                "error": "Failed to extract CV",
                "extractedFields": [],
                "missingFields": ["all"],
                "isFull": False,
            }

        return response

    except Exception as e:
        await logger.error(f"Error processing resume: {str(e)}")
        return {
            "error": "Failed to process resume",
            "extractedFields": [],
            "missingFields": ["all"],
            "isFull": False,
        }


@app.post("/chat/onboarding")
async def chat_onboarding(message: str, thread_id: str, user_id: str) -> StreamingResponse:
    """Chat with the onboarding agent."""
    logger = app.state.logger
    await logger.info(f"Received onboarding chat message: {message}")

    # Prepare inputs and configuration for the agent call
    inputs = {
        "messages": [{"role": "user", "content": message}],
        "user_id": user_id,
    }
    config = {
        "configurable": {"thread_id": thread_id, "user_id": user_id},
        "callbacks": [app.state.langfuse_callback_handler],
        "run_name": "process-onboarding-chat-message",
        "metadata": {
            "langfuse_session_id": thread_id,
            "langfuse_user_id": user_id,
            "langfuse_tags": ["chat", "fastapi", "onboarding"],
        },
    }

    async def generate():
        # Stream events from the agent call
        async for event in app.state.onboarding.astream(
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

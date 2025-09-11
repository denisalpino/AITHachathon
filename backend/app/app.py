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
from ai.agentic.agents.user_profile_updater import user_profile_updater_agent
from ai.agentic.agents.user_questionnaire_agent import user_questionnaire_agent_prompt_template
from ai.llm import llm
from models.user_profile import UserProfile
from ai.state.start_questionnaire_state import StartQuestionnaireState
from database import create_tables, init_user_if_not_exists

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

    # Initialize database tables
    await app.state.logger.info("Creating database tables...")
    create_tables()
    await app.state.logger.info("Database tables created successfully")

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
            output_mode="last_message",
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
async def chat_start_questionnaire_finalizer(
    message: str, thread_id: str, user_id: str
) -> StreamingResponse:
    """Chat with the questionnaire finalizer agent."""
    logger = app.state.logger
    await logger.info(f"Received questionnaire finalizer chat message: {message}")

    # Initialize user if not exists
    try:
        from database import SessionLocal

        db = SessionLocal()
        try:
            init_user_if_not_exists(db, user_id)
        finally:
            db.close()
    except Exception as e:
        await logger.error(f"Error initializing user: {str(e)}")

    # Prepare inputs and configuration for the agent call
    inputs = {
        "messages": [{"role": "user", "content": message}],
        "user_profile": {
            "soft_skills": [],
            "hard_skills": [],
            "tools": [],
        },
        "user_id": user_id,  # Pass user_id to the agent context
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
            context={
                "user_profile": {
                    "soft_skills": [],
                    "hard_skills": [],
                    "tools": [],
                },
                "user_id": user_id,  # Pass user_id in context
            },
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
            pdf_text = content.decode("utf-8")
        except UnicodeDecodeError:
            try:
                pdf_text = content.decode("latin-1")
            except UnicodeDecodeError:
                pdf_text = f"Binary PDF content ({len(content)} bytes)"

        await logger.info(f"Extracted PDF text: {pdf_text[:500]}...")  # Log first 500 chars

        # Mock response - in real implementation, this would extract actual fields
        # For now, simulate partial extraction
        response = {
            "extractedFields": ["name", "email"],  # Fields that were extracted
            "missingFields": ["phone", "experience", "skills"],  # Fields that need to be filled
            "isFull": False,  # Whether all required fields are extracted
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


@app.post("/init_user")
async def init_user(user_id: str):
    """Initialize a user if they don't exist."""
    logger = app.state.logger
    await logger.info(f"Initializing user: {user_id}")

    try:
        from database import SessionLocal

        db = SessionLocal()
        try:
            user = init_user_if_not_exists(db, user_id)
            return {
                "success": True,
                "user_id": user.user_id,
                "message": "User initialized successfully",
            }
        finally:
            db.close()
    except Exception as e:
        await logger.error(f"Error initializing user: {str(e)}")
        return {"success": False, "error": str(e)}


@app.get("/user_profile/{user_id}")
async def get_user_profile(user_id: str):
    """Get user profile by user_id."""
    logger = app.state.logger
    await logger.info(f"Getting user profile for: {user_id}")

    try:
        from database import SessionLocal, get_or_create_user_profile

        db = SessionLocal()
        try:
            profile = get_or_create_user_profile(db, user_id)

            # Convert to dict for response
            profile_data = {
                "user_id": user_id,
                "hard_skills": [{"name": skill.name} for skill in profile.hard_skills],
                "soft_skills": [{"name": skill.name} for skill in profile.soft_skills],
                "tools": [{"name": tool.name} for tool in profile.tools],
                "achievements": [
                    {"title": ach.title, "description": ach.description}
                    for ach in profile.achievements
                ],
                "education": [
                    {
                        "institution": edu.institution,
                        "program": edu.program,
                        "level": edu.level,
                        "start_date": edu.start_date,
                        "end_date": edu.end_date,
                        "gpa": edu.gpa,
                        "key_subjects": edu.key_subjects,
                    }
                    for edu in profile.educations
                ],
                "portfolio": [
                    {
                        "name": proj.name,
                        "description": proj.description,
                        "responsibilities": proj.responsibilities,
                        "results": proj.results,
                        "grade": proj.grade,
                        "start_date": proj.start_date,
                        "end_date": proj.end_date,
                        "format": proj.format,
                    }
                    for proj in profile.projects
                ],
                "experience": [
                    {
                        "company": job.company,
                        "position": job.position,
                        "responsibilities": job.responsibilities,
                        "results": job.results,
                        "grade": job.grade,
                        "start_date": job.start_date,
                        "end_date": job.end_date,
                        "format": job.format,
                        "country": job.country,
                        "city": job.city,
                    }
                    for job in profile.jobs
                ],
            }

            return {"success": True, "profile": profile_data}
        finally:
            db.close()
    except Exception as e:
        await logger.error(f"Error getting user profile: {str(e)}")
        return {"success": False, "error": str(e)}


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {"message": "Backend API is running"}

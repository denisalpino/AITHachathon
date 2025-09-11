"""
Main FastAPI application module.

This module sets up the FastAPI application with lifespan management,
logging, and API endpoints.
"""

import json
import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Dict

import pdfplumber  # Added for PDF text extraction
from pydantic import BaseModel
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.tools.structured import StructuredTool
from langchain_openai import ChatOpenAI
from langfuse._client.client import Langfuse
from langgraph.checkpoint.postgres.aio import AsyncConnectionPool, AsyncPostgresSaver
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

# Add parent directory to sys.path for local imports
sys.path.insert(0, "..")

from core.logging import setup_logger
from core.settings import settings
from ai.agentic.cv_builder import extract_user_cv_from_context
from ai.agentic.onboarding import onboarding_prompt_template, onboarding_tools, OnboardingState, set_users_storage
from data.models.user.user import UserCV, User

# Global in-memory storage for users
users: Dict[str, User] = {}

# Define required fields for CV completeness
REQUIRED_FIELDS = [
    "skills",
    "skills.hard_skills",
    "skills.soft_skills",
    "drivers",
    "drivers.goal",
    "preferences",
    "preferences.job"
]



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

    # Initialize LangFuse for tracing the UserCV."and monitoring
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

        # Set up onboarding agent
        await app.state.logger.info("Setting up onboarding agent...")
        # Set the users storage for the onboarding module
        set_users_storage(users)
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
        users[user_id] = User()

        return {
            "success": True,
            "user_id": user_id,
            "message": "User initialized successfully",
        }
    
    else:
        return {
            "success": False,
            "user_id": user_id,
            "message": "User already exists",
        }


@app.get("/user/{user_id}")
async def get_user_profile(user_id: str):
    """Get user profile by user_id."""
    logger = app.state.logger
    await logger.info(f"Getting user profile for: {user_id}")

    if user_id not in users:
        return {
            "success": False,
            "message": "User not found",
        }

    user = users[user_id]
    user_data = user.model_dump()

    # Calculate completeness if CV exists
    completeness_data = None
    all_fields_data = None
    if user.cv:
        overall_completeness = await get_object_completeness(user.cv)
        required_completeness = await get_required_field_completeness(user.cv)
        all_fields_status = await get_all_field_status(user.cv)
        completeness_data = {
            **overall_completeness,
            **required_completeness,
        }
        all_fields_data = all_fields_status

    return {
        "success": True,
        "user_id": user_id,
        "user_data": user_data,
        "completeness": completeness_data,
        "all_fields": all_fields_data,
    }


async def get_object_completeness(object: BaseModel) -> dict:
    """
    Get object completeness by counting non-None fields recursively.
    Simplified version that just uses the model structure to determine what fields exist.
    """

    def _count_filled_fields(obj: BaseModel) -> int:
        """Recursively count non-None fields in the model."""
        count = 0
        for field_name, field_info in obj.model_fields.items():
            value = getattr(obj, field_name)
            if value is not None:
                if isinstance(value, list):
                    if value:  # Non-empty list
                        count += 1  # Count the list field itself
                elif isinstance(value, BaseModel):
                    # For nested models, recursively count filled sub-fields
                    count += _count_filled_fields(value)
                else:
                    # For other types, count if not None
                    count += 1
        return count

    def _count_total_fields(obj: BaseModel) -> int:
        """Count total fields in the model structure."""
        count = 0
        for field_name, field_info in obj.model_fields.items():
            count += 1
            value = getattr(obj, field_name)
            if isinstance(value, BaseModel):
                count += _count_total_fields(value)
        return count

    total_fields = _count_total_fields(object)
    filled_fields = _count_filled_fields(object)
    overall_completeness = filled_fields / total_fields if total_fields > 0 else 0

    return {
        "total_fields": total_fields,
        "filled_fields": filled_fields,
        "overall_completeness": overall_completeness,
    }


async def get_required_field_completeness(cv: UserCV) -> dict:
    """
    Calculate completeness specifically for required fields.
    Returns detailed information about required field status.
    """
    required_presented = []
    required_missing = []

    # Check skills
    if cv.skills:
        required_presented.append("skills")
        if cv.skills.hard_skills and len(cv.skills.hard_skills) > 0:
            required_presented.append("skills.hard_skills")
        else:
            required_missing.append("skills.hard_skills")

        if cv.skills.soft_skills and len(cv.skills.soft_skills) > 0:
            required_presented.append("skills.soft_skills")
        else:
            required_missing.append("skills.soft_skills")
    else:
        required_missing.extend(["skills", "skills.hard_skills", "skills.soft_skills"])

    # Check drivers
    if cv.drivers:
        required_presented.append("drivers")
        if cv.drivers.goal:
            required_presented.append("drivers.goal")
        else:
            required_missing.append("drivers.goal")
    else:
        required_missing.extend(["drivers", "drivers.goal"])

    # Check preferences
    if cv.preferences:
        required_presented.append("preferences")
        if cv.preferences.job:
            required_presented.append("preferences.job")
        else:
            required_missing.append("preferences.job")
    else:
        required_missing.extend(["preferences", "preferences.job"])

    # Calculate required completeness
    required_completeness = len(required_presented) / len(REQUIRED_FIELDS)

    return {
        "required_fields": REQUIRED_FIELDS,
        "required_presented": required_presented,
        "required_missing": required_missing,
        "required_completeness": required_completeness,
        "all_required_complete": len(required_missing) == 0,
    }


async def get_all_field_status(cv: UserCV) -> dict:
    """
    Get comprehensive status of all possible fields in the CV.
    Returns extracted and missing fields with required field indicators.
    """
    extracted_fields = []
    missing_fields = []

    # Define all possible fields with their required status
    ALL_FIELDS = {
        "skills": {"required": True, "description": "Skills section"},
        "skills.hard_skills": {"required": True, "description": "Hard skills"},
        "skills.soft_skills": {"required": True, "description": "Soft skills"},
        "skills.tools": {"required": False, "description": "Tools and technologies"},
        "skills.languages": {"required": False, "description": "Languages"},
        "skills_and_experience_confirmation": {"required": False, "description": "Skills and experience confirmation"},
        "drivers": {"required": True, "description": "Personal drivers and motivation"},
        "drivers.goal": {"required": True, "description": "Personal goal"},
        "drivers.dream": {"required": False, "description": "Personal dream"},
        "drivers.interests": {"required": False, "description": "Interests and hobbies"},
        "preferences": {"required": True, "description": "Job preferences"},
        "preferences.job": {"required": True, "description": "Job preferences"},
        "preferences.job.grade": {"required": False, "description": "Job grade/level"},
        "preferences.job.format": {"required": False, "description": "Work format"},
        "preferences.job.type": {"required": False, "description": "Job type"},
        "preferences.job.salary_from": {"required": False, "description": "Minimum salary"},
        "preferences.job.salary_to": {"required": False, "description": "Maximum salary"},
        "preferences.job.salary_unit": {"required": False, "description": "Salary currency"},
        "preferences.job.locations": {"required": False, "description": "Preferred locations"},
        "preferences.job.industries": {"required": False, "description": "Preferred industries"},
        "preferences.job.segments": {"required": False, "description": "Business segments"},
        "preferences.job.company_size": {"required": False, "description": "Company size"},
        "preferences.job.schedule": {"required": False, "description": "Work schedule"},
        "preferences.education": {"required": False, "description": "Education preferences"},
        "preferences.education.formats": {"required": False, "description": "Education formats"},
        "preferences.education.topics": {"required": False, "description": "Education topics"},
        "preferences.education.providers": {"required": False, "description": "Education providers"},
        "preferences.education.duration_weeks_from": {"required": False, "description": "Min education duration"},
        "preferences.education.duration_weeks_to": {"required": False, "description": "Max education duration"},
        "preferences.education.price_from": {"required": False, "description": "Min education price"},
        "preferences.education.price_to": {"required": False, "description": "Max education price"},
        "preferences.education.price_unit": {"required": False, "description": "Education price currency"},
        "preferences.education.certificates_required": {"required": False, "description": "Certificates required"},
    }

    # Check skills section
    if cv.skills:
        extracted_fields.append({"field": "skills", "required": True, "description": "Skills section"})

        if cv.skills.hard_skills and len(cv.skills.hard_skills) > 0:
            extracted_fields.append({"field": "skills.hard_skills", "required": True, "description": "Hard skills"})
        else:
            missing_fields.append({"field": "skills.hard_skills", "required": True, "description": "Hard skills"})

        if cv.skills.soft_skills and len(cv.skills.soft_skills) > 0:
            extracted_fields.append({"field": "skills.soft_skills", "required": True, "description": "Soft skills"})
        else:
            missing_fields.append({"field": "skills.soft_skills", "required": True, "description": "Soft skills"})

        if cv.skills.tools and len(cv.skills.tools) > 0:
            extracted_fields.append({"field": "skills.tools", "required": False, "description": "Tools and technologies"})
        else:
            missing_fields.append({"field": "skills.tools", "required": False, "description": "Tools and technologies"})

        if cv.skills.languages and len(cv.skills.languages) > 0:
            extracted_fields.append({"field": "skills.languages", "required": False, "description": "Languages"})
        else:
            missing_fields.append({"field": "skills.languages", "required": False, "description": "Languages"})
    else:
        missing_fields.extend([
            {"field": "skills", "required": True, "description": "Skills section"},
            {"field": "skills.hard_skills", "required": True, "description": "Hard skills"},
            {"field": "skills.soft_skills", "required": True, "description": "Soft skills"},
            {"field": "skills.tools", "required": False, "description": "Tools and technologies"},
            {"field": "skills.languages", "required": False, "description": "Languages"}
        ])

    # Check skills and experience confirmation
    if cv.skills_and_experience_confirmation:
        extracted_fields.append({"field": "skills_and_experience_confirmation", "required": False, "description": "Skills and experience confirmation"})
    else:
        missing_fields.append({"field": "skills_and_experience_confirmation", "required": False, "description": "Skills and experience confirmation"})

    # Check drivers section
    if cv.drivers:
        extracted_fields.append({"field": "drivers", "required": True, "description": "Personal drivers and motivation"})

        if cv.drivers.goal:
            extracted_fields.append({"field": "drivers.goal", "required": True, "description": "Personal goal"})
        else:
            missing_fields.append({"field": "drivers.goal", "required": True, "description": "Personal goal"})

        if cv.drivers.dream:
            extracted_fields.append({"field": "drivers.dream", "required": False, "description": "Personal dream"})
        else:
            missing_fields.append({"field": "drivers.dream", "required": False, "description": "Personal dream"})

        if cv.drivers.interests and len(cv.drivers.interests) > 0:
            extracted_fields.append({"field": "drivers.interests", "required": False, "description": "Interests and hobbies"})
        else:
            missing_fields.append({"field": "drivers.interests", "required": False, "description": "Interests and hobbies"})
    else:
        missing_fields.extend([
            {"field": "drivers", "required": True, "description": "Personal drivers and motivation"},
            {"field": "drivers.goal", "required": True, "description": "Personal goal"},
            {"field": "drivers.dream", "required": False, "description": "Personal dream"},
            {"field": "drivers.interests", "required": False, "description": "Interests and hobbies"}
        ])

    # Check preferences section
    if cv.preferences:
        extracted_fields.append({"field": "preferences", "required": True, "description": "Job preferences"})

        if cv.preferences.job:
            extracted_fields.append({"field": "preferences.job", "required": True, "description": "Job preferences"})

            # Check job preferences sub-fields
            job_prefs = [
                ("grade", "Job grade/level"),
                ("format", "Work format"),
                ("type", "Job type"),
                ("salary_from", "Minimum salary"),
                ("salary_to", "Maximum salary"),
                ("salary_unit", "Salary currency"),
                ("locations", "Preferred locations"),
                ("industries", "Preferred industries"),
                ("segments", "Business segments"),
                ("company_size", "Company size"),
                ("schedule", "Work schedule")
            ]

            for field, desc in job_prefs:
                value = getattr(cv.preferences.job, field, None)
                if value is not None and (not isinstance(value, list) or len(value) > 0):
                    extracted_fields.append({"field": f"preferences.job.{field}", "required": False, "description": desc})
                else:
                    missing_fields.append({"field": f"preferences.job.{field}", "required": False, "description": desc})

        else:
            missing_fields.append({"field": "preferences.job", "required": True, "description": "Job preferences"})
            # Add all job sub-fields as missing
            job_subfields = [
                ("grade", "Job grade/level"),
                ("format", "Work format"),
                ("type", "Job type"),
                ("salary_from", "Minimum salary"),
                ("salary_to", "Maximum salary"),
                ("salary_unit", "Salary currency"),
                ("locations", "Preferred locations"),
                ("industries", "Preferred industries"),
                ("segments", "Business segments"),
                ("company_size", "Company size"),
                ("schedule", "Work schedule")
            ]
            for field, desc in job_subfields:
                missing_fields.append({"field": f"preferences.job.{field}", "required": False, "description": desc})

        if cv.preferences.education:
            extracted_fields.append({"field": "preferences.education", "required": False, "description": "Education preferences"})

            # Check education preferences sub-fields
            edu_prefs = [
                ("formats", "Education formats"),
                ("topics", "Education topics"),
                ("providers", "Education providers"),
                ("duration_weeks_from", "Min education duration"),
                ("duration_weeks_to", "Max education duration"),
                ("price_from", "Min education price"),
                ("price_to", "Max education price"),
                ("price_unit", "Education price currency"),
                ("certificates_required", "Certificates required")
            ]

            for field, desc in edu_prefs:
                value = getattr(cv.preferences.education, field, None)
                if value is not None and (not isinstance(value, list) or len(value) > 0):
                    extracted_fields.append({"field": f"preferences.education.{field}", "required": False, "description": desc})
                else:
                    missing_fields.append({"field": f"preferences.education.{field}", "required": False, "description": desc})

        else:
            missing_fields.append({"field": "preferences.education", "required": False, "description": "Education preferences"})
            # Add all education sub-fields as missing
            edu_subfields = [
                ("formats", "Education formats"),
                ("topics", "Education topics"),
                ("providers", "Education providers"),
                ("duration_weeks_from", "Min education duration"),
                ("duration_weeks_to", "Max education duration"),
                ("price_from", "Min education price"),
                ("price_to", "Max education price"),
                ("price_unit", "Education price currency"),
                ("certificates_required", "Certificates required")
            ]
            for field, desc in edu_subfields:
                missing_fields.append({"field": f"preferences.education.{field}", "required": False, "description": desc})

    else:
        missing_fields.extend([
            {"field": "preferences", "required": True, "description": "Job preferences"},
            {"field": "preferences.job", "required": True, "description": "Job preferences"},
            {"field": "preferences.education", "required": False, "description": "Education preferences"}
        ])

    # Ensure consistency: extracted + missing should equal total
    actual_total = len(extracted_fields) + len(missing_fields)

    return {
        "extracted_fields": extracted_fields,
        "missing_fields": missing_fields,
        "total_fields": actual_total,  # Use actual count instead of predefined
        "total_extracted": len(extracted_fields),
        "total_missing": len(missing_fields)
    }


@app.post("/process_resume")
async def process_resume(user_id: str, resume: UploadFile = File(...)):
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
        cv = await extract_user_cv_from_context(pdf_text)
        users[user_id].cv = cv  # Store CV in user profile

        presented_fields_info = await get_object_completeness(cv)
        required_completeness = await get_required_field_completeness(cv)
        all_field_status = await get_all_field_status(cv)

        response = {
            "success": True,
            "totalFields": presented_fields_info["total_fields"],
            "filledFields": presented_fields_info["filled_fields"],
            "overallCompleteness": presented_fields_info["overall_completeness"],
            "isFull": presented_fields_info["overall_completeness"] == 1.0,
            "requiredCompleteness": required_completeness["required_completeness"],
            "requiredFields": required_completeness["required_fields"],
            "requiredPresented": required_completeness["required_presented"],
            "requiredMissing": required_completeness["required_missing"],
            "allRequiredComplete": required_completeness["all_required_complete"],
            "allFields": all_field_status,
            "cv": cv.model_dump(),
        }

        return response

    except Exception as e:
        await logger.error(f"Error processing resume: {e}")
        return {
            "success": False,
            "message": f"Error processing resume: {e}",
        }


@app.post("/chat/onboarding")
async def chat_onboarding(message: str = Form(...), thread_id: str = Form(...), user_id: str = Form(...)) -> StreamingResponse:
    """Chat with the onboarding agent."""
    logger = app.state.logger
    await logger.info(f"Received onboarding chat message: {message}")

    # Prepare inputs and configuration for the agent call
    # Get current CV if user exists
    current_cv = None
    missing_fields = []
    required_missing_fields = []

    if user_id in users and users[user_id].cv:
        user_cv = users[user_id].cv
        current_cv = user_cv.model_dump()

        # Get completeness information
        completeness_info = await get_required_field_completeness(user_cv)
        all_fields_info = await get_all_field_status(user_cv)

        # Extract missing fields
        missing_fields = [field["field"] for field in all_fields_info["missing_fields"]]
        required_missing_fields = completeness_info["required_missing"]
    else:
        # If no CV, all required fields are missing
        required_missing_fields = REQUIRED_FIELDS.copy()
        missing_fields = REQUIRED_FIELDS.copy()

    inputs = {
        "messages": [{"role": "user", "content": message}],
        "user_id": user_id,
        "cv": current_cv if current_cv else "Профиль не создан",
        "cv_text": json.dumps(current_cv, indent=2) if current_cv else "Профиль не создан",
        "missing_fields": ", ".join(missing_fields) if missing_fields else "Нет пропущенных полей",
        "required_missing_fields": ", ".join(required_missing_fields) if required_missing_fields else "Все требуемые поля заполнены",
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

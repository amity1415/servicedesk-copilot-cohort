"""Opt-in reflection over authorized, versioned corpus data."""

from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field

from copilot.config import get_settings
from copilot.llm.client import LUNA_MODEL, ModelClient
from copilot.rag.reflection import reflect


class ReflectionInput(BaseModel):
    question: str = Field(min_length=1, max_length=500)


def register_reflection(app, retrieval, employee, identify, reflection_client=None):
    @app.post("/rag/reflect")
    def answer(body: ReflectionInput, actor: str = Depends(identify)):
        client = reflection_client
        if client is None:
            settings = get_settings()
            if (
                not settings.llm_api_key
                or not settings.llm_model
                or settings.llm_model == "offline"
            ):
                raise HTTPException(503, "Reflection needs a configured live model.")
            client = ModelClient(
                model=settings.llm_model,
                api_key=settings.llm_api_key.get_secret_value(),
                base_url=settings.llm_base_url,
                max_tokens=450,
                timeout=settings.request_timeout_s,
                attempts=1,
                json_response=settings.llm_model == LUNA_MODEL,
            )
        profile = employee(actor)
        question = body.question.casefold()
        os_name = "macos" if "mac" in question else "windows" if "windows" in question else None
        return reflect(
            getattr(retrieval, "retriever", retrieval),
            body.question,
            profile["role"],
            os_name,
            profile.get("region"),
            client,
        )

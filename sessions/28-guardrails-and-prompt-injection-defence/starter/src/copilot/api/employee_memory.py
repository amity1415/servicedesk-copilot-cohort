"""Employee-owned memory; it never supplies authorization."""

from fastapi import Depends, HTTPException
from pydantic import BaseModel, ConfigDict


class Preferences(BaseModel):
    model_config = ConfigDict(extra="forbid")

    consent: bool
    values: dict[str, str]


def register_memory(app, memory, identify, delete_legacy=None):
    @app.get("/memory")
    def read_preferences(actor: str = Depends(identify)):
        return {"preferences": memory.preferences(actor)}

    @app.put("/memory")
    def save(body: Preferences, actor: str = Depends(identify)):
        if not body.consent:
            raise HTTPException(422, "Explicit consent is required.")
        try:
            return {"preferences": memory.preferences(actor, body.values)}
        except ValueError as error:
            raise HTTPException(422, str(error)) from error

    @app.get("/memory/threads/{thread_id}")
    def context(thread_id: str, actor: str = Depends(identify)):
        return memory.context(actor, thread_id)

    @app.delete("/memory")
    def delete(actor: str = Depends(identify)):
        memory.delete(actor)
        if delete_legacy:
            delete_legacy(actor)
        return {"deleted": True}

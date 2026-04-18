from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(title="External Register API", version="1.0.0")

_REGISTRATIONS: dict[str, dict] = {}


class RegistrationRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    company: str | None = Field(default=None, max_length=80)


class RegistrationRecord(BaseModel):
    registration_id: str
    name: str
    email: EmailStr
    company: str | None = None
    created_at: str
    status: str = "registered"


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/register", response_model=RegistrationRecord)
async def register_user(payload: RegistrationRequest) -> RegistrationRecord:
    reg_id = str(uuid4())
    created_at = datetime.now(UTC).isoformat()

    record = RegistrationRecord(
        registration_id=reg_id,
        name=payload.name,
        email=payload.email,
        company=payload.company,
        created_at=created_at,
    )
    _REGISTRATIONS[reg_id] = record.model_dump()
    return record


@app.get("/registrations/{registration_id}", response_model=RegistrationRecord)
async def get_registration(registration_id: str) -> RegistrationRecord:
    record = _REGISTRATIONS.get(registration_id)
    if not record:
        raise HTTPException(status_code=404, detail="registration not found")
    return RegistrationRecord(**record)

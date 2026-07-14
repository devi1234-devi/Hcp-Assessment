from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum


class SentimentEnum(str, Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


# ─── HCP ────────────────────────────────────────────────────────────────────

class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    clinic: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    territory: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPOut(HCPBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Interaction ─────────────────────────────────────────────────────────────

class InteractionBase(BaseModel):
    hcp_id: int
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[str]] = []
    samples_distributed: Optional[List[str]] = []
    sentiment: Optional[SentimentEnum] = SentimentEnum.neutral
    outcomes: Optional[str] = None
    raw_chat_input: Optional[str] = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[str]] = None
    samples_distributed: Optional[List[str]] = None
    sentiment: Optional[SentimentEnum] = None
    outcomes: Optional[str] = None


class InteractionOut(InteractionBase):
    id: int
    ai_summary: Optional[str] = None
    logged_by: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ─── FollowUp ────────────────────────────────────────────────────────────────

class FollowUpCreate(BaseModel):
    hcp_id: int
    interaction_id: Optional[int] = None
    action: str
    due_date: Optional[datetime] = None


class FollowUpOut(FollowUpCreate):
    id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Material ────────────────────────────────────────────────────────────────

class MaterialOut(BaseModel):
    id: int
    name: str
    category: Optional[str] = None
    product: Optional[str] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True


# ─── Chat ────────────────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str   # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    hcp_id: Optional[int] = None
    interaction_id: Optional[int] = None
    history: Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    reply: str
    interaction: Any | None = None

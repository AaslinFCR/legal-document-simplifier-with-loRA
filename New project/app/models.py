from pydantic import BaseModel, Field


class SimplifyRequest(BaseModel):
    text: str = Field(..., min_length=10)


class SimplifyResponse(BaseModel):
    simplified_text: str
    summary: str
    key_points: list[str]
    extracted_entities: dict[str, list[str]]
    warnings: list[str]


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2)
    document_text: str = ""
    chat_history: list[dict[str, str]] = Field(default_factory=list)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    mode: str

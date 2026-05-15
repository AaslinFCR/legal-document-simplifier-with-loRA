from __future__ import annotations

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import ChatRequest, ChatResponse, SimplifyRequest, SimplifyResponse
from app.services.document_loader import extract_text_from_upload
from app.services.knowledge_base import knowledge_documents
from app.services.llm import get_llm_service
from app.services.retrieval import Retriever, chunk_text
from app.services.simplifier import simplify_document


app = FastAPI(
    title="Legal Document Simplifier and Chatbot for Indian Family Law",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse("app/static/index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": get_llm_service().mode}


@app.post("/api/simplify", response_model=SimplifyResponse)
def simplify(request: SimplifyRequest) -> SimplifyResponse:
    return SimplifyResponse(**simplify_document(request.text))


@app.post("/api/upload", response_model=SimplifyResponse)
async def upload(file: UploadFile = File(...)) -> SimplifyResponse:
    try:
        content = await file.read()
        text = extract_text_from_upload(file.filename or "document.txt", content)
        return SimplifyResponse(**simplify_document(text))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    documents = knowledge_documents()
    if request.document_text.strip():
        documents = chunk_text(request.document_text, max_words=120) + documents

    retriever = Retriever(documents)
    retrieved = retriever.search(request.question, limit=5)
    context = "\n\n".join(chunk.text for chunk in retrieved)

    llm = get_llm_service()
    generated = llm.answer(request.question, context) if context else None
    if generated:
        return ChatResponse(
            answer=generated,
            sources=[chunk.text[:180] + ("..." if len(chunk.text) > 180 else "") for chunk in retrieved],
            mode=llm.mode,
        )

    if not retrieved:
        answer = (
            "I could not find enough relevant information in the document or knowledge base. "
            "Try asking about maintenance, custody, divorce, domestic violence, parties, dates, or court directions."
        )
    else:
        source_text = " ".join(chunk.text for chunk in retrieved[:3])
        answer = (
            "Based on the available document context, this appears to relate to: "
            f"{source_text} "
            "Please treat this as legal information only and confirm with a qualified family-law lawyer."
        )

    return ChatResponse(
        answer=answer,
        sources=[chunk.text[:180] + ("..." if len(chunk.text) > 180 else "") for chunk in retrieved],
        mode=llm.mode,
    )

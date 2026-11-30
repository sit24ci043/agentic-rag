
import logging
import time
import uuid

from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel, Field

from app.rag.workflow import ask_agent
from app.rag.ingestion import ingest_pdf
from app.services.audit import log_interaction


router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
UPLOAD_DIR = PROJECT_ROOT / "uploads"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


class QuestionRequest(BaseModel):
    question: str = Field(
        min_length=2,
        max_length=2000,
        description="Question to ask the Agentic RAG assistant",
    )


class AnswerResponse(BaseModel):
    answer: str
    source: str


@router.post("/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):

    start_time = time.perf_counter()

    try:
        result = ask_agent(request.question)

        duration = time.perf_counter() - start_time

        log_interaction(
            question=request.question,
            source=result["source"],
            status="success",
            duration_seconds=duration,
        )

        return AnswerResponse(
            answer=result["answer"],
            source=result["source"],
        )

    except Exception:
        duration = time.perf_counter() - start_time

        log_interaction(
            question=request.question,
            source="unknown",
            status="failed",
            duration_seconds=duration,
        )

        logging.exception("Agentic RAG question processing failed.")

        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your question.",
        )


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No filename provided.",
        )

    if Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF size must not exceed 10 MB.",
        )

    # Use a generated filename to avoid path traversal
    # and filename collisions.
    saved_path = UPLOAD_DIR / f"{uuid.uuid4().hex}.pdf"

    try:
        saved_path.write_bytes(file_content)

        result = ingest_pdf(
            str(saved_path),
            original_filename=Path(file.filename).name,
        )

        return {
            "message": "PDF uploaded and ingested successfully.",
            **result,
        }

    except Exception:
        logging.exception("PDF ingestion failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the uploaded PDF.",
        )

    finally:
        if saved_path.exists():
            saved_path.unlink()

import os
import shutil

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models, schemas
from app.ingestion import ingest_file
from app.rag_chain import answer_question
from app.mlflow_tracking import log_ingestion_run
from app.config import settings

# Create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Enterprise Document Q&A / RAG Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "./data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/api/upload", response_model=schemas.DocumentOut)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        num_chunks = ingest_file(file_path, file.filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    doc = models.Document(filename=file.filename, file_path=file_path, num_chunks=num_chunks)
    db.add(doc)
    db.commit()
    db.refresh(doc)

    log_ingestion_run(file.filename, num_chunks, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
    return doc


@app.get("/api/documents", response_model=list[schemas.DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.query(models.Document).all()


@app.post("/api/query", response_model=schemas.QueryResponse)
def query(request: schemas.QueryRequest, db: Session = Depends(get_db)):
    result = answer_question(request.question)

    chat = models.ChatHistory(
        question=request.question,
        answer=result["answer"],
        sources=str(result["sources"]),
        latency_ms=result["latency_ms"],
    )
    db.add(chat)
    db.commit()
    db.refresh(chat)

    return {
        "answer": result["answer"],
        "sources": result["sources"],
        "chat_id": chat.id,
        "latency_ms": result["latency_ms"],
    }


@app.post("/api/feedback")
def feedback(request: schemas.FeedbackRequest, db: Session = Depends(get_db)):
    fb = models.Feedback(chat_id=request.chat_id, rating=request.rating, comment=request.comment)
    db.add(fb)
    db.commit()
    return {"status": "ok"}


@app.get("/api/history")
def history(db: Session = Depends(get_db), limit: int = 20):
    rows = (
        db.query(models.ChatHistory)
        .order_by(models.ChatHistory.id.desc())
        .limit(limit)
        .all()
    )
    return [
        {"id": r.id, "question": r.question, "answer": r.answer, "created_at": r.created_at}
        for r in rows
    ]


# Serve the simple frontend (must be registered last so /api routes take priority)
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

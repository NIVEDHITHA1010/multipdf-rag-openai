"""
Multi-PDF RAG - Main entry point
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import logging
from app.config import settings
from app.services.pdf_rag import MultiPDFRAG

logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Multi-PDF RAG",
    description="Query multiple PDFs with RAG",
    version="0.1.0"
)

rag = None

@app.on_event("startup")
async def startup():
    global rag
    rag = MultiPDFRAG()

class QueryRequest(BaseModel):
    question: str
    top_k: int = 5
    include_sources: bool = True

class QueryResponse(BaseModel):
    answer: str
    sources: list
    latency_ms: float

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/v1/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """Query PDFs"""
    if not rag:
        raise HTTPException(status_code=503)
    
    try:
        result = rag.query(request.question, request.top_k, request.include_sources)
        return result
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/v1/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """Upload PDF"""
    try:
        result = rag.add_pdf(file)
        return result
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.matcher import analyze_match

app = FastAPI(title="AI Resume-Job Matcher", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=20, max_length=50_000)
    job_text: str = Field(..., min_length=20, max_length=50_000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze(payload: AnalyzeRequest):
    try:
        return analyze_match(payload.resume_text, payload.job_text)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

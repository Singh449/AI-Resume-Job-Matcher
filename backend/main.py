from fastapi import FastAPI
from pydantic import BaseModel

from matcher import analyze_match

app = FastAPI(title="AI Resume-Job Matcher")


class AnalyzeRequest(BaseModel):
    resume_text: str
    job_text: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze(payload: AnalyzeRequest):
    result = analyze_match(payload.resume_text, payload.job_text)
    return result
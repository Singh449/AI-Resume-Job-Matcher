# AI Resume–Job Matcher

A local full-stack application that compares a resume with a job description. It uses TF-IDF and cosine similarity to provide a match score, shared keywords, and job terms absent from the resume.

> This is a tailoring assistant, not an automated hiring decision. Only add skills and experience you genuinely have.

## What it includes

- Polished Streamlit interface with clear/reset actions, a sample job, and result states
- Pasted-text and **TXT, PDF, DOCX** uploads for resumes and job descriptions
- FastAPI API with input validation, CORS, and a health endpoint
- A fresh TF-IDF vocabulary per comparison, so earlier analyses never affect new results
- Automated matching tests

## Requirements

- Python 3.10 or newer
- `pip`

## Install

Run these commands in the project directory.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If activation is blocked, run this once in the same PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the app

Open two terminals in the project root and activate the virtual environment in both.

Terminal 1 — start the API:

```bash
python -m uvicorn backend.main:app --reload
```

Check [http://localhost:8000/health](http://localhost:8000/health). It should return:

```json
{"status":"ok"}
```

Terminal 2 — start the UI:

```bash
python -m streamlit run frontend/app.py
```

Open the URL Streamlit prints (usually [http://localhost:8501](http://localhost:8501)), then upload or paste both documents and select **Analyze match**.

## Test

With the environment activated:

```bash
python -m pytest
```

To manually test the API on Windows PowerShell:

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/analyze -ContentType 'application/json' -Body '{"resume_text":"Python developer with FastAPI and REST API experience.","job_text":"Python developer needed for FastAPI, REST APIs, and Docker."}'
```

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Service availability check |
| `POST /analyze` | Match a resume against a job description |

`POST /analyze` body:

```json
{
  "resume_text": "…",
  "job_text": "…"
}
```

The response includes `match_percent`, `matched_keywords`, `missing_keywords`, and word counts.

## Project layout

```text
backend/        FastAPI service and matching logic
frontend/       Streamlit application
data/job_posts/ Sample job description
tests/          Automated tests
```

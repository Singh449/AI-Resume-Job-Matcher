# AI Resume-Job Matcher

A clean, minimal full-stack scaffold for matching a resume to a job description using TF-IDF + cosine similarity. Built to stay small, readable, and explainable.

## Features
- Similarity score with matched and missing keywords
- Stateless FastAPI backend for analysis
- Streamlit frontend for quick local demos
- No auth, no database, no file uploads

## Tech Stack
- Python
- FastAPI
- Streamlit
- scikit-learn (TF-IDF + cosine similarity)

## Project Structure
```
resume-job-matcher/
├── backend/
│   ├── main.py
│   ├── matcher.py
│   ├── preprocess.py
│   └── model/
│       └── tfidf.pkl
├── frontend/
│   └── app.py
├── data/
│   └── job_posts/
│       └── sample_job.txt
├── requirements.txt
└── README.md
```

## Setup

1) Create a virtual environment (recommended)

```bash
python -m venv .venv
```

2) Activate it

Windows PowerShell:
```bash
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

3) Install dependencies

```bash
pip install -r requirements.txt
```

## Run Locally

1) Start the API

```bash
uvicorn backend.main:app --reload
```

2) Start the Streamlit UI (in a new terminal)

```bash
streamlit run frontend/app.py
```

## Model Artifact (tfidf.pkl)

The TF-IDF vectorizer is stored at `backend/model/tfidf.pkl`.
- This file is generated automatically on the first `/analyze` call.
- It is safe to delete locally; the app will recreate it.
- If you do not commit binaries to GitHub, add it to `.gitignore`.

## API

- `GET /health` -> `{ "status": "ok" }`
- `POST /analyze` -> `{ match_percent, matched_keywords, missing_keywords }`

Example payload:

```json
{
  "resume_text": "...",
  "job_text": "..."
}
```
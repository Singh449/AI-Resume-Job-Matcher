from io import BytesIO
from pathlib import Path

import requests
import streamlit as st

API_URL = "http://localhost:8000/analyze"
SAMPLE_JOB_PATH = Path(__file__).parents[1] / "data" / "job_posts" / "sample_job.txt"


def extract_uploaded_text(uploaded_file) -> str:
    """Return text from a .txt, .pdf, or .docx upload."""
    suffix = Path(uploaded_file.name).suffix.lower()
    raw = uploaded_file.getvalue()
    if suffix == ".txt":
        return raw.decode("utf-8", errors="replace")
    if suffix == ".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(raw)).pages)
    if suffix == ".docx":
        from docx import Document
        return "\n".join(p.text for p in Document(BytesIO(raw)).paragraphs)
    return ""


def load_upload(uploaded_file, state_key: str) -> None:
    if uploaded_file is None:
        return
    try:
        text = extract_uploaded_text(uploaded_file).strip()
    except Exception as exc:
        st.error(f"Could not read {uploaded_file.name}: {exc}")
        return
    if not text:
        st.warning("No readable text was found in that file.")
        return
    st.session_state[state_key] = text
    st.success(f"Loaded {uploaded_file.name} ({len(text):,} characters).")


def score_label(score: int) -> tuple[str, str]:
    if score >= 75:
        return "Strong match", "success"
    if score >= 50:
        return "Potential match", "warning"
    return "Needs tailoring", "error"


st.set_page_config(page_title="Resume Match", page_icon="🎯", layout="wide")
st.markdown("""
<style>
    .block-container { max-width: 1160px; padding-top: 2.5rem; }
    .stProgress > div > div > div > div { background-color: #5b5bd6; }
    div[data-testid="stMetric"] { background: #f6f7fb; border-radius: 12px; padding: 1rem; }
</style>
""", unsafe_allow_html=True)

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "job_text" not in st.session_state:
    st.session_state.job_text = ""

with st.sidebar:
    st.header("How it works")
    st.write("The app compares words and short phrases using TF-IDF and cosine similarity.")
    st.info("Files are read in your browser session and sent only to the local API.")
    st.caption("Supported uploads: TXT, PDF, DOCX")
    if st.button("Load sample job description", use_container_width=True):
        st.session_state.job_text = SAMPLE_JOB_PATH.read_text(encoding="utf-8")
    if st.button("Clear both fields", use_container_width=True):
        st.session_state.resume_text = ""
        st.session_state.job_text = ""
        st.rerun()

st.title("🎯 AI Resume–Job Matcher")
st.subheader("See how closely your resume aligns with a role—and what to tailor.")
left, right = st.columns(2, gap="large")

with left:
    st.markdown("### Your resume")
    resume_upload = st.file_uploader("Upload resume", type=["txt", "pdf", "docx"], key="resume_upload")
    load_upload(resume_upload, "resume_text")
    resume_text = st.text_area("Resume text", key="resume_text", height=330, placeholder="Paste your resume here…")
    st.caption(f"{len(resume_text):,} characters")

with right:
    st.markdown("### Job description")
    job_upload = st.file_uploader("Upload job description", type=["txt", "pdf", "docx"], key="job_upload")
    load_upload(job_upload, "job_text")
    job_text = st.text_area("Job description text", key="job_text", height=330, placeholder="Paste the target job description here…")
    st.caption(f"{len(job_text):,} characters")

_, action, _ = st.columns([1, 1.4, 1])
with action:
    analyze = st.button("Analyze match", type="primary", use_container_width=True)

if analyze:
    if len(resume_text.strip()) < 20 or len(job_text.strip()) < 20:
        st.warning("Add at least 20 characters to both fields before analyzing.")
    else:
        with st.spinner("Comparing your resume with the role…"):
            try:
                response = requests.post(API_URL, json={"resume_text": resume_text, "job_text": job_text}, timeout=30)
                response.raise_for_status()
                st.session_state.analysis = response.json()
            except requests.RequestException as exc:
                st.error(f"Could not reach {API_URL}. Start the API first. Details: {exc}")

if analysis := st.session_state.get("analysis"):
    score = analysis["match_percent"]
    label, level = score_label(score)
    st.divider()
    st.markdown("## Match results")
    metric, words, job_words = st.columns(3)
    metric.metric("Match score", f"{score}%")
    words.metric("Resume words analyzed", analysis["resume_word_count"])
    job_words.metric("Job words analyzed", analysis["job_word_count"])
    st.progress(score)
    getattr(st, level)(label)
    matched, missing = st.columns(2, gap="large")
    with matched:
        st.markdown("### ✓ Matched skills & phrases")
        st.write(" · ".join(analysis["matched_keywords"]) or "No strong shared terms found yet.")
    with missing:
        st.markdown("### → Keywords to consider")
        st.write(" · ".join(analysis["missing_keywords"]) or "Great—no unmatched job terms were found.")
    st.caption("Use these terms to tailor truthful experience and skills. This is a writing aid, not a hiring decision.")

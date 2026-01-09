import requests
import streamlit as st

API_URL = "http://localhost:8000/analyze"

st.set_page_config(page_title="Resume-Job Matcher", layout="centered")

st.title("AI Resume-Job Matcher")
st.caption("Paste text below to get a quick TF-IDF similarity check.")

resume_text = st.text_area("Resume text", height=200, placeholder="Paste resume content here...")
job_text = st.text_area("Job description", height=200, placeholder="Paste job post here...")

if st.button("Analyze"):
    if not resume_text.strip() or not job_text.strip():
        st.warning("Please provide both resume and job description text.")
    else:
        with st.spinner("Analyzing..."):
            try:
                response = requests.post(API_URL, json={"resume_text": resume_text, "job_text": job_text}, timeout=20)
                response.raise_for_status()
                data = response.json()
            except requests.RequestException as exc:
                st.error(f"API error: {exc}")
            else:
                st.subheader(f"Match: {data['match_percent']}%")

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Matched keywords**")
                    if data["matched_keywords"]:
                        st.write(", ".join(data["matched_keywords"]))
                    else:
                        st.write("None")

                with col2:
                    st.markdown("**Missing keywords**")
                    if data["missing_keywords"]:
                        st.write(", ".join(data["missing_keywords"]))
                    else:
                        st.write("None")
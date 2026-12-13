import streamlit as st
import requests
import pdfplumber
import docx
from requests import RequestException

# ===============================
# CONFIG
# ===============================
API_URL = "http://127.0.0.1:8000/match"

#===============================
st.set_page_config(page_title="ResuLyze: AI Resume Analyzer", layout="wide")

# Global styles for centering and aesthetics
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    html, body, [data-testid="stAppViewContainer"] .main {
        background: linear-gradient(180deg, #0f172a 0%, #071129 100%);
        color: #e6f0ff;
        font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial;
    }
    [data-testid="stAppViewContainer"] .main {
        display:flex;
        flex-direction:column;
        align-items:center;
    }
    [data-testid="stAppViewContainer"] .main .block-container {
        max-width: 900px;
        width: 100%;
        padding: 2rem;
    }
    /* center text */
    [data-testid="stAppViewContainer"] .main * {
        text-align:center !important;
    }
    .hero{
        background: linear-gradient(90deg,#0b1220,#0f172a);
        padding: 1.8rem;
        border-radius: 12px;
        box-shadow: 0 8px 30px rgba(2,6,23,0.6);
        width:100%;
        margin-bottom: 1rem;
    }
    .card{
        background: rgba(255,255,255,0.02);
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 6px 16px rgba(2,6,23,0.5);
    }
    .stButton>button{
        background: linear-gradient(90deg,#06b6d4,#3b82f6)!important;
        color: white !important;
        border: none !important;
        padding: 0.6rem 1rem !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    textarea, input, .stTextArea, .stTextInput, .stTextArea textarea, .stTextInput input {
        border-radius: 8px !important;
        text-align: left !important;
        color: #e6f0ff !important;
        background: rgba(255,255,255,0.02) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown("""
<div class='hero'>
    <h1 style='margin:0;color:#E6F0FF;text-align:center'>ResuLyZe</h1>
    <p style='margin:0;color:#9CA3AF;text-align:center'>AI-powered Resume Analyzer</p>
</div>
""", unsafe_allow_html=True)


def extract_text_from_pdf(file):
    file.seek(0)
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text


def extract_text_from_docx(file):
    file.seek(0)
    doc = docx.Document(file)
    text = []

    for para in doc.paragraphs:
        if para.text.strip():
            text.append(para.text)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text.append(cell.text)

    return "\n".join(text)

col1, col2 = st.columns(2)

with col1:
    resume_file = st.file_uploader("📄 Upload Resume", type=["pdf", "docx"])

with col2:
    job_desc = st.text_area("📋 Job Description", height=200)

st.write("")


if st.button("🔍 Analyze", use_container_width=True):

    if not resume_file or not job_desc:
        st.warning("Please upload resume and enter job description")

    else:
        # Extract text
        if resume_file.type == "application/pdf":
            resume_text = extract_text_from_pdf(resume_file)
        else:
            resume_text = extract_text_from_docx(resume_file)

        if len(resume_text) == 0:
            st.error("Could not extract resume text")
        else:
            with st.spinner("Analyzing with BERT..."):
                try:
                    response = requests.post(
                        API_URL,
                        json={"resume": resume_text, "job": job_desc},
                        timeout=30,
                    )
                    response.raise_for_status()
                except RequestException as exc:
                    st.error(f"Could not reach the analysis service: {exc}")
                    st.stop()

            try:
                result = response.json()
            except requests.exceptions.JSONDecodeError:
                st.error("Analysis service returned an invalid response")
                st.stop()

            st.markdown("<div class='card'>", unsafe_allow_html=True)

            st.write("---")

            score_value = result.get("score")
            if not isinstance(score_value, (int, float)):
                st.error("Analysis service returned an invalid score")
                st.stop()

            score_percent = score_value * 100

            st.subheader("📊 Match Result")

            st.progress(max(0.0, min(1.0, score_value)))

            st.markdown(f"### 🔢 {score_percent:.1f}% Match")

            if score_percent > 75:
                insight = "Strong alignment with job requirements"
            elif score_percent > 50:
                insight = "Moderate alignment, improvements possible"
            else:
                insight = "Low alignment, significant gaps present"

            st.markdown(f"<div style='color:gray'>{insight}</div>", unsafe_allow_html=True)

            label = result.get("label", "UNKNOWN")

            if label == "GOOD":
                st.success("✅ Strong Match")
            elif label == "PARTIAL":
                st.warning("⚠️ Partial Match")
            else:
                st.error("❌ Weak Match")

            col1, col2 = st.columns(2)

            with col1:
                st.info(f"📄 Resume Domain: {result.get('resume_domain')}")

            with col2:
                st.info(f"📋 Job Domain: {result.get('job_domain')}")

            st.write("### 🧾 Score Breakdown")
            st.write(f"• Semantic Similarity: {round(score_value, 2)}")
            st.write(f"• Domain Match: {result.get('resume_domain')} vs {result.get('job_domain')}")
            st.write(f"• Final Label: {label}")

            st.write("### 🧠 Skill Analysis")

            col1, col2 = st.columns(2)

            with col1:
                st.success("✅ Matched Skills")
                for skill in result.get("matched_skills", []):
                    st.write(f"- {skill}")

            with col2:
                st.error("❌ Missing Skills")
                for skill in result.get("missing_skills", []):
                    st.write(f"- {skill}")

            st.write("### 💡 Explanation")
            st.info(result.get("reason"))

            with st.expander("📄 View Extracted Resume"):
                st.text_area("Resume Text", resume_text, height=250)

            st.markdown("</div>", unsafe_allow_html=True)
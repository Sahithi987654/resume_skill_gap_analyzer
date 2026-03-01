import streamlit as st
import tempfile
import os
from pathlib import Path

# Import your custom pipeline classes
from pipeline.full_resume_extractor import ResumeExtractor
from pipeline.text_cleaner import TextCleaner
from pipeline.skill_engine import SkillAnalyzer

# 1. Setup paths and initialize
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SKILLS_JSON = DATA_DIR / "skills.json"

st.set_page_config(page_title="AI Resume Intelligence", layout="wide")

# Initialize models (Caching them prevents reloading on every click)
@st.cache_resource
def load_models():
    return ResumeExtractor(), TextCleaner(), SkillAnalyzer(SKILLS_JSON)

extractor, cleaner, analyzer = load_models()

st.title("🎯 AI Career Intelligence System")
st.markdown("---")

# 2. Sidebar / Inputs
with st.sidebar:
    st.header("Upload Center")
    resume_file = st.file_uploader("📤 Upload Resume (PDF)", type=["pdf"])
    target_role = st.selectbox("Target Role", ["datascientist", "webdeveloper", "mle", "dataanalyst"])

jd_input = st.text_area("📝 Paste Job Description", height=200, 
                        placeholder="Paste the JD here to run the Semantic AI alignment...")

# 3. Analysis Logic
if st.button("🚀 Run Deep Analysis"):
    if not resume_file:
        st.error("Please upload a resume first.")
    else:
        with st.spinner("Analyzing Skill DNA..."):
            # --- FIX: PROPER PATH HANDLING ---
            # Create a temporary file to save the uploaded bytes
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(resume_file.getbuffer())
                resume_path = tmp_file.name # This is the string path for the extractor
            
            try:
                # 1. Extract and Clean
                raw_text = extractor.extract_text(resume_path)
                cleaned_text = cleaner.clean(raw_text)
                
                # 2. Use JD for Semantic Analysis (fallback to role name if JD is empty)
                jd_text = jd_input if jd_input.strip() else f"Job description for a {target_role}"

                # 3. Run Hybrid Analysis
                results = analyzer.calculate_hybrid_score(cleaned_text, jd_text, target_role)

                # 4. Display Dashboard
                st.subheader(f"Analysis Results: {target_role.title()}")
                
                m1, m2, m3 = st.columns(3)
                m1.metric("Final Match Score", f"{results['score']}%")
                m2.metric("Keyword Match", f"{results['keyword_match']}%")
                m3.metric("AI Semantic Alignment", f"{results['semantic_match']}%")

                st.progress(results['score'] / 100)

                # 5. Breakdown
                col1, col2 = st.columns(2)
                with col1:
                    st.success("✅ Detected Skills")
                    for s in results['found_skills']:
                        st.write(f"• {s}")
                
                with col2:
                    st.error("❌ Missing Core Skills")
                    for s in results['missing_skills']:
                        st.write(f"• {s}")

            except Exception as e:
                st.error(f"Analysis Failed: {e}")
            finally:
                # Cleanup the temp file
                if os.path.exists(resume_path):
                    os.remove(resume_path)

st.markdown("---")
st.caption("Using SBERT (all-MiniLM-L6-v2) for Semantic Similarity.")
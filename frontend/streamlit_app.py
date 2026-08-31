"""
Smart Resume Screening & Candidate Ranking Tool — Streamlit Dashboard.

Run with: streamlit run frontend/streamlit_app.py
(from the project root, with the venv activated)
"""

import sys
from pathlib import Path

# Allow running via `streamlit run frontend/streamlit_app.py` from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import tempfile

import streamlit as st

from app.services.jd_analyzer import analyze_job_description
from app.services.ranking_service import rank_candidates
from app.services.interview_service import generate_interview_questions
from app.services.resume_improvement_service import suggest_resume_improvements
from app.services.candidate_extractor import extract_candidate_info
from app.services.resume_parser import parse_resume

st.set_page_config(page_title="Smart Resume Screening", layout="wide")

st.title("📄 Smart Resume Screening & Candidate Ranking")
st.caption(
    "AI-powered resume screening using semantic matching, weighted scoring, "
    "and explainable candidate analysis."
)

with st.sidebar:
    st.header("1. Job Description")
    jd_text = st.text_area(
        "Paste the job description",
        height=250,
        placeholder="e.g. Backend Developer\nRequired: Java, Spring Boot, PostgreSQL...",
    )

    st.header("2. Upload Resumes")
    uploaded_files = st.file_uploader(
        "Upload candidate resumes (PDF or DOCX)",
        type=["pdf", "docx"],
        accept_multiple_files=True,
    )

    run_button = st.button("🔍 Analyze & Rank Candidates", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Standalone ATS Resume Checker — works independently, no JD or ranking
# flow required. Useful for a candidate checking their own resume.
# ---------------------------------------------------------------------------
with st.expander("📈 Check Your Own Resume's ATS Score (no job description needed)", expanded=False):
    st.caption(
        "Upload just your resume to get a structural/ATS-friendliness score and "
        "improvement suggestions — independent of any specific job."
    )
    own_resume_file = st.file_uploader(
        "Upload your resume (PDF or DOCX)", type=["pdf", "docx"], key="own_resume_uploader"
    )
    if st.button("Check ATS Score", key="check_ats_button"):
        if not own_resume_file:
            st.error("Please upload a resume first.")
        else:
            tmp_dir = Path(tempfile.mkdtemp())
            tmp_path = tmp_dir / own_resume_file.name
            tmp_path.write_bytes(own_resume_file.getbuffer())

            with st.spinner("Analyzing your resume..."):
                parsed = parse_resume(tmp_path)
                extracted = extract_candidate_info(parsed.raw_text)
                suggestions = suggest_resume_improvements(parsed.raw_text, extracted.skills)

            score_color = "🟢" if suggestions.resume_score >= 85 else "🟡" if suggestions.resume_score >= 60 else "🔴"
            st.metric("ATS / Structure Score", f"{score_color} {suggestions.resume_score}/100")
            st.write(suggestions.summary_feedback)

            st.markdown("**Detected skills:** " + (", ".join(extracted.skills) or "None detected"))

            if suggestions.weak_sections:
                st.markdown("**Weak areas:**")
                for w in suggestions.weak_sections:
                    st.markdown(f"- {w}")

            if suggestions.ats_recommendations:
                st.markdown("**Recommendations:**")
                for rec in suggestions.ats_recommendations:
                    st.markdown(f"- {rec}")

            if suggestions.missing_common_skills:
                st.markdown(
                    "**Commonly expected skills not found:** "
                    + ", ".join(suggestions.missing_common_skills)
                )

            st.caption(
                "🤖 LLM-generated" if suggestions.source == "llm" else "📐 Rule-based (no API key configured)"
            )

if not run_button and "results" not in st.session_state:
    st.info("Paste a job description and upload resumes in the sidebar, then click **Analyze & Rank Candidates**.")
    st.stop()

if run_button:
    if not jd_text.strip():
        st.error("Please paste a job description before running the analysis.")
        st.stop()
    if not uploaded_files:
        st.error("Please upload at least one resume before running the analysis.")
        st.stop()

    job = analyze_job_description(jd_text)

    # Save uploads to a temp dir so the existing file-path-based parser can read them
    tmp_dir = Path(tempfile.mkdtemp())
    file_paths = []
    for f in uploaded_files:
        path = tmp_dir / f.name
        path.write_bytes(f.getbuffer())
        file_paths.append(path)

    with st.spinner(f"Analyzing {len(file_paths)} resume(s)..."):
        results = rank_candidates(file_paths, job)

    # Cache raw resume text per candidate so the Interview Questions tab can
    # use it later without needing the original uploaded files again.
    from app.services.resume_parser import parse_resume
    resume_texts = {}
    for fp in file_paths:
        parsed = parse_resume(fp)
        resume_texts[parsed.contact.name] = parsed.raw_text

    st.session_state["results"] = results
    st.session_state["job"] = job
    st.session_state["resume_texts"] = resume_texts

job = st.session_state["job"]
results = st.session_state["results"]

with st.expander("📋 Parsed Job Requirements", expanded=False):
    c1, c2, c3 = st.columns(3)
    c1.metric("Required skills", len(job.required_skills))
    c2.metric("Min. experience (yrs)", job.min_experience_years or "Not specified")
    c3.metric("Education", job.education_requirement)
    st.write("**Required:**", ", ".join(job.required_skills) or "None detected")
    st.write("**Preferred:**", ", ".join(job.preferred_skills) or "None detected")

tab_ranking, tab_compare, tab_interview, tab_improve = st.tabs(
    ["🏆 Ranking", "⚖️ Compare Candidates", "🎤 Interview Questions", "📈 Resume Improvement"]
)

with tab_ranking:
    avg_score = round(sum(r.score.final_score for r in results) / len(results), 1) if results else 0
    strong_matches = sum(1 for r in results if r.score.recommendation == "Strong Match")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Candidates", len(results))
    m2.metric("Average Score", f"{avg_score}%")
    m3.metric("Strong Matches", strong_matches)
    m4.metric("Top Candidate", results[0].name if results else "—")

    st.divider()

    for rank, r in enumerate(results, start=1):
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader(f"#{rank} — {r.name}")
                st.caption(f"{r.email} · {r.phone} · {r.filename}")
            with col2:
                st.metric("Score", f"{r.score.final_score}/100")
                st.write(f"**{r.score.recommendation}**")

            with st.expander("Score breakdown & AI analysis"):
                b1, b2, b3, b4 = st.columns(4)
                b1.write(f"Skills: **{r.score.skills}**")
                b1.write(f"Semantic: **{r.score.semantic}**")
                b2.write(f"Experience: **{r.score.experience}**")
                b2.write(f"Projects: **{r.score.projects}**")
                b3.write(f"Education: **{r.score.education}**")
                b3.write(f"Certifications: **{r.score.certifications}**")
                b4.write(f"Responsibilities: **{r.score.responsibilities}**")

                st.markdown("**Matched skills:** " + (", ".join(r.matched_skills) or "None"))
                st.markdown("**Missing skills:** " + (", ".join(r.missing_skills) or "None"))

                st.markdown("**AI Analysis** " + (
                    "🤖 (LLM-generated)" if r.analysis.source == "llm" else "📐 (rule-based, no API key configured)"
                ))
                st.write(r.analysis.overall_assessment)
                if r.analysis.strengths:
                    st.markdown("_Strengths:_ " + "; ".join(r.analysis.strengths))
                if r.analysis.concerns:
                    st.markdown("_Concerns:_ " + "; ".join(r.analysis.concerns))

with tab_compare:
    st.subheader("Compare 2-4 Candidates")
    names = [r.name for r in results]
    selected = st.multiselect("Select candidates to compare", names, max_selections=4)

    if len(selected) < 2:
        st.info("Select at least 2 candidates above to see a side-by-side comparison.")
    else:
        chosen = [r for r in results if r.name in selected]
        import pandas as pd

        comparison_df = pd.DataFrame({
            "Metric": ["Final Score", "Recommendation", "Skills", "Semantic", "Experience",
                       "Projects", "Education", "Certifications", "Missing Skills"],
            **{
                r.name: [
                    r.score.final_score, r.score.recommendation, r.score.skills, r.score.semantic,
                    r.score.experience, r.score.projects, r.score.education, r.score.certifications,
                    ", ".join(r.missing_skills) or "None",
                ]
                for r in chosen
            },
        })
        st.dataframe(comparison_df.set_index("Metric"), use_container_width=True)

with tab_interview:
    st.subheader("Generate Interview Questions")
    selected_candidate_name = st.selectbox("Select a candidate", [r.name for r in results])
    selected_result = next(r for r in results if r.name == selected_candidate_name)
    resume_text = st.session_state.get("resume_texts", {}).get(selected_candidate_name, "")

    if st.button("Generate Questions"):
        with st.spinner("Generating interview questions..."):
            questions = generate_interview_questions(
                candidate_name=selected_candidate_name,
                resume_text=resume_text,
                jd_text=job.raw_text,
                matched_skills=selected_result.matched_skills,
            )

        st.caption("🤖 LLM-generated" if questions.source == "llm" else "📐 Rule-based (no API key configured)")

        q_col1, q_col2 = st.columns(2)
        with q_col1:
            st.markdown("**Technical Questions**")
            for q in questions.technical:
                st.markdown(f"- {q}")
            st.markdown("**Project Questions**")
            for q in questions.project:
                st.markdown(f"- {q}")
        with q_col2:
            st.markdown("**Experience Questions**")
            for q in questions.experience:
                st.markdown(f"- {q}")
            st.markdown("**Behavioral Questions**")
            for q in questions.behavioral:
                st.markdown(f"- {q}")

with tab_improve:
    st.subheader("Resume Improvement Suggestions")
    improve_candidate_name = st.selectbox(
        "Select a candidate", [r.name for r in results], key="improve_candidate_select"
    )
    improve_result = next(r for r in results if r.name == improve_candidate_name)
    improve_resume_text = st.session_state.get("resume_texts", {}).get(improve_candidate_name, "")

    if st.button("Get Improvement Suggestions", key="get_improvements_button"):
        with st.spinner("Analyzing resume structure..."):
            suggestions = suggest_resume_improvements(improve_resume_text, improve_result.matched_skills)

        score_color = "🟢" if suggestions.resume_score >= 85 else "🟡" if suggestions.resume_score >= 60 else "🔴"
        st.metric("ATS / Structure Score", f"{score_color} {suggestions.resume_score}/100")
        st.write(suggestions.summary_feedback)

        if suggestions.weak_sections:
            st.markdown("**Weak areas:**")
            for w in suggestions.weak_sections:
                st.markdown(f"- {w}")

        if suggestions.ats_recommendations:
            st.markdown("**Recommendations:**")
            for rec in suggestions.ats_recommendations:
                st.markdown(f"- {rec}")

        st.caption(
            "🤖 LLM-generated" if suggestions.source == "llm" else "📐 Rule-based (no API key configured)"
        )

st.divider()
with st.expander("⚖️ Responsible AI"):
    st.write(
        "This tool is a decision-support aid, not an automated hiring system. "
        "All rankings require human review. Semantic similarity does not equal "
        "candidate competence, and sensitive characteristics are never used in scoring."
    )


from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.keyword_extractor import KEYWORD_CATEGORIES
from src.matcher import calculate_match_scores
from src.report_generator import (
    TRUTHFULNESS_GUARDRAILS,
    generate_markdown_report,
)
from src.text_loader import load_uploaded_resume, read_text_file


SAMPLE_RESUME_PATH = Path("data/samples/sample_resume.txt")
SAMPLE_JD_PATH = Path("data/samples/sample_job_description.txt")


def initialize_session_state() -> None:
    """Set default text fields for the Streamlit session."""
    st.session_state.setdefault("resume_text", "")
    st.session_state.setdefault("job_description_text", "")


def load_samples() -> None:
    """Load bundled sample files into the text areas."""
    st.session_state.resume_text = read_text_file(SAMPLE_RESUME_PATH)
    st.session_state.job_description_text = read_text_file(SAMPLE_JD_PATH)


def keyword_table(keywords_by_category: dict[str, list[str]]) -> pd.DataFrame:
    """Convert categorized keywords to a table."""
    rows = []
    for category, keywords in keywords_by_category.items():
        for keyword in keywords:
            rows.append({"Category": category, "Keyword": keyword})
    return pd.DataFrame(rows)


def render_score_chart(scores: dict[str, float]) -> None:
    """Render score categories as a bar chart."""
    chart_df = pd.DataFrame(
        {
            "Category": [
                "Overall Match",
                "TF-IDF Similarity",
                "Technical Skills",
                "Business / Domain",
                "Tools",
            ],
            "Score": [
                scores["overall_match_score"],
                scores["tfidf_similarity"],
                scores["technical_skills_match"],
                scores["business_domain_match"],
                scores["tools_match"],
            ],
        }
    )
    fig = px.bar(
        chart_df,
        x="Category",
        y="Score",
        text="Score",
        range_y=[0, 100],
        color="Category",
        title="Role-Fit Score Breakdown",
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(showlegend=False, yaxis_title="Score", xaxis_title="")
    st.plotly_chart(fig, width="stretch")


def main() -> None:
    st.set_page_config(
        page_title="AI-Assisted Resume Match Analyzer",
        layout="wide",
    )
    initialize_session_state()

    st.title("AI-Assisted Resume Match Analyzer")
    st.caption(
        "Local role-fit analysis using transparent keyword matching and TF-IDF similarity. "
        "This is a portfolio metric, not a real ATS score."
    )

    with st.sidebar:
        st.header("Workflow")
        if st.button("Load sample resume and job description", width="stretch"):
            load_samples()
            st.success("Sample resume and job description loaded.")

        st.divider()
        st.subheader("Keyword Categories")
        for category in KEYWORD_CATEGORIES:
            st.write(f"- {category}")

    input_col, jd_col = st.columns(2)

    with input_col:
        st.subheader("Resume Input")
        uploaded_file = st.file_uploader(
            "Upload TXT, PDF, or DOCX resume",
            type=["txt", "pdf", "docx"],
            help="If parsing fails, paste resume text below instead.",
        )

        uploaded_resume_text = ""
        if uploaded_file is not None:
            uploaded_resume_text, upload_error = load_uploaded_resume(uploaded_file)
            if upload_error:
                st.error(upload_error)
                st.info("Paste resume text below as a fallback.")
            else:
                st.success(f"Parsed uploaded file: {uploaded_file.name}")
                st.caption("The uploaded file will be used for analysis unless it is cleared.")

        pasted_resume_text = st.text_area(
            "Paste resume text",
            key="resume_text",
            height=360,
            placeholder="Paste resume content here...",
        )

    with jd_col:
        st.subheader("Job Description Input")
        job_description_text = st.text_area(
            "Paste target job description",
            key="job_description_text",
            height=430,
            placeholder="Paste job description content here...",
        )

    resume_text_for_analysis = uploaded_resume_text.strip() or pasted_resume_text.strip()
    jd_text_for_analysis = job_description_text.strip()

    analyze_clicked = st.button("Analyze Match", type="primary", width="stretch")

    if analyze_clicked:
        if not resume_text_for_analysis:
            st.warning("Add resume text by pasting it or uploading a supported file.")
            return
        if not jd_text_for_analysis:
            st.warning("Add a target job description before running the analysis.")
            return

        result = calculate_match_scores(resume_text_for_analysis, jd_text_for_analysis)
        scores = result["scores"]

        st.divider()
        st.subheader("Dashboard")
        metric_cols = st.columns(5)
        metric_cols[0].metric("Overall Match Score", f"{scores['overall_match_score']:.1f}%")
        metric_cols[1].metric("TF-IDF Similarity", f"{scores['tfidf_similarity']:.1f}%")
        metric_cols[2].metric("Technical Skills Match", f"{scores['technical_skills_match']:.1f}%")
        metric_cols[3].metric("Business / Domain Match", f"{scores['business_domain_match']:.1f}%")
        metric_cols[4].metric("Missing Keywords", int(scores["missing_keywords_count"]))

        render_score_chart(scores)

        table_col_1, table_col_2 = st.columns(2)
        with table_col_1:
            st.subheader("Matched Keywords")
            matched_df = keyword_table(result["matched_keywords"])
            if matched_df.empty:
                st.info("No matched keywords found from the current dictionaries.")
            else:
                st.dataframe(matched_df, width="stretch", hide_index=True)

        with table_col_2:
            st.subheader("Missing Keywords")
            missing_df = keyword_table(result["missing_keywords"])
            if missing_df.empty:
                st.success("No missing keywords found from the current dictionaries.")
            else:
                st.dataframe(missing_df, width="stretch", hide_index=True)

        st.subheader("Weakly Represented Terms")
        weak_df = keyword_table(result["weakly_represented_terms"])
        if weak_df.empty:
            st.info("No weakly represented matched terms found.")
        else:
            st.dataframe(weak_df, width="stretch", hide_index=True)

        st.subheader("Evidence Gap Analysis")
        evidence_gap_df = pd.DataFrame(result["evidence_gap_table"])
        if evidence_gap_df.empty:
            st.info("No evidence gaps found from the current dictionaries.")
        else:
            st.dataframe(evidence_gap_df, width="stretch", hide_index=True)

        strength_col, suggestion_col = st.columns(2)
        with strength_col:
            st.subheader("Strength Areas")
            for strength in result["strength_areas"]:
                st.write(f"- {strength}")

        with suggestion_col:
            st.subheader("Improvement Suggestions")
            for suggestion in result["improvement_suggestions"]:
                st.write(f"- {suggestion}")

        st.subheader("Truthfulness Guardrails")
        for guardrail in TRUTHFULNESS_GUARDRAILS:
            st.write(f"- {guardrail}")

        report = generate_markdown_report(result)
        st.subheader("Download Report")
        st.download_button(
            label="Download Markdown report",
            data=report,
            file_name="resume_role_fit_report.md",
            mime="text/markdown",
            width="stretch",
        )

        with st.expander("Preview generated report"):
            st.markdown(report)


if __name__ == "__main__":
    main()

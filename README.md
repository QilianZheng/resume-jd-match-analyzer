# AI-Assisted Resume Match Analyzer

A local Streamlit portfolio project that compares a resume against a target job description and produces a structured role-fit analysis. The app is built for Business Analyst, Data Analyst, BI Analyst, Product Analyst, Financial Data Analyst, and Energy / Finance Analytics application workflows.

Repository name: `resume-jd-match-analyzer`

This project does not predict real ATS scores, does not guarantee interviews, does not encourage fabrication, and does not require an external LLM API key. It uses transparent, rule-based metrics and offline text analysis.

## Why This Project Was Built

Resume tailoring is a practical analytics problem: applicants need to compare their experience against role requirements, identify truthful gaps, and turn unstructured text into a clear improvement plan. This project demonstrates Python, text preprocessing, keyword extraction, similarity scoring, dashboard design, and report generation in a realistic workflow.

## Features

- Paste resume text directly into the app.
- Upload resume files in TXT, PDF, or DOCX format.
- Paste a target job description.
- Load sample resume and job description files.
- Extract matched, missing, and weakly represented keywords.
- Create a truthfulness-aware Evidence Gap Analysis table.
- Calculate TF-IDF cosine similarity.
- Calculate transparent rule-based match metrics for technical skills, tools, and business/domain terms.
- Display score metrics, charts, keyword tables, strengths, improvement suggestions, and truthfulness guardrails.
- Generate a Markdown role-fit report.
- Export an optional LLM-ready prompt for manual use in a separate LLM tool.

## Project Structure

```text
resume-jd-match-analyzer/
|-- README.md
|-- requirements.txt
|-- app.py
|-- src/
|   |-- __init__.py
|   |-- text_loader.py
|   |-- preprocessing.py
|   |-- keyword_extractor.py
|   |-- evidence_mapper.py
|   |-- matcher.py
|   |-- report_generator.py
|-- data/
|   |-- samples/
|       |-- sample_resume.txt
|       |-- sample_job_description.txt
|-- notebooks/
|   |-- resume_jd_match_analysis.ipynb
|-- assets/
|   |-- .gitkeep
```

## Installation

Run these commands in Windows PowerShell from the project folder:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

## Usage

1. Start the Streamlit app.
2. Paste a resume or upload a TXT, PDF, or DOCX resume file.
3. Paste a target job description.
4. Use the sample data button if you want to test the workflow quickly.
5. Click `Analyze Match`.
6. Review the score breakdown, keyword tables, Evidence Gap Analysis, suggestions, and truthfulness guardrails.
7. Download the generated Markdown report.

## Sample Workflow

1. Click `Load sample resume and job description`.
2. Click `Analyze Match`.
3. Review the overall match score and category scores.
4. Check the missing keyword table.
5. Review the Evidence Gap Analysis table.
6. Download the Markdown role-fit report.

## Methodology

The app uses a hybrid rule-based and statistical approach:

- Text is lowercased, cleaned, normalized, and stripped of common stopwords.
- Important analytics terms such as SQL, Python, Tableau, Power BI, Excel, machine learning, A/B testing, dashboard, stakeholder, KPI, ETL, forecasting, financial modeling, and data visualization are preserved during preprocessing.
- Keyword dictionaries identify technical skills, analytics methods, BI tools, programming/data tools, business skills, finance/energy/market analytics terms, product analytics terms, and role verbs.
- TF-IDF cosine similarity estimates text overlap between the resume and job description.
- Category match scores compare job-description keywords against resume keywords.
- Evidence Gap Analysis classifies each relevant keyword as a strong match, language gap, or evidence gap.
- The overall score is a transparent portfolio-project metric based on weighted category scores and TF-IDF similarity.

## Limitations

- The score is an approximate project metric, not an official ATS score or hiring score.
- The app does not represent or simulate any employer ATS.
- The app does not guarantee interviews.
- File parsing quality depends on the structure of the uploaded PDF or DOCX file.
- Keyword dictionaries are intentionally limited and should be expanded for specific industries or roles.
- The app does not evaluate writing quality, work authorization, seniority fit, compensation fit, or recruiter preferences.
- The app runs locally and does not call external APIs.

## Truthfulness And Privacy Notes

- Only add a skill if you have actually used it.
- Do not invent employers, projects, tools, metrics, or responsibilities.
- If a missing keyword is relevant but not currently in your resume, consider adding a real project, coursework, or experience that truthfully demonstrates it.
- If you do not have the skill, use the gap as a learning priority rather than adding it dishonestly.
- Uploaded and pasted text is processed locally in the running Streamlit session.
- Do not paste sensitive personal data into tools you do not control.

## Screenshots

Add screenshots after running the app:

![Dashboard overview](assets/dashboard_overview.png)

![Keyword gap](assets/keyword_gap.png)

![Match report](assets/match_report.png)

## Skills Demonstrated

- Streamlit dashboard development
- Modular Python application design
- TXT, PDF, and DOCX text loading
- Text preprocessing and keyword extraction
- TF-IDF cosine similarity with scikit-learn
- Rule-based scoring and transparent methodology design
- Plotly charting and pandas table output
- Markdown report generation
- Truthfulness-aware product framing

from datetime import date


TRUTHFULNESS_GUARDRAILS = [
    "Only add a skill if you have actually used it.",
    "Do not invent employers, projects, tools, metrics, or responsibilities.",
    "If a missing keyword is relevant but not currently in your resume, consider adding a real project, coursework, or experience that truthfully demonstrates it.",
    "If you do not have the skill, use the gap as a learning priority rather than adding it dishonestly.",
]


def _format_keyword_section(keywords_by_category: dict[str, list[str]]) -> str:
    """Format categorized keywords as Markdown bullets."""
    lines = []
    for category, keywords in keywords_by_category.items():
        if keywords:
            lines.append(f"- **{category}:** {', '.join(keywords)}")
    return "\n".join(lines) if lines else "- None found from the current dictionaries."


def _markdown_cell(value: object) -> str:
    """Escape table-sensitive characters for Markdown output."""
    return str(value).replace("\n", " ").replace("|", r"\|")


def _format_evidence_gap_table(rows: list[dict[str, str]]) -> str:
    """Format evidence gap rows as a Markdown table."""
    if not rows:
        return "- No evidence gaps found from the current dictionaries."

    columns = ["Category", "Keyword", "Status", "Gap Type", "Recommended Action"]
    table_lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for row in rows:
        table_lines.append(
            "| " + " | ".join(_markdown_cell(row.get(column, "")) for column in columns) + " |"
        )
    return "\n".join(table_lines)


def _score_label(score: float) -> str:
    """Return a simple interpretive label for a score."""
    if score >= 80:
        return "strong"
    if score >= 60:
        return "moderate"
    if score >= 40:
        return "partial"
    return "limited"


def build_llm_ready_prompt(result: dict) -> str:
    """Create an optional prompt that users can paste into an LLM manually."""
    scores = result["scores"]
    matched = _format_keyword_section(result["matched_keywords"])
    missing = _format_keyword_section(result["missing_keywords"])
    weak = _format_keyword_section(result["weakly_represented_terms"])

    return f"""I am improving a resume for a target role. Use only truthful information and do not invent employers, projects, tools, metrics, or responsibilities.

Role-fit analysis:
- Overall match score: {scores['overall_match_score']:.1f}%
- TF-IDF similarity: {scores['tfidf_similarity']:.1f}%
- Technical skills match: {scores['technical_skills_match']:.1f}%
- Business/domain match: {scores['business_domain_match']:.1f}%
- Tools match: {scores['tools_match']:.1f}%

Matched keywords:
{matched}

Missing keywords:
{missing}

Weakly represented terms:
{weak}

Task:
Suggest truthful resume improvements based only on real experience I provide. Ask clarifying questions before drafting bullets if evidence is missing."""


def generate_markdown_report(result: dict) -> str:
    """Generate a Markdown role-fit report."""
    scores = result["scores"]
    score_label = _score_label(scores["overall_match_score"])
    strength_lines = "\n".join(f"- {item}" for item in result["strength_areas"])
    suggestion_lines = "\n".join(f"- {item}" for item in result["improvement_suggestions"])
    guardrail_lines = "\n".join(f"- {item}" for item in TRUTHFULNESS_GUARDRAILS)

    return f"""# Resume Role-Fit Report

Generated: {date.today().isoformat()}

## Executive Summary

The resume shows a **{score_label}** match against the target job description based on transparent keyword matching and TF-IDF similarity. This report is a portfolio-project analysis, not an official hiring score or real ATS prediction.

## Match Score Breakdown

| Metric | Score |
| --- | ---: |
| Overall Match Score | {scores['overall_match_score']:.1f}% |
| TF-IDF Similarity | {scores['tfidf_similarity']:.1f}% |
| Technical Skills Match | {scores['technical_skills_match']:.1f}% |
| Business / Domain Match | {scores['business_domain_match']:.1f}% |
| Tools Match | {scores['tools_match']:.1f}% |
| Missing Keywords Count | {int(scores['missing_keywords_count'])} |

## Matched Keywords

{_format_keyword_section(result['matched_keywords'])}

## Missing Keywords

{_format_keyword_section(result['missing_keywords'])}

## Weakly Represented Terms

{_format_keyword_section(result['weakly_represented_terms'])}

## Evidence Gap Analysis

{_format_evidence_gap_table(result['evidence_gap_table'])}

## Strength Areas

{strength_lines}

## Resume Improvement Suggestions

{suggestion_lines}

## Truthfulness Guardrails

{guardrail_lines}

## Optional LLM-Ready Prompt

```text
{build_llm_ready_prompt(result)}
```
"""

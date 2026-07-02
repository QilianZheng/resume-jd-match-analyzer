from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.evidence_mapper import create_evidence_gap_table
from src.keyword_extractor import (
    KEYWORD_CATEGORIES,
    compare_keywords,
    extract_keywords,
)
from src.preprocessing import preprocess_text


TECHNICAL_SCORE_CATEGORIES = [
    "Technical Skills",
    "Analytics Methods",
]

BUSINESS_DOMAIN_SCORE_CATEGORIES = [
    "Business Skills",
    "Finance / Energy / Market Analytics Terms",
    "Product Analytics Terms",
    "Role Verbs",
]

TOOLS_SCORE_CATEGORIES = [
    "BI / Visualization Tools",
    "Programming / Data Tools",
]


def calculate_tfidf_similarity(resume_text: str, jd_text: str) -> float:
    """Calculate TF-IDF cosine similarity as a 0-100 percentage."""
    processed_resume = preprocess_text(resume_text)
    processed_jd = preprocess_text(jd_text)

    if not processed_resume or not processed_jd:
        return 0.0

    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vectorizer.fit_transform([processed_resume, processed_jd])
    similarity = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
    return round(float(similarity) * 100, 2)


def _flatten_keywords(keywords_by_category: dict[str, list[str]], categories: list[str]) -> set[str]:
    """Flatten selected keyword categories into one set."""
    keywords: set[str] = set()
    for category in categories:
        keywords.update(keywords_by_category.get(category, []))
    return keywords


def calculate_category_match(
    resume_keywords: dict[str, list[str]],
    jd_keywords: dict[str, list[str]],
    categories: list[str],
) -> float:
    """Calculate the share of job-description keywords also found in the resume."""
    resume_terms = _flatten_keywords(resume_keywords, categories)
    jd_terms = _flatten_keywords(jd_keywords, categories)

    if not jd_terms:
        return 0.0

    matched_terms = resume_terms & jd_terms
    return round((len(matched_terms) / len(jd_terms)) * 100, 2)


def _count_keywords(keywords_by_category: dict[str, list[str]]) -> int:
    """Count all keywords across categories."""
    return sum(len(keywords) for keywords in keywords_by_category.values())


def build_strength_areas(matched_keywords: dict[str, list[str]]) -> list[str]:
    """Summarize strongest keyword groups."""
    strengths = []
    for category, keywords in matched_keywords.items():
        if len(keywords) >= 2:
            preview = ", ".join(keywords[:5])
            strengths.append(f"{category}: matched terms include {preview}.")

    if strengths:
        return strengths[:5]
    return ["No strong keyword clusters were found. Add truthful evidence where relevant."]


def build_improvement_suggestions(
    missing_keywords: dict[str, list[str]],
    weakly_represented_terms: dict[str, list[str]],
) -> list[str]:
    """Create truthful resume improvement suggestions from gaps and weak terms."""
    suggestions = []

    for category, keywords in missing_keywords.items():
        if keywords:
            preview = ", ".join(keywords[:5])
            suggestions.append(
                f"For {category}, consider whether your real experience supports adding evidence for: {preview}."
            )

    weak_terms = []
    for keywords in weakly_represented_terms.values():
        weak_terms.extend(keywords)
    if weak_terms:
        preview = ", ".join(sorted(set(weak_terms))[:8])
        suggestions.append(
            f"Strengthen weakly represented matched terms with specific project context, tools, and outcomes: {preview}."
        )

    if not suggestions:
        suggestions.append(
            "The current resume covers the extracted job-description keywords well. Review clarity, impact, and evidence next."
        )

    return suggestions[:8]


def calculate_match_scores(resume_text: str, jd_text: str) -> dict:
    """Calculate transparent, rule-based portfolio match metrics.

    These scores are approximate project metrics for structured comparison.
    They are not official ATS scores and should not be presented as hiring predictions.
    """
    resume_keywords = extract_keywords(resume_text)
    jd_keywords = extract_keywords(jd_text)
    keyword_comparison = compare_keywords(resume_keywords, jd_keywords, resume_text)
    evidence_gap_table = create_evidence_gap_table(
        keyword_comparison["matched_keywords"],
        keyword_comparison["missing_keywords"],
        keyword_comparison["weakly_represented_terms"],
    )

    tfidf_similarity = calculate_tfidf_similarity(resume_text, jd_text)
    technical_score = calculate_category_match(
        resume_keywords,
        jd_keywords,
        TECHNICAL_SCORE_CATEGORIES,
    )
    business_domain_score = calculate_category_match(
        resume_keywords,
        jd_keywords,
        BUSINESS_DOMAIN_SCORE_CATEGORIES,
    )
    tools_score = calculate_category_match(
        resume_keywords,
        jd_keywords,
        TOOLS_SCORE_CATEGORIES,
    )

    # Weighted transparent score for this portfolio app. This is not an ATS score.
    overall_score = round(
        (technical_score * 0.35)
        + (business_domain_score * 0.25)
        + (tools_score * 0.25)
        + (tfidf_similarity * 0.15),
        2,
    )

    scores = {
        "overall_match_score": overall_score,
        "tfidf_similarity": tfidf_similarity,
        "technical_skills_match": technical_score,
        "business_domain_match": business_domain_score,
        "tools_match": tools_score,
        "missing_keywords_count": _count_keywords(keyword_comparison["missing_keywords"]),
    }

    return {
        "scores": scores,
        "resume_keywords": resume_keywords,
        "job_description_keywords": jd_keywords,
        "matched_keywords": keyword_comparison["matched_keywords"],
        "missing_keywords": keyword_comparison["missing_keywords"],
        "weakly_represented_terms": keyword_comparison["weakly_represented_terms"],
        "evidence_gap_table": evidence_gap_table,
        "strength_areas": build_strength_areas(keyword_comparison["matched_keywords"]),
        "improvement_suggestions": build_improvement_suggestions(
            keyword_comparison["missing_keywords"],
            keyword_comparison["weakly_represented_terms"],
        ),
    }

import re
from collections import Counter


KEYWORD_CATEGORIES = {
    "Technical Skills": [
        "data analysis",
        "requirements analysis",
        "statistical analysis",
        "data cleaning",
        "data modeling",
        "etl",
        "forecasting",
        "machine learning",
        "sql",
        "python",
        "excel",
    ],
    "Analytics Methods": [
        "a/b testing",
        "cohort analysis",
        "segmentation",
        "regression",
        "hypothesis testing",
        "root cause analysis",
        "trend analysis",
        "variance analysis",
        "exploratory analysis",
    ],
    "BI / Visualization Tools": [
        "tableau",
        "power bi",
        "dashboard",
        "data visualization",
        "looker",
        "qlik",
        "matplotlib",
        "plotly",
    ],
    "Programming / Data Tools": [
        "pandas",
        "numpy",
        "scikit-learn",
        "jupyter",
        "git",
        "api",
        "csv",
        "database",
        "snowflake",
        "bigquery",
    ],
    "Business Skills": [
        "stakeholder",
        "kpi",
        "requirements gathering",
        "process improvement",
        "business case",
        "reporting",
        "presentation",
        "communication",
        "documentation",
        "decision support",
    ],
    "Finance / Energy / Market Analytics Terms": [
        "financial modeling",
        "budgeting",
        "revenue",
        "pricing",
        "market analysis",
        "market analytics",
        "energy",
        "oil",
        "gas",
        "commodity",
        "risk analysis",
        "margin",
    ],
    "Product Analytics Terms": [
        "product analytics",
        "user behavior",
        "conversion",
        "retention",
        "funnel",
        "activation",
        "churn",
        "experiment",
        "roadmap",
        "feature adoption",
    ],
    "Role Verbs": [
        "analyze",
        "build",
        "automate",
        "develop",
        "visualize",
        "measure",
        "present",
        "collaborate",
        "document",
        "optimize",
        "translate",
    ],
}

KEYWORD_ALIASES = {
    "a/b testing": ["a/b testing", "ab testing", "a b testing", "split testing"],
    "api": ["api", "apis"],
    "business case": ["business case", "business cases"],
    "csv": ["csv", "csvs"],
    "dashboard": ["dashboard", "dashboards"],
    "data visualization": ["data visualization", "data visualisation", "visualization", "visualisation"],
    "etl": ["etl", "extract transform load"],
    "excel": ["excel", "microsoft excel"],
    "feature adoption": ["feature adoption", "adoption"],
    "financial modeling": ["financial modeling", "financial modelling"],
    "kpi": ["kpi", "kpis", "key performance indicator", "key performance indicators"],
    "machine learning": ["machine learning", "ml"],
    "market analysis": ["market analysis", "market analyses"],
    "power bi": ["power bi", "powerbi"],
    "requirements gathering": ["requirements gathering", "requirements elicitation"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "sql": ["sql", "structured query language"],
    "stakeholder": ["stakeholder", "stakeholders"],
}


def all_keywords() -> list[str]:
    """Return all canonical keywords from all categories."""
    keywords = []
    for category_keywords in KEYWORD_CATEGORIES.values():
        keywords.extend(category_keywords)
    return sorted(set(keywords))


def _keyword_variants(keyword: str) -> list[str]:
    """Return canonical and alias variants for a keyword."""
    variants = [keyword]
    variants.extend(KEYWORD_ALIASES.get(keyword, []))
    return sorted(set(variants), key=len, reverse=True)


def _variant_pattern(variant: str) -> str:
    """Build a forgiving regex pattern for one keyword variant."""
    escaped = re.escape(variant.lower())
    escaped = escaped.replace(r"\ ", r"\s+")
    return escaped


def keyword_pattern(keyword: str) -> re.Pattern[str]:
    """Compile a regex that matches a keyword or its aliases."""
    variant_patterns = [_variant_pattern(variant) for variant in _keyword_variants(keyword)]
    joined = "|".join(variant_patterns)
    return re.compile(rf"(?<![a-z0-9])(?:{joined})(?![a-z0-9])", flags=re.IGNORECASE)


def extract_keywords(text: str) -> dict[str, list[str]]:
    """Extract categorized keywords found in text."""
    found: dict[str, list[str]] = {}
    for category, keywords in KEYWORD_CATEGORIES.items():
        category_matches = []
        for keyword in keywords:
            if keyword_pattern(keyword).search(text or ""):
                category_matches.append(keyword)
        found[category] = sorted(category_matches)
    return found


def count_keyword_occurrences(text: str, keywords: list[str] | None = None) -> Counter:
    """Count canonical keyword occurrences in text."""
    selected_keywords = keywords or all_keywords()
    counts = Counter()
    for keyword in selected_keywords:
        counts[keyword] = len(keyword_pattern(keyword).findall(text or ""))
    return counts


def compare_keywords(
    resume_keywords: dict[str, list[str]],
    jd_keywords: dict[str, list[str]],
    resume_text: str,
) -> dict[str, dict[str, list[str]]]:
    """Compare resume and job-description keywords by category."""
    resume_counts = count_keyword_occurrences(resume_text)
    matched: dict[str, list[str]] = {}
    missing: dict[str, list[str]] = {}
    weak: dict[str, list[str]] = {}

    for category in KEYWORD_CATEGORIES:
        resume_set = set(resume_keywords.get(category, []))
        jd_set = set(jd_keywords.get(category, []))
        matched_terms = sorted(resume_set & jd_set)
        missing_terms = sorted(jd_set - resume_set)
        weak_terms = sorted(term for term in matched_terms if resume_counts[term] == 1)

        matched[category] = matched_terms
        missing[category] = missing_terms
        weak[category] = weak_terms

    return {
        "matched_keywords": matched,
        "missing_keywords": missing,
        "weakly_represented_terms": weak,
    }

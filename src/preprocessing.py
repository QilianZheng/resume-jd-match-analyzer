import re
import string


IMPORTANT_TERM_REPLACEMENTS = {
    "a/b testing": "ab_testing",
    "ab testing": "ab_testing",
    "power bi": "power_bi",
    "machine learning": "machine_learning",
    "financial modeling": "financial_modeling",
    "data visualization": "data_visualization",
    "business intelligence": "business_intelligence",
    "market analytics": "market_analytics",
    "energy analytics": "energy_analytics",
    "product analytics": "product_analytics",
    "data analysis": "data_analysis",
    "data cleaning": "data_cleaning",
    "data modeling": "data_modeling",
    "requirements gathering": "requirements_gathering",
    "stakeholder management": "stakeholder_management",
}

PROTECTED_TOKENS = {
    "sql",
    "python",
    "tableau",
    "power_bi",
    "excel",
    "machine_learning",
    "ab_testing",
    "dashboard",
    "dashboards",
    "stakeholder",
    "stakeholders",
    "kpi",
    "kpis",
    "etl",
    "forecasting",
    "financial_modeling",
    "data_visualization",
    "business_intelligence",
}

STOPWORDS = {
    "a",
    "about",
    "above",
    "after",
    "again",
    "against",
    "all",
    "am",
    "an",
    "and",
    "any",
    "are",
    "as",
    "at",
    "be",
    "because",
    "been",
    "before",
    "being",
    "below",
    "between",
    "both",
    "but",
    "by",
    "can",
    "did",
    "do",
    "does",
    "doing",
    "down",
    "during",
    "each",
    "few",
    "for",
    "from",
    "further",
    "had",
    "has",
    "have",
    "having",
    "he",
    "her",
    "here",
    "hers",
    "herself",
    "him",
    "himself",
    "his",
    "how",
    "i",
    "if",
    "in",
    "into",
    "is",
    "it",
    "its",
    "itself",
    "just",
    "me",
    "more",
    "most",
    "my",
    "myself",
    "no",
    "nor",
    "not",
    "now",
    "of",
    "off",
    "on",
    "once",
    "only",
    "or",
    "other",
    "our",
    "ours",
    "ourselves",
    "out",
    "over",
    "own",
    "same",
    "she",
    "should",
    "so",
    "some",
    "such",
    "than",
    "that",
    "the",
    "their",
    "theirs",
    "them",
    "themselves",
    "then",
    "there",
    "these",
    "they",
    "this",
    "those",
    "through",
    "to",
    "too",
    "under",
    "until",
    "up",
    "very",
    "was",
    "we",
    "were",
    "what",
    "when",
    "where",
    "which",
    "while",
    "who",
    "whom",
    "why",
    "with",
    "you",
    "your",
    "yours",
    "yourself",
    "yourselves",
}


def normalize_important_terms(text: str) -> str:
    """Protect important multi-word analytics terms before punctuation cleanup."""
    normalized = text
    for phrase, replacement in IMPORTANT_TERM_REPLACEMENTS.items():
        pattern = re.compile(rf"\b{re.escape(phrase)}\b", flags=re.IGNORECASE)
        normalized = pattern.sub(replacement, normalized)
    return normalized


def preprocess_text(text: str) -> str:
    """Lowercase, remove punctuation and stopwords, and normalize whitespace."""
    if not text:
        return ""

    text = normalize_important_terms(text.lower())
    punctuation_to_space = str.maketrans({char: " " for char in string.punctuation if char != "_"})
    text = text.translate(punctuation_to_space)
    text = re.sub(r"\s+", " ", text).strip()

    tokens = []
    for token in text.split():
        if token in PROTECTED_TOKENS or token not in STOPWORDS:
            tokens.append(token)

    return " ".join(tokens)

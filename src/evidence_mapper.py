from src.keyword_extractor import KEYWORD_CATEGORIES


STRONG_MATCH_ACTION = "Keep the term and quantify usage if possible."
WEAK_MATCH_ACTION = "Add concrete project context, tools, or outcomes only if true."
MISSING_ACTION = "Add only if real experience supports it; otherwise treat as a learning gap."


def _ordered_categories(*keyword_groups: dict[str, list[str]]) -> list[str]:
    """Return known categories first, followed by any unexpected categories."""
    discovered = set()
    for group in keyword_groups:
        discovered.update(group.keys())

    ordered = [category for category in KEYWORD_CATEGORIES if category in discovered]
    ordered.extend(sorted(discovered - set(ordered)))
    return ordered


def create_evidence_gap_table(
    matched_keywords: dict[str, list[str]],
    missing_keywords: dict[str, list[str]],
    weakly_represented_terms: dict[str, list[str]],
) -> list[dict[str, str]]:
    """Create a truthfulness-aware evidence gap table.

    The table maps keyword status to the type of resume gap and a recommended
    action. It does not suggest adding unsupported experience.
    """
    rows: list[dict[str, str]] = []

    for category in _ordered_categories(
        matched_keywords,
        missing_keywords,
        weakly_represented_terms,
    ):
        weak_terms = set(weakly_represented_terms.get(category, []))
        matched_terms = set(matched_keywords.get(category, []))
        missing_terms = set(missing_keywords.get(category, []))

        for keyword in sorted(matched_terms):
            if keyword in weak_terms:
                rows.append(
                    {
                        "Category": category,
                        "Keyword": keyword,
                        "Status": "Weakly Represented",
                        "Gap Type": "Language Gap",
                        "Recommended Action": WEAK_MATCH_ACTION,
                    }
                )
            else:
                rows.append(
                    {
                        "Category": category,
                        "Keyword": keyword,
                        "Status": "Matched",
                        "Gap Type": "Strong Match",
                        "Recommended Action": STRONG_MATCH_ACTION,
                    }
                )

        for keyword in sorted(weak_terms - matched_terms):
            rows.append(
                {
                    "Category": category,
                    "Keyword": keyword,
                    "Status": "Weakly Represented",
                    "Gap Type": "Language Gap",
                    "Recommended Action": WEAK_MATCH_ACTION,
                }
            )

        for keyword in sorted(missing_terms):
            rows.append(
                {
                    "Category": category,
                    "Keyword": keyword,
                    "Status": "Missing",
                    "Gap Type": "Evidence Gap",
                    "Recommended Action": MISSING_ACTION,
                }
            )

    return rows

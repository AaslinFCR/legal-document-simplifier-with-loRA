from __future__ import annotations

import re


LEGAL_REPLACEMENTS = {
    "hereinafter": "from now on",
    "thereof": "of that",
    "whereas": "because / considering that",
    "notwithstanding": "despite",
    "petitioner": "person who filed the case",
    "respondent": "person responding to the case",
    "maintenance": "financial support",
    "interim": "temporary",
    "custody": "care and responsibility of a child",
    "matrimonial": "marriage-related",
    "decree": "court order",
    "affidavit": "sworn written statement",
    "solemnized": "formally performed",
    "restitution of conjugal rights": "request for a spouse to resume living together",
    "desertion": "leaving the spouse without reasonable cause",
}


STATUTE_PATTERNS = [
    r"Section\s+\d+[A-Za-z]?(?:\(\d+\))?",
    r"Sec\.\s*\d+[A-Za-z]?",
    r"Article\s+\d+",
    r"Hindu Marriage Act,?\s*1955",
    r"Special Marriage Act,?\s*1954",
    r"Domestic Violence Act,?\s*2005",
    r"Family Courts Act,?\s*1984",
    r"Guardians and Wards Act,?\s*1890",
    r"CrPC|Code of Criminal Procedure",
]


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    text = normalize_text(text)
    if not text:
        return []
    return [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", text) if sentence.strip()]


def plain_language(sentence: str) -> str:
    simplified = sentence
    for legal_word, replacement in LEGAL_REPLACEMENTS.items():
        simplified = re.sub(
            rf"\b{re.escape(legal_word)}\b",
            replacement,
            simplified,
            flags=re.IGNORECASE,
        )
    simplified = re.sub(r"\bshall\b", "must", simplified, flags=re.IGNORECASE)
    simplified = re.sub(r"\bhereto\b", "to this document", simplified, flags=re.IGNORECASE)
    simplified = re.sub(r"\bprior to\b", "before", simplified, flags=re.IGNORECASE)
    simplified = re.sub(r"\bsubsequent to\b", "after", simplified, flags=re.IGNORECASE)
    return simplified


def extract_entities(text: str) -> dict[str, list[str]]:
    date_patterns = [
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s+\d{4}\b",
    ]
    money_pattern = r"(?:Rs\.?|INR|₹)\s?\d[\d,]*(?:\.\d+)?"
    party_pattern = r"\b(?:petitioner|respondent|applicant|wife|husband|minor child|daughter|son)\b"

    statutes: list[str] = []
    for pattern in STATUTE_PATTERNS:
        statutes.extend(re.findall(pattern, text, flags=re.IGNORECASE))

    dates: list[str] = []
    for pattern in date_patterns:
        dates.extend(re.findall(pattern, text, flags=re.IGNORECASE))

    return {
        "dates": sorted(set(dates)),
        "amounts": sorted(set(re.findall(money_pattern, text, flags=re.IGNORECASE))),
        "parties": sorted(set(match.title() for match in re.findall(party_pattern, text, flags=re.IGNORECASE))),
        "legal_references": sorted(set(ref.strip() for ref in statutes)),
    }


def important_sentences(sentences: list[str], limit: int = 6) -> list[str]:
    keywords = (
        "court",
        "petition",
        "maintenance",
        "custody",
        "divorce",
        "domestic violence",
        "order",
        "section",
        "act",
        "minor",
        "cruelty",
        "desertion",
        "relief",
        "hearing",
    )
    scored = []
    for index, sentence in enumerate(sentences):
        score = sum(1 for keyword in keywords if keyword in sentence.lower())
        score += min(len(sentence.split()) / 30, 2)
        if re.search(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|₹|Rs\.?|INR|Section", sentence, re.IGNORECASE):
            score += 2
        scored.append((score, index, sentence))

    top = sorted(scored, key=lambda item: (-item[0], item[1]))[:limit]
    return [plain_language(sentence) for _, _, sentence in sorted(top, key=lambda item: item[1])]


def summarize(text: str) -> str:
    sentences = split_sentences(text)
    if not sentences:
        return "No readable legal text was found."
    selected = important_sentences(sentences, limit=3)
    return " ".join(selected)


def simplify_document(text: str) -> dict[str, object]:
    clean = normalize_text(text)
    sentences = split_sentences(clean)
    key_points = important_sentences(sentences, limit=7)
    entities = extract_entities(clean)

    simple_sections = []
    if key_points:
        simple_sections.append("Plain-language explanation:")
        simple_sections.extend(f"- {point}" for point in key_points)
    else:
        simple_sections.append("The document is too short or unclear to simplify reliably.")

    simple_sections.append("")
    simple_sections.append("What to check next:")
    simple_sections.append("- Confirm the court name, case number, party names, and hearing dates.")
    simple_sections.append("- Check whether the document asks you to file a reply, appear in court, pay an amount, or produce evidence.")
    simple_sections.append("- Speak with a qualified family-law lawyer before making legal decisions.")

    warnings = [
        "This is legal information, not legal advice.",
        "Indian family-law outcomes depend on religion, personal law, facts, jurisdiction, and current court practice.",
    ]

    return {
        "simplified_text": "\n".join(simple_sections),
        "summary": summarize(clean),
        "key_points": key_points,
        "extracted_entities": entities,
        "warnings": warnings,
    }

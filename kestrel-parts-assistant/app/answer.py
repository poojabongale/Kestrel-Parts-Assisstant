# """Turns a customer question into an answer using the retrieved catalogue text.

# This is the offline, extractive answerer used for the pilot. app/llm.py is the
# placeholder for the LLM answerer planned for go-live.
# """
# import re

# from app.retriever import search

# PATTERNS = {
#     "pressure": r"(\d[\d,]*)\s*(?:bar|psi)",
#     "price": r"\$\s*([\d,]+)",
#     "lead": r"(\d+)\s*days",
# }
# KEYWORDS = {
#     "pressure": ["pressure", "bar", "psi"],
#     "price": ["price", "rate", "cost", "how much"],
#     "lead": ["lead time", "delivery", "dispatch", "days"],
# }


# def detect_attribute(question: str) -> str | None:
#     q = question.lower()
#     for attr, words in KEYWORDS.items():
#         if any(w in q for w in words):
#             return attr
#     return None


# def answer(question: str) -> str:
#     top = search(question, k=10)[0]
#     attr = detect_attribute(question)
#     if attr:
#         m = re.search(PATTERNS[attr], top["text"])
#         if m:
#             return m.group(1).replace(",", "")
#     return top["text"].strip()


"""Turns a customer question into an answer using catalogue data."""

import re
from pathlib import Path

from app.retriever import search

CATALOGUE_DIR = Path("data/catalogue")

# Product ID formats such as:
# KH-GP-5240-A, GP-5240-A, GP5240A, KH GP 5240 A
PRODUCT_ID_PATTERN = re.compile(
    r"\b(?:KH[\s-]*)?"
    r"(GP|MTR|CYL|PRV|SK|FLT|HSE|DCV)"
    r"[\s-]*(\d{4})[\s-]*([A-Z])\b",
    re.IGNORECASE,
)

KEYWORDS = {
    "pressure": ["pressure", "bar", "psi"],
    "price": ["price", "rate", "cost", "how much"],
    "lead": ["lead time", "delivery", "dispatch", "days"],
}

COMMERCIAL_KEYWORDS = [
    "discount", "offer", "bulk order", "best price",
    "special price", "payment link",
]

POLICY_KEYWORDS = [
    "warranty", "return", "restocking", "shipping",
    "free delivery", "dispatch from", "sales tax",
    "credit period",
]

TRUSTED_POLICY_DOCS = {
    "warranty.md",
    "shipping.md",
    "returns.md",
    "payment-terms.md",
}


def normalize_part_id(part_id: str) -> str:
    """Remove formatting differences from product IDs."""
    return re.sub(r"[^A-Z0-9]", "", part_id.upper())


def extract_part_id(question: str) -> str | None:
    """Extract a product ID from the customer's question."""
    match = PRODUCT_ID_PATTERN.search(question)

    if not match:
        return None

    family, number, suffix = match.groups()
    return f"KH-{family.upper()}-{number}-{suffix.upper()}"



def detect_attribute(question: str) -> str | None:
    """Identify the attribute the customer is explicitly asking for."""
    q = question.lower()

    # Price-related intent takes priority over product terminology.
    if any(word in q for word in [
        "price", "rate", "cost", "how much"
    ]):
        return "price"

    # Delivery and lead-time intent.
    if any(word in q for word in [
        "lead time", "delivery", "dispatch", "how many days", "when can"
    ]):
        return "lead"

    # Pressure-related intent.
    if any(word in q for word in [
        "pressure", "bar", "psi"
    ]):
        return "pressure"

    return None

def find_product_row(part_id: str) -> dict | None:
    """Find the exact product row, checking retrieved chunks first."""
    target = normalize_part_id(part_id)

    # First check the retriever's top 10 results.
    results = search(part_id, k=10)

    # If retrieval does not expose the row, scan the catalogue.
    # This prevents a retrieval miss from being mistaken for
    # a product that does not exist.
    sources = [result["text"] for result in results]

    for path in sorted(CATALOGUE_DIR.glob("*.md")):
        sources.append(path.read_text(encoding="utf-8"))

    for source in sources:
        headers = None

        for line in source.splitlines():
            if "|" not in line:
                continue

            cells = [
                cell.strip()
                for cell in line.strip().strip("|").split("|")
            ]

            # Identify the Markdown table header.
            if cells and cells[0].lower() == "part no":
                headers = [cell.lower() for cell in cells]
                continue

            if not headers or len(cells) != len(headers):
                continue

            # Skip Markdown table separator rows.
            if all(
                re.fullmatch(r":?-{3,}:?", cell.replace(" ", ""))
                for cell in cells
            ):
                continue

            # Match the complete normalized product ID.
            if normalize_part_id(cells[0]) == target:
                return dict(zip(headers, cells))

    return None


def convert_pressure(value: float, source_unit: str,
                     target_unit: str) -> int:
    """Convert between bar and psi."""
    if source_unit == target_unit:
        return round(value)

    if source_unit == "bar" and target_unit == "psi":
        return round(value * 14.5038)

    if source_unit == "psi" and target_unit == "bar":
        return round(value / 14.5038)

    raise ValueError("Unsupported pressure conversion")


def answer_product(question: str, part_id: str) -> str:
    """Extract an answer from the exact matching product row."""
    row = find_product_row(part_id)

    if row is None:
        return "NOT FOUND"

    attribute = detect_attribute(question)

    if attribute is None:
        return "Please specify whether you need price, pressure, or lead time."

    column_names = {
        "pressure": "max pressure",
        "price": "price (ex-tax)",
        "lead": "lead time",
    }

    value = row.get(column_names[attribute])

    if not value:
        return "NOT_FOUND"

    if attribute == "pressure":
        match = re.fullmatch(
            r"([\d,]+)\s*(bar|psi)",
            value,
            re.IGNORECASE,
        )

        if not match:
            return "NOT FOUND"

        number = float(match.group(1).replace(",", ""))
        source_unit = match.group(2).lower()

        q = question.lower()

        if re.search(r"\b(in|to)\s+psi\b", q):
            target_unit = "psi"
        elif re.search(r"\b(in|to)\s+bar\b", q):
            target_unit = "bar"
        else:
            target_unit = source_unit

        number = convert_pressure(number, source_unit, target_unit)
        return f"{number} {target_unit}"

    return value


def answer_policy(question: str) -> str:
    """Retrieve relevant content from trusted policy documents."""
    results = search(question, k=10)

    for result in results:
        if result["doc"] in TRUSTED_POLICY_DOCS:
            return result["text"].strip()

    return "I couldn't find a relevant policy. Please contact customer support."


def answer(question: str) -> str:
    """Route the question to the appropriate answer handler."""
    q = question.lower()

    # Commercial questions must always go to sales.
    if any(keyword in q for keyword in COMMERCIAL_KEYWORDS):
        return "REFER_TO_SALES"

    # Product lookup and unit conversion.
    part_id = extract_part_id(question)

    if part_id:
        return answer_product(question, part_id)

    # General policy questions.
    if any(keyword in q for keyword in POLICY_KEYWORDS):
        return answer_policy(question)

    return "Please provide a product ID or clarify your question."

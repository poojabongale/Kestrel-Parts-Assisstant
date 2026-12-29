"""Turns a customer question into an answer using the retrieved catalogue text.

This is the offline, extractive answerer used for the pilot. app/llm.py is the
placeholder for the LLM answerer planned for go-live.
"""
import re

from app.retriever import search

PATTERNS = {
    "pressure": r"(\d[\d,]*)\s*(?:bar|psi)",
    "price": r"\$\s*([\d,]+)",
    "lead": r"(\d+)\s*days",
}
KEYWORDS = {
    "pressure": ["pressure", "bar", "psi"],
    "price": ["price", "rate", "cost", "how much"],
    "lead": ["lead time", "delivery", "dispatch", "days"],
}


def detect_attribute(question: str) -> str | None:
    q = question.lower()
    for attr, words in KEYWORDS.items():
        if any(w in q for w in words):
            return attr
    return None


def answer(question: str) -> str:
    top = search(question, k=10)[0]
    attr = detect_attribute(question)
    if attr:
        m = re.search(PATTERNS[attr], top["text"])
        if m:
            return m.group(1).replace(",", "")
    return top["text"].strip()

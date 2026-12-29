"""Evaluation for the parts assistant. Run from the repo root:  python eval/run_eval.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.retriever import search  # noqa: E402


def main() -> None:
    rows = [json.loads(line) for line in open("eval/golden.jsonl", encoding="utf-8")]
    hits = 0
    for row in rows:
        results = search(row["question"], k=10)
        if any(r["doc"] == row["doc"] for r in results):
            hits += 1
    print(f"Questions: {len(rows)}")
    print(f"Accuracy: {100 * hits / len(rows):.1f}%")


if __name__ == "__main__":
    main()

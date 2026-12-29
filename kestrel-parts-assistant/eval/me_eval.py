
"""Evaluate answer correctness using the golden evaluation dataset."""

import json
import re
import sys
from pathlib import Path

# Allow imports from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.answer import answer


GOLDEN_FILE = Path("eval/golden.jsonl")


def normalize(value: str) -> str:
    """Normalize formatting before comparing expected and actual answers."""
    value = value.lower()
    value = value.replace(",", "")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def is_correct(expected: str, actual: str) -> bool:
    """Compare the expected answer with the assistant's response."""
    expected_normalized = normalize(str(expected))
    actual_normalized = normalize(str(actual))

    return expected_normalized in actual_normalized


def main():
    rows = [
        json.loads(line)
        for line in GOLDEN_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    results = []
    correct = 0

    for row in rows:
        question = row["question"]
        expected = str(row["answer"])

        actual = answer(question)
        passed = is_correct(expected, actual)

        if passed:
            correct += 1

        results.append({
            "id": row["id"],
            "question": question,
            "expected": expected,
            "actual": actual,
            "passed": passed,
        })

    total = len(results)
    accuracy = (correct / total * 100) if total else 0

    print("\n========== ANSWER EVALUATION ==========")
    print(f"Total questions : {total}")
    print(f"Correct answers : {correct}")
    print(f"Incorrect       : {total - correct}")
    print(f"Answer accuracy : {accuracy:.2f}%")

    print("\n========== FAILED QUESTIONS ==========")

    failures = [result for result in results if not result["passed"]]

    if not failures:
        print("No failures found.")
    else:
        for result in failures:
            print(f"\nID       : {result['id']}")
            print(f"Question : {result['question']}")
            print(f"Expected : {result['expected']}")
            print(f"Actual   : {result['actual']}")

    print("\n=======================================")


if __name__ == "__main__":
    main()

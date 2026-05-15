from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.simplifier import simplify_document


def compression_ratio(source: str, simplified: str) -> float:
    source_words = max(len(source.split()), 1)
    return round(len(simplified.split()) / source_words, 3)


def main() -> None:
    dataset_path = Path("data/sample_family_law_dataset.jsonl")
    rows = [json.loads(line) for line in dataset_path.read_text(encoding="utf-8").splitlines()]
    scores = []

    for row in rows:
        source = row["input"]
        result = simplify_document(source)
        ratio = compression_ratio(source, result["summary"])
        has_key_points = bool(result["key_points"])
        scores.append({"ratio": ratio, "has_key_points": has_key_points})
        print(json.dumps({"input": source, "summary": result["summary"], "ratio": ratio}, indent=2))

    avg_ratio = sum(item["ratio"] for item in scores) / len(scores)
    coverage = sum(1 for item in scores if item["has_key_points"]) / len(scores)
    print(f"Average summary ratio: {avg_ratio:.3f}")
    print(f"Key-point coverage: {coverage:.0%}")


if __name__ == "__main__":
    main()

"""Run the five agreed K3 retrieval benchmarks.

This script intentionally refuses the mock embedder unless ``--allow-mock`` is
passed.  Mock vectors are appropriate for tests only and do not provide a valid
semantic comparison of the two chunking strategies.

Run from the lab directory:
    $env:EMBEDDING_PROVIDER = "local"
    python scripts/evaluate_k3.py
"""
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ingest import build_knowledge_base  # noqa: E402
from src import FixedSizeChunker, LocalEmbedder, RecursiveChunker, _mock_embed  # noqa: E402


@dataclass(frozen=True)
class Benchmark:
    question: str
    expected_doc_id: str
    metadata_filter: dict[str, str] | None = None


BENCHMARKS = [
    Benchmark(
        "How many items can an undergraduate student borrow and for how long?",
        "vinuni-library-undergraduate-services",
    ),
    Benchmark(
        "When did the Spring 2026 SIS registration portal open?",
        "vinuni-spring-2026-registration-announcement",
    ),
    Benchmark(
        "What status confirms that a course is registered?",
        "vinuni-course-registration-guide",
    ),
    Benchmark(
        "How much is the Educational Development Grant?",
        "vinuni-financial-regulations-scholarship",
    ),
    Benchmark(
        "Which students may use a group study room?",
        "vinuni-library-undergraduate-services",
        {"audience": "student", "department": "library"},
    ),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate K3 retrieval strategies.")
    parser.add_argument("--data-dir", default="data/k3_university")
    parser.add_argument("--allow-mock", action="store_true", help="Diagnostic only; do not use results in the report.")
    return parser.parse_args()


def get_embedder(allow_mock: bool):
    provider = os.getenv("EMBEDDING_PROVIDER", "local").strip().lower()
    if provider == "mock" and allow_mock:
        return _mock_embed, "mock (diagnostic only)"
    if provider != "local":
        raise RuntimeError("Benchmark requires EMBEDDING_PROVIDER=local (or mock with --allow-mock).")
    try:
        embedder = LocalEmbedder()
    except Exception as exc:
        raise RuntimeError(
            "Không khởi tạo được LocalEmbedder. Cài requirements-local.txt bằng Python 3.11, "
            "sau đó đặt EMBEDDING_PROVIDER=local."
        ) from exc
    return embedder, embedder._backend_name


def evaluate_strategy(name: str, chunker, data_dir: str, embedder) -> None:
    store = build_knowledge_base(data_dir, embedder, chunker=chunker, collection_name=f"k3_eval_{name}")
    print(f"\n=== {name}: {store.get_collection_size()} chunks ===")
    top3_hits = 0
    for index, benchmark in enumerate(BENCHMARKS, start=1):
        if benchmark.metadata_filter:
            results = store.search_with_filter(benchmark.question, top_k=3, metadata_filter=benchmark.metadata_filter)
        else:
            results = store.search(benchmark.question, top_k=3)
        retrieved_ids = [result["metadata"].get("doc_id", result["id"]) for result in results]
        hit = benchmark.expected_doc_id in retrieved_ids
        top3_hits += hit
        print(f"{index}. {'HIT' if hit else 'MISS'} | expected={benchmark.expected_doc_id}")
        print(f"   top-3={retrieved_ids}")
        print(f"   scores={[round(result['score'], 4) for result in results]}")
    print(f"Top-3 retrieval: {top3_hits}/5")


def main() -> int:
    args = parse_args()
    try:
        embedder, backend = get_embedder(args.allow_mock)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"Embedding backend: {backend}")
    if args.allow_mock:
        print("WARNING: Mock scores are not valid semantic benchmark results.")
    evaluate_strategy("fixed_300_overlap_50", FixedSizeChunker(300, 50), args.data_dir, embedder)
    evaluate_strategy(
        "recursive_heading_300",
        RecursiveChunker(["\n## ", "\n# ", "\n\n", "\n", ". ", " ", ""], 300),
        args.data_dir,
        embedder,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

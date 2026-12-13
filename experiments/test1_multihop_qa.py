"""Test 1: comparable multi-hop QA evaluation for HippoRAG 2, HippoRAG 1, and GraphRAG.

The three systems should produce prediction files with this shape::

    [{"question": "...", "answer": "...", "retrieved_docs": ["..."]}]

The script evaluates all available system files against the selected dataset and
prints a PrettyTable.  HippoRAG 2 can also be run directly with ``--run-hipporag2``.
This keeps generation and evaluation separate, so each system can use its own
virtual environment while the scoring remains identical.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

from prettytable import PrettyTable


ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "reproduce" / "dataset"
DEFAULT_OUTPUT_DIR = ROOT / "outputs" / "test1"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _tokens(value: Any) -> list[str]:
    if isinstance(value, list):
        value = " ".join(str(item) for item in value)
    value = str(value or "").lower()
    return re.findall(r"\w+", value)


def token_f1(prediction: Any, references: list[Any]) -> float:
    pred = _tokens(prediction)
    if not pred:
        return 0.0
    best = 0.0
    for reference in references:
        gold = _tokens(reference)
        if not gold:
            continue
        overlap = len(set(pred) & set(gold))
        if overlap == 0:
            continue
        precision = overlap / len(set(pred))
        recall = overlap / len(set(gold))
        best = max(best, 2 * precision * recall / (precision + recall))
    return best


def exact_match(prediction: Any, references: list[Any]) -> float:
    pred = " ".join(_tokens(prediction))
    return float(any(pred == " ".join(_tokens(ref)) for ref in references))


def gold_documents(sample: dict[str, Any], dataset: str) -> list[str]:
    if "supporting_facts" in sample:
        titles = {item[0] for item in sample["supporting_facts"]}
        separator = "" if dataset.startswith("hotpotqa") else " "
        return [
            item[0] + "\n" + separator.join(item[1])
            for item in sample["context"]
            if item[0] in titles
        ]
    if "contexts" in sample:
        return [
            item["title"] + "\n" + item["text"]
            for item in sample["contexts"]
            if item.get("is_supporting")
        ]
    return [
        item["title"] + "\n" + item.get("text", item.get("paragraph_text", ""))
        for item in sample.get("paragraphs", [])
        if item.get("is_supporting", True)
    ]


def load_dataset(dataset: str, limit: int | None) -> tuple[list[dict], list[str]]:
    with (DATASET_DIR / f"{dataset}.json").open(encoding="utf-8") as handle:
        samples = json.load(handle)
    with (DATASET_DIR / f"{dataset}_corpus.json").open(encoding="utf-8") as handle:
        corpus = json.load(handle)
    if limit:
        samples = samples[:limit]
    docs = [f"{item['title']}\n{item['text']}" for item in corpus]
    return samples, docs


def evaluate(samples: list[dict], predictions: list[dict], dataset: str) -> dict[str, float]:
    by_question = {str(item.get("question", "")): item for item in predictions}
    f1_scores: list[float] = []
    em_scores: list[float] = []
    recall_scores: list[float] = []
    latencies: list[float] = []
    for sample in samples:
        prediction = by_question.get(sample["question"], {})
        references = sample.get("answer", sample.get("gold_ans", sample.get("reference", [])))
        references = references if isinstance(references, list) else [references]
        f1_scores.append(token_f1(prediction.get("answer", ""), references))
        em_scores.append(exact_match(prediction.get("answer", ""), references))
        retrieved = set(prediction.get("retrieved_docs", []))
        gold = set(gold_documents(sample, dataset))
        recall_scores.append(len(retrieved & gold) / len(gold) if gold else 0.0)
        latencies.append(float(prediction.get("latency_seconds", 0.0)))
    count = max(len(samples), 1)
    return {
        "questions": float(len(samples)),
        "em": sum(em_scores) / count,
        "f1": sum(f1_scores) / count,
        "recall@5": sum(recall_scores) / count,
        "latency": sum(latencies) / count,
    }


def run_hipporag2(samples: list[dict], docs: list[str], dataset: str, output: Path) -> None:
    from src.hipporag.HippoRAG import HippoRAG
    from src.hipporag.utils.config_utils import BaseConfig

    output.parent.mkdir(parents=True, exist_ok=True)
    config = BaseConfig(
        save_dir=str(output.parent / "hipporag2_index"),
        llm_name="gpt-4o-mini",
        embedding_model_name="text-embedding-3-small",
        dataset="test1",
        retrieval_top_k=5,
        qa_top_k=5,
        embedding_batch_size=8,
    )
    queries = [sample["question"] for sample in samples]
    with HippoRAG(global_config=config) as rag:
        rag.index(docs)
        started = time.perf_counter()
        gold_answers = [
            sample.get("answer", sample.get("gold_ans", sample.get("reference", [])))
            for sample in samples
        ]
        gold_docs = [gold_documents(sample, dataset) for sample in samples]
        results = rag.rag_qa(
            queries=queries,
            gold_docs=gold_docs,
            gold_answers=gold_answers,
        )
        elapsed = time.perf_counter() - started
    rows = []
    for sample, result in zip(samples, results):
        rows.append({
            "question": sample["question"],
            "answer": getattr(result, "answer", ""),
            "retrieved_docs": list(getattr(result, "docs", []) or [])[:5],
            "latency_seconds": elapsed / max(len(results), 1),
        })
    output.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="sample", help="Dataset name in reproduce/dataset")
    parser.add_argument("--limit", type=int, default=None, help="Evaluate only the first N questions")
    parser.add_argument("--predictions-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--run-hipporag2", action="store_true", help="Generate HippoRAG 2 predictions")
    args = parser.parse_args()

    samples, docs = load_dataset(args.dataset, args.limit)
    if args.run_hipporag2:
        run_hipporag2(samples, docs, args.dataset, args.predictions_dir / "hipporag2.json")

    table = PrettyTable(["System", "N", "EM", "Token F1", "Recall@5", "Avg latency (s)"])
    found = False
    for system in ("hipporag2", "hipporag1", "graphrag"):
        path = args.predictions_dir / f"{system}.json"
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as handle:
            predictions = json.load(handle)
        scores = evaluate(samples, predictions, args.dataset)
        table.add_row([
            system,
            int(scores["questions"]),
            f"{scores['em']:.3f}",
            f"{scores['f1']:.3f}",
            f"{scores['recall@5']:.3f}",
            f"{scores['latency']:.3f}",
        ])
        found = True
    if not found:
        raise SystemExit(
            f"No prediction files found in {args.predictions_dir}. "
            "Create hipporag1.json and graphrag.json, or use --run-hipporag2."
        )
    print(f"Test 1: multi-hop QA on {args.dataset} ({len(samples)} questions)")
    print(table)


if __name__ == "__main__":
    main()

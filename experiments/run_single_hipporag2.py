"""Run one cached HippoRAG2 QA/retrieval experiment."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from prettytable import PrettyTable

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "reproduce" / "dataset"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from main import get_gold_answers, get_gold_docs  # noqa: E402
from src.hipporag.HippoRAG import HippoRAG  # noqa: E402
from src.hipporag.utils.config_utils import BaseConfig  # noqa: E402


def find_metric(metrics: dict, *names: str) -> float:
    lowered = {str(k).lower(): v for k, v in metrics.items()}
    for name in names:
        if name.lower() in lowered:
            return float(lowered[name.lower()])
    return float("nan")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="hotpotqa_100q")
    parser.add_argument("--save_dir", required=True)
    parser.add_argument("--threshold", type=float, default=0.70)
    args = parser.parse_args()

    samples = json.loads((DATASET_DIR / f"{args.dataset}.json").read_text(encoding="utf-8"))
    corpus = json.loads((DATASET_DIR / f"{args.dataset}_corpus.json").read_text(encoding="utf-8"))
    docs = [f"{item['title']}\n{item['text']}" for item in corpus]
    queries = [item["question"] for item in samples]
    gold_docs = get_gold_docs(samples, args.dataset)
    gold_answers = get_gold_answers(samples)

    config = BaseConfig(
        save_dir=str(ROOT / "outputs" / args.save_dir),
        llm_name="gpt-4o-mini",
        embedding_model_name="text-embedding-3-small",
        embedding_provider="openai",
        dataset=args.dataset,
        seed=42,
        temperature=0,
        retrieval_top_k=200,
        linking_top_k=5,
        qa_top_k=5,
        embedding_batch_size=32,
        force_index_from_scratch=False,
        force_openie_from_scratch=False,
        node_specificity_mode="log",
        node_specificity_alpha=0.3,
        enable_recognition_gating=True,
        recognition_gating_threshold=args.threshold,
    )

    started = time.perf_counter()
    with HippoRAG(global_config=config) as rag:
        rag.index(docs)
        _, _, _, retrieval_metrics, qa_metrics = rag.rag_qa(
            queries=queries, gold_docs=gold_docs, gold_answers=gold_answers
        )
        retrieval_time = rag.all_retrieval_time
        gate_skip = getattr(rag, "last_gating_skip_rate", 0.0)

    table = PrettyTable(["System", "Threshold", "EM", "F1", "Recall@5", "Gate pass/skip %", "Retrieval s", "Total s"])
    table.add_row([
        "HippoRAG2 log, gate ON",
        f"{args.threshold:.2f}",
        f"{find_metric(qa_metrics, 'ExactMatch', 'exact_match', 'em'):.4f}",
        f"{find_metric(qa_metrics, 'F1', 'qa_f1'):.4f}",
        f"{find_metric(retrieval_metrics, 'Recall@5'):.4f}",
        f"{gate_skip:.2f}",
        f"{retrieval_time:.2f}",
        f"{time.perf_counter() - started:.2f}",
    ])
    print(f"Comparison: {args.dataset}, N={len(samples)}, seed=42, node_specificity=log")
    print(table)


if __name__ == "__main__":
    main()

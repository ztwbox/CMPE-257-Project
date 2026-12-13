"""Run a reproducible three-way MuSiQue-100 comparison."""

from __future__ import annotations

import json
import argparse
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
from src.hipporag.StandardRAG import StandardRAG  # noqa: E402
from src.hipporag.utils.config_utils import BaseConfig  # noqa: E402


SEED = 42
LLM = "gpt-4o-mini"
EMBEDDING = "text-embedding-3-small"


def metric(metrics: dict, *names: str) -> float:
    lowered = {str(key).lower(): value for key, value in metrics.items()}
    for name in names:
        if name.lower() in lowered:
            return float(lowered[name.lower()])
    return float("nan")


def config(save_dir: Path, dataset: str, *, node_mode: str = "inverse", gate: bool = True) -> BaseConfig:
    return BaseConfig(
        save_dir=str(save_dir),
        llm_name=LLM,
        embedding_model_name=EMBEDDING,
        embedding_provider="openai",
        dataset=dataset,
        seed=SEED,
        temperature=0,
        retrieval_top_k=200,
        linking_top_k=5,
        qa_top_k=5,
        embedding_batch_size=32,
        force_index_from_scratch=False,
        force_openie_from_scratch=False,
        node_specificity_mode=node_mode,
        node_specificity_alpha=0.3,
        enable_recognition_gating=gate,
        recognition_gating_threshold=0.62,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="musique_100q")
    args = parser.parse_args()
    dataset = args.dataset
    standard_dir = ROOT / "outputs" / f"{dataset}_compare_seed42_standard"
    hippo_dir = ROOT / "outputs" / f"{dataset}_compare_seed42_hipporag2"
    samples = json.loads((DATASET_DIR / f"{dataset}.json").read_text(encoding="utf-8"))
    corpus = json.loads((DATASET_DIR / f"{dataset}_corpus.json").read_text(encoding="utf-8"))
    docs = [f"{item['title']}\n{item['text']}" for item in corpus]
    queries = [item["question"] for item in samples]
    gold_docs = get_gold_docs(samples, dataset)
    gold_answers = get_gold_answers(samples)
    rows = []

    # Standard RAG: index once, then reuse the compatible persistent index.
    standard_started = time.perf_counter()
    with StandardRAG(global_config=config(standard_dir, dataset)) as rag:
        rag.index(docs)
        _, _, _, retrieval_metrics, qa_metrics = rag.rag_qa(
            queries=queries, gold_docs=gold_docs, gold_answers=gold_answers
        )
        standard_retrieval_time = rag.all_retrieval_time
    rows.append({
        "System": "Standard RAG",
        "EM": metric(qa_metrics, "ExactMatch", "exact_match", "em"),
        "F1": metric(qa_metrics, "f1", "qa_f1"),
        "Recall@5": metric(retrieval_metrics, "recall@5"),
        "Gate skip %": None,
        "Retrieval s": standard_retrieval_time,
        "Total s": time.perf_counter() - standard_started,
    })

    def run_hippo(label: str, node_mode: str, gate: bool) -> None:
        started = time.perf_counter()
        with HippoRAG(global_config=config(hippo_dir, dataset, node_mode=node_mode, gate=gate)) as rag:
            rag.index(docs)
            _, _, _, retrieval_metrics, qa_metrics = rag.rag_qa(
                queries=queries, gold_docs=gold_docs, gold_answers=gold_answers
            )
            retrieval_time = rag.all_retrieval_time
            gate_skip = getattr(rag, "last_gating_skip_rate", 0.0)
        rows.append({
            "System": label,
            "EM": metric(qa_metrics, "ExactMatch", "exact_match", "em"),
            "F1": metric(qa_metrics, "f1", "qa_f1"),
            "Recall@5": metric(retrieval_metrics, "recall@5"),
            "Gate skip %": gate_skip,
            "Retrieval s": retrieval_time,
            "Total s": time.perf_counter() - started,
        })

    # Original HippoRAG2 behavior requested by the experiment: inverse specificity,
    # recognition-memory gating disabled.
    run_hippo("HippoRAG2 inverse, gate OFF", "inverse", False)
    # Modified variant: log specificity and threshold gating enabled.
    run_hippo("HippoRAG2 log, gate ON", "log", True)

    table = PrettyTable(["System", "EM", "F1", "Recall@5", "Gate skip %", "Retrieval s", "Total s"])
    for row in rows:
        table.add_row([
            row["System"],
            f"{row['EM']:.4f}",
            f"{row['F1']:.4f}",
            f"{row['Recall@5']:.4f}",
            "N/A" if row["Gate skip %"] is None else f"{row['Gate skip %']:.2f}",
            f"{row['Retrieval s']:.2f}",
            f"{row['Total s']:.2f}",
        ])
    print(f"Comparison: {dataset}, N={len(samples)}, seed={SEED}")
    print(table)


if __name__ == "__main__":
    main()

"""Inspect raw fact-similarity values used by recognition-memory gating."""

import json
import argparse
import sys
from pathlib import Path

import numpy as np

if str(Path(__file__).resolve().parents[1]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.hipporag.HippoRAG import HippoRAG
from src.hipporag.utils.config_utils import BaseConfig


ROOT = Path(__file__).resolve().parents[1]
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="musique_100q")
    parser.add_argument("--save_dir", default=None)
    parser.add_argument("--threshold", type=float, default=0.62)
    args = parser.parse_args()
    dataset_name = args.dataset
    save_dir = Path(args.save_dir) if args.save_dir else ROOT / "outputs" / f"{dataset_name}_compare_seed42_hipporag2"
    dataset_dir = ROOT / "reproduce" / "dataset"
    samples = json.loads((dataset_dir / f"{dataset_name}.json").read_text(encoding="utf-8"))
    corpus = json.loads((dataset_dir / f"{dataset_name}_corpus.json").read_text(encoding="utf-8"))
    docs = [f"{item['title']}\n{item['text']}" for item in corpus]
    queries = [item["question"] for item in samples]

    config = BaseConfig(
        save_dir=str(save_dir),
        llm_name="gpt-4o-mini",
        embedding_model_name="text-embedding-3-small",
        embedding_provider="openai",
        dataset=dataset_name,
        seed=42,
        temperature=0,
        retrieval_top_k=200,
        linking_top_k=5,
        qa_top_k=5,
        embedding_batch_size=32,
        force_index_from_scratch=False,
        force_openie_from_scratch=False,
        recognition_gating_threshold=args.threshold,
    )

    with HippoRAG(global_config=config) as rag:
        rag.index(docs)
        rag.prepare_retrieval_objects()
        rag.get_query_embeddings(queries)
        values = []
        for query in queries:
            rag.get_fact_scores(query)
            values.append(rag._last_max_raw_fact_sim)

        values = np.asarray(values, dtype=float)
        norms = np.linalg.norm(rag.fact_embeddings, axis=1)
        print(json.dumps({
            "configured_threshold": config.recognition_gating_threshold,
            "fact_norm_min": float(norms.min()),
            "fact_norm_max": float(norms.max()),
            "sim_min": float(values.min()),
            "sim_mean": float(values.mean()),
            "sim_max": float(values.max()),
            "queries_ge_threshold": int(np.sum(values >= config.recognition_gating_threshold)),
            "query_count": len(values),
        }, sort_keys=True))


if __name__ == "__main__":
    main()

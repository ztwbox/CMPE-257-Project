"""Report HippoRAG2 retrieval metrics from an existing cached index."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.hipporag.HippoRAG import HippoRAG
from src.hipporag.utils.config_utils import BaseConfig
from main import get_gold_docs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="2wikimultihopqa_100q")
    parser.add_argument("--save_dir", default=None)
    parser.add_argument("--node_specificity_mode", default="power", choices=["inverse", "power", "log"])
    parser.add_argument("--node_specificity_alpha", type=float, default=0.5)
    args = parser.parse_args()
    dataset_dir = ROOT / "reproduce" / "dataset"
    samples = json.loads((dataset_dir / f"{args.dataset}.json").read_text(encoding="utf-8"))
    corpus = json.loads((dataset_dir / f"{args.dataset}_corpus.json").read_text(encoding="utf-8"))
    docs = [f"{item['title']}\n{item['text']}" for item in corpus]
    queries = [item["question"] for item in samples]
    gold_docs = get_gold_docs(samples, args.dataset)
    save_dir = args.save_dir or args.dataset
    config = BaseConfig(
        save_dir=str(ROOT / "outputs" / save_dir),
        llm_name="gpt-4o-mini",
        embedding_model_name="text-embedding-3-small",
        embedding_provider="openai",
        dataset=args.dataset,
        retrieval_top_k=200,
        linking_top_k=5,
        qa_top_k=5,
        embedding_batch_size=32,
        force_index_from_scratch=False,
        force_openie_from_scratch=False,
        node_specificity_mode=args.node_specificity_mode,
        node_specificity_alpha=args.node_specificity_alpha,
    )
    with HippoRAG(global_config=config) as rag:
        rag.index(docs)
        _, metrics = rag.retrieve(queries=queries, gold_docs=gold_docs)
        misc_time = rag.all_retrieval_time - (rag.rerank_time + rag.ppr_time)
        report = {
            **metrics,
            "RecognitionMemoryGatingSkipRate": getattr(rag, "last_gating_skip_rate", 0.0),
            "TotalMiscTime": misc_time,
            "TotalRetrievalTime": rag.all_retrieval_time,
            "TotalRecognitionMemoryTime": rag.rerank_time,
            "TotalPPRTime": rag.ppr_time,
        }
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()

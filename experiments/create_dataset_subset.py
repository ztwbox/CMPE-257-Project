"""Create a deterministic, evidence-preserving subset of a HippoRAG dataset."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset")
    parser.add_argument("--questions", type=int, default=100)
    parser.add_argument("--corpus", type=int, default=500)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    data_dir = root / "reproduce" / "dataset"
    with (data_dir / f"{args.dataset}.json").open(encoding="utf-8") as handle:
        samples = json.load(handle)[: args.questions]
    with (data_dir / f"{args.dataset}_corpus.json").open(encoding="utf-8") as handle:
        corpus = json.load(handle)

    supporting_titles = set()
    for sample in samples:
        for title, *_ in sample.get("supporting_facts", []):
            supporting_titles.add(title)
        for context in sample.get("contexts", []):
            if context.get("is_supporting"):
                supporting_titles.add(context["title"])
        for paragraph in sample.get("paragraphs", []):
            if paragraph.get("is_supporting", True):
                supporting_titles.add(paragraph["title"])

    by_title = {item["title"]: item for item in corpus}
    selected = [item for item in corpus if item["title"] in supporting_titles]
    remaining = [item for item in corpus if item["title"] not in supporting_titles]
    random.Random(args.seed).shuffle(remaining)
    selected.extend(remaining[: max(0, args.corpus - len(selected))])
    selected = selected[: max(args.corpus, len(supporting_titles))]

    output_name = f"{args.dataset}_{args.questions}q"
    with (data_dir / f"{output_name}.json").open("w", encoding="utf-8") as handle:
        json.dump(samples, handle, ensure_ascii=False, indent=2)
    with (data_dir / f"{output_name}_corpus.json").open("w", encoding="utf-8") as handle:
        json.dump(selected, handle, ensure_ascii=False, indent=2)

    missing = sorted(supporting_titles - {item["title"] for item in selected})
    if missing:
        raise RuntimeError(f"Subset lost supporting documents: {missing[:5]}")
    print(f"dataset={output_name}")
    print(f"questions={len(samples)}")
    print(f"corpus={len(selected)}")
    print(f"supporting_titles={len(supporting_titles)}")


if __name__ == "__main__":
    main()

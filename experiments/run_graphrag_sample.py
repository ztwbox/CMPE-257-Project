"""Run GraphRAG on a dataset subset and record end-to-end timing.

This script uses the separate ``.venv-graphrag`` installation through the
GraphRAG CLI, then writes ``outputs/test1/graphrag.json`` for the common scorer.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import certifi


ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "reproduce" / "dataset"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="sample")
    parser.add_argument("--limit", type=int, default=1)
    parser.add_argument("--project", type=Path, default=None)
    parser.add_argument("--skip-index", action="store_true")
    args = parser.parse_args()

    with (DATASET_DIR / f"{args.dataset}.json").open(encoding="utf-8") as handle:
        samples = json.load(handle)[: args.limit]
    with (DATASET_DIR / f"{args.dataset}_corpus.json").open(encoding="utf-8") as handle:
        corpus = json.load(handle)

    project = (args.project or ROOT / "outputs" / args.dataset / "graphrag").resolve()
    project.mkdir(parents=True, exist_ok=True)
    settings = project / "settings.yaml"
    executable = ROOT / ".venv-graphrag" / "Scripts" / "python.exe"

    def run_graphrag(*arguments: str, **kwargs):
        code = "import truststore; truststore.inject_into_ssl(); from graphrag.cli.main import app; app()"
        return subprocess.run([str(executable), "-c", code, *arguments], **kwargs)

    def run_query_with_context(question: str) -> tuple[str, list[str]]:
        code = r'''import json, os, sys, truststore
truststore.inject_into_ssl()
from pathlib import Path
from graphrag.cli.query import run_local_search
response, context = run_local_search(
    config_filepath=None,
    data_dir=None,
    root_dir=Path(sys.argv[1]),
    community_level=2,
    response_type="Single Sentence",
    streaming=False,
    query=sys.argv[2],
    verbose=False,
)
sources = context.get("sources")
rows = sources.to_dict(orient="records") if sources is not None else []
print("__GRAPHRAG_RESULT__" + json.dumps({"answer": response, "sources": rows}, ensure_ascii=False))'''
        result = subprocess.run(
            [str(executable), "-c", code, str(project), question],
            check=True,
            env=environment,
            cwd=project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        marker = "__GRAPHRAG_RESULT__"
        payload = next(
            (line[len(marker):] for line in reversed(result.stdout.splitlines()) if line.startswith(marker)),
            None,
        )
        if payload is None:
            raise RuntimeError(f"GraphRAG did not return source context. stdout={result.stdout[-1000:]}")
        parsed = json.loads(payload)
        answer = re.sub(r"\s*\[Data:.*?\]", "", str(parsed.get("answer", "")), flags=re.IGNORECASE | re.DOTALL).strip()
        source_texts = [str(row.get("text", "")) for row in parsed.get("sources", [])]
        retrieved_docs = []
        for source_text in source_texts:
            for document in corpus:
                full_document = f"{document['title']}\n{document['text']}"
                if source_text == full_document or source_text in full_document or full_document in source_text:
                    if full_document not in retrieved_docs:
                        retrieved_docs.append(full_document)
                    break
            if len(retrieved_docs) == 5:
                break
        return answer, retrieved_docs

    if not settings.exists():
        run_graphrag("init", "--root", str(project), check=True)

    settings_text = settings.read_text(encoding="utf-8")
    settings_text = settings_text.replace("model: gpt-4-turbo-preview", "model: gpt-4o-mini")
    settings.write_text(settings_text, encoding="utf-8")

    input_dir = project / "input"
    input_dir.mkdir(exist_ok=True)
    for old_file in input_dir.glob("*.txt"):
        old_file.unlink()
    for index, document in enumerate(corpus):
        (input_dir / f"doc_{index}.txt").write_text(
            f"{document['title']}\n{document['text']}", encoding="utf-8"
        )

    environment = os.environ.copy()
    environment["PYTHONIOENCODING"] = "utf-8"
    environment.setdefault("SSL_CERT_FILE", certifi.where())
    environment.setdefault("REQUESTS_CA_BUNDLE", certifi.where())
    if environment.get("OPENAI_API_KEY") and not environment.get("GRAPHRAG_API_KEY"):
        environment["GRAPHRAG_API_KEY"] = environment["OPENAI_API_KEY"]

    started = time.perf_counter()
    if not args.skip_index:
        run_graphrag("index", "--root", str(project), "--method", "standard",
                     check=True, env=environment, cwd=project)
    results = []
    for sample in samples:
        query_started = time.perf_counter()
        try:
            answer, retrieved_docs = run_query_with_context(sample["question"])
        except subprocess.CalledProcessError as error:
            print(error.stderr or error.stdout or "GraphRAG query failed", file=sys.stderr)
            raise
        results.append({
            "question": sample["question"],
            "answer": answer,
            "retrieved_docs": retrieved_docs,
            "latency_seconds": time.perf_counter() - query_started,
        })
    total_elapsed = time.perf_counter() - started
    output = ROOT / "outputs" / args.dataset / "graphrag_results.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(results, indent=2, ensure_ascii=False)
    output.write_text(serialized, encoding="utf-8")
    (output.parent / "graphrag.json").write_text(serialized, encoding="utf-8")
    print(f"Wrote {output}")
    print(f"questions={len(results)}")
    print(f"corpus_documents={len(corpus)}")
    print(f"wall_clock_seconds={total_elapsed:.2f}")


if __name__ == "__main__":
    main()

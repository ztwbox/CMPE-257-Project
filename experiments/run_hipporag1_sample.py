"""Run the original HippoRAG sample smoke test from the ``legacy`` branch.

The original project requires its own dependency environment and pre-built
retrieval/index artifacts. This wrapper checks those prerequisites and then
launches the legacy sample command; it intentionally does not fabricate a
prediction file when the legacy artifacts are absent.
"""

from __future__ import annotations

import argparse
import ast
import json
import subprocess
import time
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--legacy-root", type=Path, required=True,
                        help="Checked-out working tree of the local legacy branch")
    parser.add_argument("--python", default="python", help="Python executable for the legacy environment")
    parser.add_argument("--insecure-tls", action="store_true",
                        help="Disable requests certificate verification for legacy Hugging Face downloads")
    args = parser.parse_args()
    root = args.legacy_root.resolve()
    entrypoint = root / "src" / "test_hipporag.py"
    if not entrypoint.exists():
        raise SystemExit(f"Legacy HippoRAG entrypoint not found: {entrypoint}")
    corpus = root / "data" / "sample_corpus.json"
    if not corpus.exists():
        raise SystemExit(
            "Legacy sample data is missing. Copy sample_corpus.json and sample.json "
            "from this repository into the legacy tree's data directory first."
        )
    legacy_args = [str(entrypoint), "--dataset", "sample", "--retrieval_model",
                   "facebook/contriever", "--dpr_only"]
    if args.insecure_tls:
        wrapper = (
            "import sys, runpy, requests, httpx; "
            "original=requests.sessions.Session.request; "
            "requests.sessions.Session.request=lambda self,*a,**k: "
            "original(self,*a,verify=False,**k); "
            "client_init=httpx.Client.__init__; "
            "httpx.Client.__init__=lambda self,*a,**k: client_init(self,*a,verify=False,**k); "
            "async_init=httpx.AsyncClient.__init__; "
            "httpx.AsyncClient.__init__=lambda self,*a,**k: async_init(self,*a,verify=False,**k); "
            "sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')"
        )
        command = [args.python, "-c", wrapper, *legacy_args]
    else:
        command = [args.python, *legacy_args]
    print("Running:", " ".join(command))
    started = time.perf_counter()
    completed = subprocess.run(command, cwd=root, check=True, capture_output=True, text=True)
    elapsed = time.perf_counter() - started
    print(completed.stdout)
    lines = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
    ranks = next((ast.literal_eval(line) for line in lines if line.startswith("[") and line.endswith("]")), [])
    answer = "\n".join(lines)
    if "Answer:" in answer:
        answer = answer.split("Answer:", 1)[1].strip()
    with (root / "data" / "sample_corpus.json").open(encoding="utf-8") as handle:
        corpus = json.load(handle)
    retrieved = [f"{corpus[index]['title']}\n{corpus[index]['text']}" for index in ranks[:5]]
    output = root.parent / "hipporag1.json"
    output.write_text(json.dumps([{
        "question": "Which Stanford University professor works on Alzheimer's?",
        "answer": answer,
        "retrieved_docs": retrieved,
        "latency_seconds": elapsed,
    }], indent=2), encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()

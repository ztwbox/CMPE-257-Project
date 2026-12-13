from pathlib import Path
import pandas as pd
import os
import truststore

truststore.inject_into_ssl()
if os.environ.get("OPENAI_API_KEY") and not os.environ.get("GRAPHRAG_API_KEY"):
    os.environ["GRAPHRAG_API_KEY"] = os.environ["OPENAI_API_KEY"]
from graphrag.cli.query import run_local_search

root = Path("outputs/2wikimultihopqa_100q/graphrag").resolve()
frame = pd.read_parquet(root / "output" / "text_units.parquet")
print("PARQUET_COLUMNS", list(frame.columns))
documents = pd.read_parquet(root / "output" / "documents.parquet")
print("DOCUMENT_COLUMNS", list(documents.columns))
response, context = run_local_search(
    config_filepath=None,
    data_dir=None,
    root_dir=root,
    community_level=2,
    response_type="Multiple Paragraphs",
    streaming=False,
    query="Which country Aleksander Koniecpolski (1620–1659)'s father is from?",
    verbose=False,
)
print(type(response).__name__)
print(sorted(context.keys()))
for key, value in context.items():
    print(key, type(value).__name__, getattr(value, "columns", None), getattr(value, "shape", None))

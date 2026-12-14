

## Installation

Use Conda or `uv` to create a Python 3.10 environment. A project-local `.venv` is recommended for development.

```sh
conda create -n hipporag python=3.10
conda activate hipporag
pip install hipporag
```
Set only the environment variables required by the models you use:

```sh
export CUDA_VISIBLE_DEVICES=0,1,2,3
export HF_HOME=<path to Huggingface home directory>
export OPENAI_API_KEY=<your openai api key>   # if you want to use OpenAI model

conda activate hipporag
```

For a project-local environment managed by `uv`:

```sh
uv venv --python 3.10 .venv
source .venv/bin/activate
uv pip install -e .
```

Install optional local-model support only when needed, for example `uv pip install -e '.[vllm]'` or `uv pip install -e '.[gritlm]'`.

HippoRAG supports `openai>=3.3.1,<4`: compatible 3.x client updates are accepted,
while a new major version requires an explicit compatibility review. To reproduce
the minimum supported SDK baseline, apply the optional constraint without changing
the library's public dependency range:

```sh
uv pip install -r requirements.txt -c constraints/openai-tested.txt
```

SDK compatibility should be checked in separate clean environments against both
the minimum baseline above and the newest allowed release. The latter can be
installed and tested with:

```sh
uv pip install -r requirements.txt --upgrade-package openai
PYTHONPATH=src python -m unittest tests.test_openai_sdk_compat
```


## Quick Start

### OpenAI

The complete runnable version is [`examples/demo_openai.py`](examples/demo_openai.py). A minimal workflow is:

Set `OPENAI_API_KEY` before using OpenAI models:

```sh
export OPENAI_API_KEY=<your OpenAI API key>
```

```python
from hipporag import HippoRAG

docs = ["George Rankin is a politician."]
queries = ["What is George Rankin's occupation?"]
with HippoRAG(save_dir="outputs", llm_model_name="gpt-4o-mini", embedding_model_name="text-embedding-3-small") as hipporag:
    hipporag.index(docs=docs)
    results = hipporag.rag_qa(queries=queries)
```

#### OpenAI-compatible endpoints

Pass custom base URLs for OpenAI-compatible LLM and embedding servers, such as a local vLLM server or a hosted gateway. No registration is needed for any OpenAI-compatible endpoint:

```python
hipporag = HippoRAG(
    save_dir=save_dir,
    llm_model_name="your-llm",
    llm_base_url="http://localhost:8000/v1",
    llm_api_key_env="MY_LLM_API_KEY",              # optional; defaults to OPENAI_API_KEY
    embedding_model_name="your-embedding-model",
    embedding_provider="openai",
    embedding_base_url="http://localhost:8001/v1",
    embedding_api_key_env="MY_EMBEDDING_API_KEY",  # optional; defaults to OPENAI_API_KEY
)
```

API keys are read from `OPENAI_API_KEY` by default. Set `llm_api_key_env` or `embedding_api_key_env` to the name of another environment variable when the LLM and embedding endpoints need different keys, for example a gateway LLM with OpenAI embeddings. When the relevant variable is unset and the endpoint is a loopback address that does not require authentication, HippoRAG supplies a client-local placeholder without changing the process-wide `OPENAI_API_KEY` environment variable.

Official OpenAI and Azure endpoints receive `max_completion_tokens`, the gateways listed under [Gateway prefixes](#gateway-prefixes) receive the parameter they document (also when reached through `llm_base_url`), and other endpoints receive the more widely supported `max_tokens`. Set `llm_supports_max_completion_tokens=True` in `BaseConfig` if your endpoint requires `max_completion_tokens`, for example for some reasoning models.

OpenAI-compatible chat and embedding endpoints must return standard `usage` data. HippoRAG fails closed instead of caching a response whose token cost cannot be accounted for.

To send a single test request through an endpoint:

```sh
python examples/demo_gateway.py --llm_name <vendor/model> --llm_base_url <base URL> --llm_api_key_env MY_LLM_API_KEY
```




## TODO:

- [x] Add support for more embedding models
- [x] Add support for embedding endpoints
- [x] Add support for vector database integration

Please feel free to open an issue or PR if you have any questions or suggestions.
\n+## Course Project Experiments
\n+This section was added by the CMPE 257 project workflow.
### Reproducing the 100-question comparison

The course experiments compare standard dense RAG, HippoRAG2, and HippoRAG2 with logarithmic node specificity plus recognition gating. These commands assume Windows PowerShell from the repository root.

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
$env:OPENAI_API_KEY = "<your-openai-api-key>"
```

Run the standard dense baseline:

```powershell
python main.py --dataset musique_100q --rag_type standard --llm_name gpt-4o-mini --embedding_name text-embedding-3-small --seed 42
```

Run the original HippoRAG2 configuration with inverse node specificity and recognition gating disabled:

```powershell
python main.py --dataset musique_100q --rag_type hipporag --llm_name gpt-4o-mini --embedding_name text-embedding-3-small --seed 42
```

Run the reproducible course comparison. The runner uses seed `42`, temperature `0`, retrieval top-k `200`, answer top-k `5`, and recognition threshold `0.62`:

```powershell
python experiments/run_musique_comparison.py --dataset musique
python experiments/run_musique_comparison.py --dataset 2wikimultihopqa
python experiments/run_musique_comparison.py --dataset hotpotqa
```

Results are printed as a comparison table and saved below `outputs/`. The table includes exact match, F1, Recall@5, and gate pass/skip statistics.

Inspect HotpotQA gate behavior at the thresholds used in the report:

```powershell
python experiments/diagnose_gating.py --dataset hotpotqa --threshold 0.62
python experiments/diagnose_gating.py --dataset hotpotqa --threshold 0.68
python experiments/diagnose_gating.py --dataset hotpotqa --threshold 0.70
```

Keep credentials outside the repository. Use a current-process variable or a secret manager; never commit an API key, `.env` file, cached credential, or secret-bearing log. Before committing, inspect staged files and search for exposed keys:

```powershell
git diff --cached --name-only
git grep -n -I -E "sk-[A-Za-z0-9_-]{20,}|OPENAI_API_KEY[[:space:]]*=[[:space:]]*[^<]" -- .
```

If an API key has been exposed, revoke it in the provider dashboard and create a replacement.

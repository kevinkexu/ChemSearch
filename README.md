# ChemSearch

![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)
![uv](https://img.shields.io/badge/env-uv-4B32C3)
![Platforms](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)
![License](https://img.shields.io/badge/code-MIT-green)
![Data License](https://img.shields.io/badge/data-CC%20BY--NC%204.0-blue)

ChemSearch is an interactive system for search and question answering over local chemistry paper libraries.

Put PDFs in a folder, build a local index, search the collection, and ask cited questions about a selected paper.

![ChemSearch search interface](docs/assets/chemsearch-search-results.png)

## Requirements

- `uv`
- An OpenAI-compatible chat endpoint. ChemSearch defaults to an open-weight model served locally; a hosted provider also works. See [Answering model](#answering-model).
- CUDA or Apple MPS is optional. CPU works, but indexing is slower.

The installer uses a system Node.js 20+ if one exists. Otherwise it downloads a local Node.js into `.local/node/`.

## Quick Start

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/kevinkexu/ChemSearch.git
cd ChemSearch
./scripts/install.sh
```

Edit `.env`:

```env
OPENAI_BASE_URL=http://127.0.0.1:8000/v1
OPENAI_MODEL=Qwen/Qwen3-14B-FP8
OPENAI_API_KEY=local
CHEMSEARCH_DEVICE=auto
```

## Answering model

ChemSearch reaches the answering model through an OpenAI-compatible `/chat/completions`
endpoint, configured under `[openai]` in `config.toml` or through the environment.

**Local open-weight model (default).** Serve the model with
[vLLM](https://github.com/vllm-project/vllm) and leave the defaults in place. Qwen3-14B in FP8
fits on a single 32 GB consumer GPU:

```bash
vllm serve Qwen/Qwen3-14B-FP8 --port 8000 --max-model-len 24576 --gpu-memory-utilization 0.7 \
  --default-chat-template-kwargs '{"enable_thinking": false}'
```

The memory limit leaves room on the same card for the retrieval models, which the question-answering
pipeline runs for every question. Without a GPU they run on the CPU, and each answer takes much longer.

Thinking mode is disabled because the answering pipeline requires strict JSON at every stage.
`OPENAI_API_KEY` is still read, and any non-empty value works with a local server.

**Hosted provider.** Point the endpoint at the provider and supply a real key:

```env
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
OPENAI_API_KEY=sk-...
```

Run a small chemistry demo:

```bash
./chemsearch demo-chem --max-papers 5
./chemsearch index
./chemsearch web
```

Open `http://127.0.0.1:4000`.

ChemSearch provides five real retrieval settings in the search toolbar: BM25 full text, ColBERTv2, SPLADE++, BM25 + ColBERTv2, and BM25 + SPLADE++. BM25 is ready immediately after indexing. The first ColBERTv2 or SPLADE++ search downloads its official checkpoint and builds a derived passage index under `data/retrieval_cache/`; later searches reuse that cache. The two checkpoints require roughly 1 GB of additional disk space in the Hugging Face cache.

<details>
<summary>Windows PowerShell</summary>

Install `uv`, clone the repo, then run the installer:

```powershell
winget install --id=astral-sh.uv -e
git clone https://github.com/kevinkexu/ChemSearch.git
cd ChemSearch
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install.ps1
```

Edit `.env`:

```powershell
notepad .env
```

Run the demo:

```powershell
.\chemsearch.cmd demo-chem --max-papers 5
.\chemsearch.cmd index
.\chemsearch.cmd web
```

Open `http://127.0.0.1:4000`.

</details>

## Use Your PDFs

```bash
mkdir -p pdfs
# Put PDFs in ./pdfs

./chemsearch add-pdfs ./pdfs
./chemsearch index
./chemsearch web
```

During indexing, press `q` to cancel. ChemSearch removes staged files from that run and keeps the previous working index.

## Configuration

The installer creates `.venv/`, installs ChemSearch with an automatically selected PyTorch backend, creates `.env`, and runs `chemsearch doctor`.

On managed servers where environments must live outside the repository, set `CHEMSEARCH_VENV_PATH` before running the installer. Ordinary local installations should leave it unset so the environment remains in `.venv/`.

The required settings are the endpoint and a key, which may be any non-empty value when the
endpoint is a local server:

```env
OPENAI_BASE_URL=http://127.0.0.1:8000/v1
OPENAI_API_KEY=local
```

Useful defaults:

```env
OPENAI_MODEL=Qwen/Qwen3-14B-FP8
CHEMSEARCH_DATA_DIR=./data
CHEMSEARCH_DEVICE=auto
CHEMSEARCH_APP_NAME=ChemSearch
CHEMSEARCH_COLBERT_MODEL=colbert-ir/colbertv2.0
CHEMSEARCH_SPLADE_MODEL=naver/splade-cocondenser-ensembledistil
```

`CHEMSEARCH_DEVICE=auto` prefers CUDA or Apple MPS when PyTorch can use it. If no accelerator is available, ChemSearch warns and continues on CPU.

## Privacy and document rights

Corpus preparation, indexing, and retrieval run locally. When an API-hosted QA model is selected, ChemSearch sends the user query and content from the selected paper to the configured model provider. Use a locally hosted model when documents must remain on the device, and process only PDFs that you are authorized to use. ChemSearch stores uploaded PDFs in the local deployment and does not publish them.

## License

The ChemSearch source code is released under the [MIT License](LICENSE). The ChemSearchQA data in [`benchmark/`](benchmark/) is released separately under [CC BY-NC 4.0](benchmark/LICENSE). Third-party packages and model checkpoints retain their own licenses; see [Third-Party Notices](THIRD_PARTY_NOTICES.md).

## Troubleshooting

```bash
./chemsearch doctor
```

- `CUDA available=False`: CPU still works, but indexing is slower. If you expected an NVIDIA GPU, reinstall after checking your driver.
- `OPENAI_API_KEY=missing`: edit `.env` and set your key.
- PowerShell blocks scripts: use the installer command shown in the Windows section. Its bypass applies only to that command.
- First `web` run is slower: frontend dependencies are installed under `apps/web/node_modules/`, then a production build is created and reused until the frontend changes.

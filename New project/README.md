# Legal Document Simplifier and Chatbot for Indian Family Law using LoRA Fine-Tuned LLMs

A runnable academic project for simplifying Indian family-law documents and answering questions over the simplified text plus a small curated family-law knowledge base.

The app has two modes:

- **Default local mode:** works without a GPU or downloaded LLM. It uses deterministic legal-text simplification, document chunking, and TF-IDF retrieval so the demo runs reliably.
- **LoRA LLM mode:** optional training and inference hooks are included for fine-tuning an open-source causal language model with PEFT/LoRA adapters.

> This project is for education and legal-information support only. It does not provide legal advice.

## Features

- Paste legal text or upload `.txt` / `.pdf` documents.
- Generate a simplified explanation with:
  - plain-language summary
  - key points
  - important dates, amounts, parties, and statutory references
  - action-oriented next-step prompts
- Ask follow-up questions through a chatbot.
- Retrieval-augmented answers grounded in the uploaded document and Indian family-law knowledge snippets.
- Optional LoRA fine-tuning script for an LLM adapter.
- Clean FastAPI backend and browser frontend.

## Project Structure

```text
.
├── app/
│   ├── main.py                  # FastAPI application
│   ├── models.py                # API schemas
│   ├── services/
│   │   ├── document_loader.py   # PDF/TXT extraction
│   │   ├── knowledge_base.py    # Indian family-law knowledge snippets
│   │   ├── llm.py               # Optional LoRA/HF inference wrapper
│   │   ├── retrieval.py         # TF-IDF retrieval
│   │   └── simplifier.py        # Legal simplification pipeline
│   └── static/
│       ├── index.html
│       ├── styles.css
│       └── app.js
├── data/
│   └── sample_family_law_dataset.jsonl
├── scripts/
│   ├── train_lora.py            # Optional LoRA fine-tuning
│   └── evaluate_simplifier.py   # Small heuristic evaluation script
├── tests/
│   └── test_core.py
├── requirements.txt             # Core app dependencies
├── requirements-ml.txt          # Optional ML training dependencies
└── run.ps1                      # Windows helper script
```

## Quick Start

Open PowerShell in this folder:

```powershell
cd "C:\Users\Aaslin\OneDrive\Documents\New project"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Then open:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

You can also run:

```powershell
.\run.ps1
```

## Optional LoRA Fine-Tuning

Install the ML dependencies:

```powershell
pip install -r requirements-ml.txt
```

Train a LoRA adapter:

```powershell
python scripts/train_lora.py `
  --base_model TinyLlama/TinyLlama-1.1B-Chat-v1.0 `
  --dataset data/sample_family_law_dataset.jsonl `
  --output_dir artifacts/lora-family-law
```

Use the adapter in the app:

```powershell
$env:LORA_BASE_MODEL="TinyLlama/TinyLlama-1.1B-Chat-v1.0"
$env:LORA_ADAPTER_PATH="artifacts/lora-family-law"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If these environment variables are not set, the app automatically uses the lightweight local pipeline.

## API Endpoints

- `GET /health` - health check and active model mode.
- `POST /api/simplify` - simplify pasted document text.
- `POST /api/upload` - extract and simplify uploaded `.txt` or `.pdf`.
- `POST /api/chat` - ask a question grounded in the current document.

## Limitations

- The built-in knowledge base is intentionally small and should be expanded for production or thesis evaluation.
- The default simplifier is deterministic and extractive; the LoRA path is where generative LLM behavior is introduced.
- Always validate legal outputs with qualified professionals and current statutes/case law.

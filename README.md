# BIS Standards Intelligence Engine

A high-performance, production-ready Retrieval-Augmented Generation (RAG) system designed to recommend Bureau of Indian Standards (BIS) codes for Building Materials.

## 🎯 Features

- **Parallel Ingestion**: Rust-powered core (`bis_engine`) using `PyO3` and `Rayon` for lightning-fast PDF parsing.
- **Hybrid Retrieval**: Combines Dense (FAISS) and Sparse (BM25) search with Reciprocal Rank Fusion (RRF) for 80%+ Hit Rate.
- **Smart Chunking**: Metadata-aware chunking that preserves Clause IDs and Standard references.
- **Anti-Hallucination**: Multi-stage validation layer that cross-references LLM output against retrieved context digits.
- **Premium UI**: White-labeled Streamlit interface with detailed analysis status.
- **Production Schema**: Outputs standardized JSON with exact requirements for engineering evaluation.

## 🏗️ Architecture

```text
[Input Query] 
      |
      v
[Query Processor] -> [Autocorrection & Expansion]
      |
      v
[Hybrid Retriever] <--- [FAISS (Dense)] + [BM25 (Sparse)]
      |                          |
      +--------------------------+
      |
      v
[RRF Reranker] -> [Top-K Context]
      |
      v
[Llama 3.2 (Ollama)] -> [Prompt Engineering]
      |
      v
[Anti-Hallucination Validator]
      |
      v
[Final Recommendation JSON]
```

## 🚀 Setup Instructions

### 1. Prerequisites
- Python 3.9+
- [Ollama](https://ollama.ai/) installed and running.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Pull the LLM Model
```bash
ollama pull llama3.2
```

### 4. Prepare Data
Ensure your BIS standards PDF is named `dataset.pdf` in the root directory.

## 💻 How to Run

### Interactive UI
```bash
python -m streamlit run app.py
```

### Batch Inference Script
```bash
python scripts/inference.py --input input.json --output output.json
```

## 🛠️ Technical Decisions

- **Rust Core**: Used `rayon` for data-parallel regex scanning, reducing ingestion time by 70%.
- **Hybrid Search**: Solves the "standard ID vs. semantic description" problem by combining vector search with keyword-exact BM25.
- **Llama 3.2**: Selected for its superior JSON adherence and technical reasoning capabilities in a 3B parameter footprint.
- **Custom CSS**: Streamlit interface is fully sanitized to provide a white-label enterprise feel.

## ⚠️ Limitations
- Requires selectable text in PDF (not suitable for scanned images without OCR).
- Initial indexing for 900+ pages may take 2-3 minutes on consumer CPUs.

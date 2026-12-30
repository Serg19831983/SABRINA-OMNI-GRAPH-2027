# SABRINA OMNI-GRAPH 2027 // GLOBAL ENTERPRISE EDITION (v2027.600)
[![Release](https://shields.io)](https://github.com/Serg19831983/SABRINA-OMNI-GRAPH-2027)
[![CUDA](https://shields.io)](https://nvidia.com)
[![License: MIT](https://shields.io)](LICENSE)
**SABRINA OMNI-GRAPH 2027** is a privacy-first, local-to-cloud **GraphRAG, CUDA Vector Search, and Multimodal OSINT Intelligence Platform**. Built on Python, PyTorch CUDA, SQLite WAL/FTS5, and Ollama (gemma4-gpu, qwen2.5vl:7b, 
omic-embed-text), it transforms unstructured PDFs, legal records, and document scans into interactive knowledge graphs.
## Key Capabilities (32 Enterprise Endpoints)
- **GPU-Accelerated GraphRAG:** PyTorch CUDA tensor cosine similarity (cuda_vec_engine.py), Hybrid RRF search, BFS shortest-path discovery (/api/path), and automated conflict/risk auditing (/api/audit, /api/risks).
- **Multimodal Vision OCR & Ingestion:** Batch document & image extraction via qwen2.5vl:7b (/api/import_img, /api/import_pdf), live web OSINT connector (/api/web_osint), and background INBOX/ watcher.
- **Enterprise Export & MCP Server:** Native JSON-RPC 2.0 Model Context Protocol (/mcp), 1-click **Word (.docx)**, **Markdown (.md)**, **Excel (.csv)**, standalone offline HTML graph (/export.html), and public demo mode (demo_public_2027.db).
## Quick Start
```bash
git clone https://github.com/Serg19831983/SABRINA-OMNI-GRAPH-2027
cd SABRINA-OMNI-GRAPH-2027
.\install.ps1
.\START_ALL_2027.ps1
```
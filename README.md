# SABRINA OMNI-GRAPH 2027 (Hybrid Edge-to-GPU OSINT & GraphRAG)
Zero-dependency Python 3 + SQLite (WAL + FTS5 + Vector Search) + Mixture-of-Agents (Ollama CUDA) + Android Termux/ADB Bridge.
## Quick Start (Windows Workstation)
```powershell
python omni_graph.py
```
Open `http://127.0.0.1:5050` in your browser.
## Features
- **Zero-Dependency Core:** Pure Python 3 `ThreadingHTTPServer`, SQLite WAL, FTS5 transliteration, SSE live updates.
- **Hybrid MoA & GraphRAG:** Local Ollama ensemble (`qwen2.5`, `gemma4`) + cosine vector embeddings (`nomic-embed-text`).
- **OSINT Connectors:** NHTSA VIN Decoder API, public registries parser, automated `.db` snapshots.
- **Secure Tunneling:** Basic-Auth reverse proxy + Cloudflare Quick Tunnel support.

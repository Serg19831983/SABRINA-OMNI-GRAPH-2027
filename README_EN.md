# SABRINA OMNI-GRAPH 2027 // APEX COMMAND
**Autonomous Local-First GraphRAG, CUDA Tensor Analytics & Multimodal Document Intelligence Engine.**
SABRINA OMNI-GRAPH 2027 transforms unstructured legal filings, corporate registries, scanned PDFs, and photos into verifiable knowledge graphs-running 100% locally on consumer/enterprise NVIDIA GPUs with zero cloud dependencies and native **Model Context Protocol (MCP)** support.
## Key Capabilities
- **Interactive Force-Directed Graph (Canvas):** Real-time node physics, shortest-path beneficiary tracing (BFS pathfinding), and temporal edge filtering (current vs. historical relationships).
- **Local Multimodal AI Council (Ollama):** Parallel entity/relation extraction from text, PDFs, and document screenshots (`qwen2.5vl:7b` + `gemma4-gpu` / `qwen2.5:14b`).
- **CUDA Tensor Link Discovery:** Dense cosine similarity matrix computation on NVIDIA CUDA cores (`nomic-embed-text` + PyTorch) to uncover hidden shell-company clusters and nominee directors (`CUDA_LATENT` edges).
- **Hybrid GraphRAG & Self-Correction:** SQLite FTS5 exact keyword search + vector semantic search (RRF), community clustering, and contradiction/duplicate detection.
- **MCP Server (`/mcp`):** Standard JSON-RPC 2.0 Model Context Protocol endpoint allowing external AI agents to query the knowledge graph directly.
## Quick Start (Windows 10/11 + NVIDIA GPU 8-12GB VRAM)
1. Pull local models:
   ```bash
   ollama pull qwen2.5:14b
   ollama pull qwen2.5vl:7b
   ollama pull nomic-embed-text
   ```
2. Clone and launch:
   ```powershell
   git clone https://github.com
   cd SABRINA-OMNI-GRAPH-2027
   .\install.ps1
   .\START_ALL_2027.ps1
   ```
3. Open `http://127.0.0.1:5050` (Web UI & `/mcp` gateway).
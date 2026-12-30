# SABRINA OMNI-GRAPH 2027 // APEX COMMAND
**Autonomous Local-First GraphRAG, CUDA Tensor Analytics & Multimodal Document Intelligence Engine.**
SABRINA OMNI-GRAPH 2027 transforms unstructured legal filings, corporate registries, scanned PDFs, and photos into verifiable knowledge graphs-running 100% locally on NVIDIA GPUs with zero cloud dependencies and native **Model Context Protocol (MCP)** support.
## Key Capabilities
- **Interactive Force-Directed Graph (Canvas):** Real-time node physics, shortest-path beneficiary tracing (BFS pathfinding), and temporal edge filtering.
- **Local Multimodal AI Council (Ollama):** Parallel entity/relation extraction from text, PDFs, and document screenshots (`qwen2.5vl:7b` + `gemma4-gpu`).
- **CUDA Tensor Link Discovery:** Dense cosine similarity matrix computation on NVIDIA CUDA cores (`nomic-embed-text` + PyTorch) to uncover non-obvious latent links (`CUDA_LATENT` edges).
- **Hybrid GraphRAG:** SQLite FTS5 exact keyword search + vector semantic search (RRF), community clustering, and contradiction detection.
- **MCP Server (`/mcp`):** Standard JSON-RPC 2.0 Model Context Protocol endpoint for external AI agents.
## Quick Start (Windows 10/11 + NVIDIA GPU 8-12GB VRAM)
1. Pull local models: `ollama pull qwen2.5:14b`, `ollama pull qwen2.5vl:7b`, `ollama pull nomic-embed-text`
2. Clone repository: `git clone https://github.com`
3. Install & Launch: `.\install.ps1` then `.\START_ALL_2027.ps1`
4. Open `http://127.0.0.1:5050`
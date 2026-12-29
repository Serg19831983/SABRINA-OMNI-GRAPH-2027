# SABRINA OMNI-GRAPH 2027 - Hybrid Edge-to-GPU OSINT & GraphRAG Platform
**SABRINA OMNI-GRAPH 2027** is a zero-dependency, local-first **Multi-Agent GraphRAG & Edge-to-GPU Intelligence** engine uniting a desktop GPU workstation (local Ollama CUDA inference) with an Android mobile terminal (Termux + ADB Reverse Tethering).
## Complete Repository Structure
- `omni_graph.py` - Main zero-dependency GraphRAG server (SQLite WAL, FTS5 transliteration, Cosine Vector Search, SSE live canvas, `/report` dossier generator).
- `license_manager.py` - Cryptographic HMAC-SHA256 license key issuer and validator (`Starter`, `Pro`, `Enterprise`).
- `auth_sync_gateway.py` - Basic-Auth reverse proxy (`:5060`) with automated 60-second SQLite `.db` sync to Android storage.
- `modules/graph_rag_moa.py` - Vector embedding indexer (`nomic-embed-text`) and semantic similarity engine.
- `modules/hybrid_ollama_brain.py` - Parallel Mixture-of-Agents (MoA) entity and relation extractor.
- `modules/unified_sync_hub.py` - Real-time cross-device clipboard & command sync bridge (`:5055`).
- `scripts/OMNI_HYPER_MASTER_2027.ps1` - Full Windows workstation + ADB cluster orchestrator.
- `install.ps1` & `Dockerfile` - One-click local or containerized deployment.
## Quick Start
```powershell
git clone https://github.com/Serg19831983/SABRINA-OMNI-GRAPH-2027.git
cd SABRINA-OMNI-GRAPH-2027
.\install.ps1
```
Open `http://127.0.0.1:5050` in your browser.

## Open Access (100% Free & Open Source)
All features (GraphRAG, MoA, Vector Search, Reports) are unlocked with zero restrictions under the MIT License.

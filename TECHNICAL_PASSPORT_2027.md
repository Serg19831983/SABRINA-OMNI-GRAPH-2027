Это технический паспорт-бриф, оптимизированный для мгновенной инициализации контекста в любой LLM-сессии. Он содержит все критические параметры архитектуры **SABRINA OMNI-GRAPH 2027 & EMPIRE APEX**.

***

# 📑 TECHNICAL PASSPORT: SABRINA OMNI-GRAPH 2027 & EMPIRE APEX
**Version:** 2027.2 (Commercial Release)
**Architect:** SABRINA-2027 (High-Level Autonomous AI Architect)
**Status:** Production Ready / Sovereign AI Cluster

## 1. HARDWARE & NETWORK TOPOLOGY
### 🖥️ Compute Node (PC)
- **Host:** DESKTOP-RIBA570 | **OS:** Windows 10 IoT Enterprise LTSC
- **CPU:** AMD Ryzen 7 3700X (8-Core)
- **RAM:** 48 GB DDR4
- **GPU:** NVIDIA GeForce RTX 3060 (12GB VRAM)
- **Primary Python:** `C:\AI_Project\ComfyUI\venv_prod\Scripts\python.exe`
- **Voice Python:** `C:\AI_Project\comfyui-production\venv_voice\Scripts\python.exe`

### 📱 Edge Node (Smartphone)
- **Device:** Samsung Galaxy S24 FE (SM-S721U1) | **OS:** One UI 9.0 (Android 17)
- **Specs:** 120.0 Hz (Hard), Animations 0.0, AOT SPEED, SetEdit GRANTED.
- **Bridge:** USB ADB (Ports 11434, 8188, 9000) | **Storage:** `/sdcard/OMNI_GRAPH_2027/`

### 🌐 Port Matrix (Strict Mapping)
| Port | Service | Path / Description |
| :--- | :--- | :--- |
| **5050** | PC Graph | `omni_graph.py` (SQLite WAL + FTS5 + Vector Search) |
| **5051** | Phone Graph | `adb forward tcp:5051 tcp:5050` (Mirrored Graph) |
| **5055** | Sync Hub | `unified_sync_hub.py` (PC <-> Phone Chat/Sync) |
| **5060** | Auth Gateway | `auth_sync_gateway.py` (HTTPS, Basic Auth, 60s Sync) |
| **8188** | ComfyUI | Production Engine (`--fp32-vae`, `wanBlockSwap=10`) |
| **9000** | Studio Hub | Empire Studio Hub (Management & Orchestration) |
| **11434** | Ollama | Local LLM Inference (sabrina-2027, qwen2.5:14b, etc.) |

---

## 2. CORE MODULES & CAPABILITIES (v2027.2)
### 🏗️ Infrastructure & Logic
- **GraphRAG Engine:** `omni_graph.py` - Multi-agent knowledge graph with vector search.
- **License Manager:** `license_manager.py` - Commercial integrity & auth.
- **Immortal Memory:** `immortal_memory.py` - Persistent state across sessions (`apex_memory.db`).
- **Deep Auditor:** `deep_auditor.py` - Automated QC for AI outputs and system logs.

### 🎨 Media & Production
- **Render Master:** `RENDER_MASTER_2027.py` - High-fidelity rendering pipeline.
- **Pipeline Orchestrator:** `pipeline_orchestrator.py` - Multi-step task automation.
- **Vision Critic:** `vision_critic.py` - Gemma4-GPU based visual QC (anatomy, focus, artifacts).

### 📡 Connectivity & Voice
- **Voice Bridge:** `voice_bridge.py` - Gemini-2.5-flash / Qwen2.5:14b integration.
- **TG Bridge:** `tg_bridge.py` - Telegram automation & notification layer.
- **VRAM Cleaner:** `vram_cleaner.py` - Dynamic memory management (`keep_alive=0`).

---

## 3. HARD INVARIANTS & SECURITY (NON-NEGOTIABLE)
### 🛡️ System Protections
- **DANGEROUS_PATTERNS:** Block all `rm`, `del`, `iex` commands in script execution.
- **Port Integrity:** Do NOT overwrite or redirect ports 5050-5060 unless explicitly commanded.
- **Binder IPC:** Use established bridge protocols for PC-Phone communication.

### ⚙️ Technical Standards
- **Encoding:** Strict UTF-8 without BOM (`UTF8Encoding(False)`).
- **Parsing:** Mandatory `ast.parse()` for dynamic code analysis.
- **VRAM Management:** 
    - ComfyUI: `--fp32-vae` (Mandatory for 12GB VRAM).
    - Wan 2.2 MoE 14B: `wanBlockSwap=10` (Fallback to 14 on OOM).
    - LLM Inference: `keep_alive=0` before rendering tasks.

---

## 4. SCALING & ROADMAP
1. **Phase 1 (Current):** Stabilization of `auth_sync_gateway.py` and full GraphRAG integration.
2. **Phase 2 (Expansion):** Dockerization of the entire `C:\AI_Project` cluster for multi-GPU scaling.
3. **Phase 3 (Autonomy):** Implementation of MoA (Mixture of Agents) for autonomous "Deep Audit" loops.
4. **Phase 4 (Global):** Deployment of the `OMNI_GRAPH_2027_GITHUB` repo as a production-ready SaaS backend.

***
**[END OF BRIEF]**
*Instruction to AI: "Acknowledge receipt of the SABRINA OMNI-GRAPH 2027 Passport. All subsequent actions must adhere to the Hard Invariants and Port Matrix provided."*
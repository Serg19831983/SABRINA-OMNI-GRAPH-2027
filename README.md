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

Что этот проект реально делает на практике (понятным языком):

1. Строит карту связей из каши текста (omni_graph.py + hybrid_ollama_brain.py):
	• Вы кидаете в него сырой текст, список контактов, выписку из реестра или досье — а ваши локальные модели на видеокарте RTX 3060 (qwen2.5:14b, sabrina-2027, gemma4-gpu) сами вытаскивают оттуда людей, компании, машины (VIN) и рисуют интерактивную паутину, кто с кем связан и чем владеет.
2. Ищет по смыслу и с транслитерацией (graph_rag_moa.py + SQLite FTS5):
	• Обычный поиск (Ctrl+F) не найдёт «Иванов», если в базе записано Ivanov или опечатка. Ваш движок автоматически переводит кириллицу в латиницу (TRANSLIT) и считает математические векторы смысла (nomic-embed-text) — находит нужный узел, даже если вы забыли точное имя.
3. Работает на 100% автономно без интернета и слива данных:
	• В отличие от облачных нейросетей, здесь ни один паспорт, телефон или документ не уходит на чужие серверы. Всё крутится на вашем железе (RTX 3060) и бесплатно.
4. Генерирует готовые отчёты-досье (/report?id=...):
	• Вы нажимаете на любого человека или фирму на графе, жмёте кнопку отчёта — система сама собирает таблицу всех его связей и открывает чистый документ для печати или сохранения в PDF.
5. Связывает телефон и ПК в единый пульт (unified_sync_hub.py + auth_sync_gateway.py):
	• Вы можете открыть этот граф с телефона из любой точки мира по защищённому паролем HTTPS-туннелю (5060), а база данных сама синхронизируется между компьютером и смартфоном по кабелю

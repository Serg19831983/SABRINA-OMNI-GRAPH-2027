# SABRINA OMNI-GRAPH 2027 // SUPREME ENTERPRISE EDITION (v2027.100)
Локально-облачная платформа графовой аналитики (GraphRAG), CUDA-поиска и OSINT-разбора документов на базе Python, PyTorch CUDA (RTX 3060), SQLite WAL/FTS5 и мультимодальных моделей Ollama (gemma4-gpu, qwen2.5vl:7b, 
nomic-embed-text).
## Ключевые возможности (v2027.100-SUPREME - 32 эндпоинта)
- **Визуальный движок и GraphRAG:** физическая раскладка на Canvas, поиск кратчайших путей BFS с золотой подсветкой (/api/path), гибридный поиск RRF + PyTorch CUDA-тензоры (cuda_vec_engine.py), фильтр системных узлов и 1-клик «Демо-режим» (demo_public_2027.db).
- **Совет ИИ и мультимодальный импорт:** параллельный анализ (/api/council), автоматический сборщик сущностей (omni_collector_2027.py), фоновый наблюдатель INBOX\, живой веб-поиск (/api/web_osint), пробив ЄДРПОУ, VIN, Судебного реестра и Реестра должников.
- **Документы, MCP и экспорт:** генератор официальных обращений (/api/civic_doc), печатные досье (/report), сервер JSON-RPC 2.0 (/mcp), мгновенный экспорт в **Word (.docx)**, **Markdown (.md)**, **Excel (.csv)** и автономный портативный HTML-граф (/export.html).
## Быстрый старт (Windows PowerShell)
```powershell
git clone https://github.com/Serg19831983/SABRINA-OMNI-GRAPH-2027.git
cd SABRINA-OMNI-GRAPH-2027
.\install.ps1
.\START_ALL_2027.ps1
```
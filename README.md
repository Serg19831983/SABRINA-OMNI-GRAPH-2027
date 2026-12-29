# SABRINA OMNI-GRAPH 2027 // APEX COMMAND
Локальная автономная система графовой аналитики (GraphRAG) и разбора документов на базе Python, SQLite (WAL + FTS5) и локальных моделей Ollama.
## Полный функционал (v2027.26)
- **Интерактивный граф (`ui_enterprise.html`):** физический движок расталкивания узлов на Canvas, зум, панорамирование, ручное добавление/удаление узлов и связей, золотая подсветка цепочек BFS.
- **Протокол MCP (`/mcp`):** стандартный JSON-RPC 2.0 сервер для подключения внешних AI-агентов (`search_graph`, `get_hubs`, `council_analyze`).
- **GraphRAG и Аналитика:** автоматическая кластеризация сообществ (`/api/clusters`), гибридный поиск RRF (FTS5 + `nomic-embed-text`), аудит противоречий и дублей ЄДРПОУ (`/api/audit`).
- **Совет ИИ и INBOX:** параллельный разбор текстов (`/api/council`), парсинг CSV (`/api/import_csv`), PDF (`/api/import_pdf`) и скриншотов через `qwen2.5vl:7b` (`/api/import_img`).
- **OSINT-коннекторы и экспорт:** пробив ЄДРПОУ (Clarity), VIN (NHTSA), Судебный реестр, Реестр должников, «Пробив 360°», экспорт в CSV, автономный HTML-граф (`/export.html`), печатные досье (`/report`) и Telegram (`/api/tg_send`).
## Быстрый старт (Windows PowerShell)
```powershell
git clone https://github.com/Serg19831983/SABRINA-OMNI-GRAPH-2027.git
cd SABRINA-OMNI-GRAPH-2027
.\install.ps1
```

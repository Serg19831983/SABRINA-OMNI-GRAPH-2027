# SABRINA OMNI-GRAPH 2027
Локальная платформа графовой аналитики (GraphRAG) и разбора документов на базе Python, SQLite и моделей Ollama.
## Ключевые возможности (v2027.27)
- **Визуальный граф:** физическая раскладка на Canvas, поиск кратчайших путей BFS с подсветкой и фильтр связей по времени.
- **Протокол MCP (/mcp):** JSON-RPC 2.0 сервер для подключения внешних AI-агентов.
- **GraphRAG и контроль качества:** кластеризация сообществ, гибридный поиск RRF и аудит конфликтующих связей.
- **Мультимодальный импорт и OSINT:** разбор текстов, CSV, PDF и изображений через локальные модели Ollama, проверка кодов компаний, VIN и реестров, экспорт в CSV, HTML и PDF.
## Быстрый старт (Windows PowerShell)
```powershell
ollama pull qwen2.5:14b
ollama pull qwen2.5vl:7b
ollama pull nomic-embed-text
git clone https://github.com/Serg19831983/SABRINA-OMNI-GRAPH-2027.git
cd SABRINA-OMNI-GRAPH-2027
.\install.ps1
.\START_ALL_2027.ps1
```
# SABRINA OMNI-GRAPH 2027 - GRAND MASTER CODEX (ПК + ANDROID + GITHUB)
## 1. Узлы и шина портов (DESKTOP-RIBA570 <-> Samsung S24 FE)
- **5050**: C:\OMNI_GRAPH_2027_PC\omni_graph.py (Ядро графа SQLite WAL + FTS5 + Vector Search)
- **5060**: C:\OMNI_GRAPH_2027_PC\auth_sync_gateway.py (Внешний HTTPS-шлюз с Basic Auth и автосинхронизацией БД каждые 60с)
- **5055**: C:\OMNI_PC_BRIDGE\unified_sync_hub.py (Единый синхронный мост-чат ПК <-> Телефон)
- **11434**: Ollama RTX 3060 12GB (sabrina-2027, sabrina-director-turbo, qwen2.5:14b, gemma4-gpu, qwen2.5vl:7b, 
omic-embed-text)
- **8188 / 9000**: ComfyUI Production (--fp32-vae, wanBlockSwap=10) + Empire Studio Hub
## 2. Репозиторий GitHub (C:\OMNI_GRAPH_2027_GITHUB)
- Чистый автономный код без персональных данных, MIT License, .gitignore, готов к gh repo create.
## 3. Отобранное ядро знаний (sabrina-2027)
=== OLLAMA GOLDEN EXTRACT 2027 (sabrina-2027:latest) ===

ВЫВОД:
EMPIRE APEX 2027: Автономная архитектура AI-студии для RTX 3060 12GB. Ключевые модули: voice_bridge (Gemini-2.5-flash/Qwen2.5:14b), vram_cleaner (keep_alive=0), vision_critic (gemma4-gpu), deep_auditor, tg_bridge, immortal_memory. Правила защиты: DANGEROUS_PATTERNS (блокировка rm, del, iex), --fp32-vae, wanBlockSwap=10. Инфраструктура: Samsung S24 FE (ADB), Ollama, ComfyUI.

ОТОБРАННЫЕ УЗЛЫ:
- [person] Сергей (serg111) (OWNER_ARCHITECT)
- [company] EMPIRE STUDIO (CORE_ENTITY)
- [doc] voice_bridge.py (MOD_VOICE)
- [doc] vram_cleaner.py (MOD_VRAM)
- [doc] vision_critic.py (MOD_VISION)
- [doc] deep_auditor.py (MOD_AUDIT)
- [doc] tg_bridge.py (MOD_TG)
- [doc] immortal_memory.py (MOD_MEM)
- [doc] paths_config.py (MOD_PATH)
- [doc] RENDER_MASTER_2027.py (MOD_RENDER)
- [doc] pipeline_orchestrator.py (MOD_PIPE)
- [doc] EMPIRE_SMART_INDEX_2027.txt (DOC_NAV)
- [doc] HANDOFF_NEXT_SESSION.txt (DOC_CONTEXT)
- [doc] EMPIRE_APEX_MASTER_ARCHIVE_2027.txt (DOC_ARCHIVE)

ОТОБРАННЫЕ СВЯЗИ:
- Сергей (serg111) --[Owner]--> EMPIRE STUDIO
- EMPIRE STUDIO --[Core Module]--> voice_bridge.py
- EMPIRE STUDIO --[Core Module]--> vram_cleaner.py
- EMPIRE STUDIO --[Core Module]--> vision_critic.py
- EMPIRE STUDIO --[Core Module]--> deep_auditor.py
- EMPIRE STUDIO --[Core Module]--> tg_bridge.py
- EMPIRE STUDIO --[Core Module]--> immortal_memory.py
- EMPIRE STUDIO --[Core Module]--> paths_config.py
- EMPIRE STUDIO --[Core Module]--> RENDER_MASTER_2027.py
- EMPIRE STUDIO --[Core Module]--> pipeline_orchestrator.py
- EMPIRE STUDIO --[Navigation]--> EMPIRE_SMART_INDEX_2027.txt
- EMPIRE STUDIO --[Context]--> HANDOFF_NEXT_SESSION.txt
- EMPIRE STUDIO --[Archive]--> EMPIRE_APEX_MASTER_ARCHIVE_2027.txt

## 4. Последний срез лога сессии
```text
>>         res = _post_json(OLLAMA + "/api/generate", {"model": m, "prompt": prompt, "format": "json", "stream": False, "keep_alive": "2m", "options": {"temperature": 0.1}}, timeout=120)
>>         return json.loads(res.get("response", "{}"))
>>     with concurrent.futures.ThreadPoolExecutor(max_workers=len(pool)) as ex:
>>         for fut in concurrent.futures.as_completed([ex.submit(_ask, m) for m in pool]):
>>             try:
>>                 d = fut.result()
>>                 for n in d.get("nodes", list()):
>>                     if n.get("name"): nodes[n["name"].strip()] = n.get("type", "company")
>>                 for e in d.get("edges", list()):
>>                     if e.get("src") and e.get("dst"): edges[(e["src"].strip(), e["dst"].strip())] = e.get("label", "Зв'язок")
>>             except Exception: pass
>>     with _db_lock, get_conn() as db:
>>         id_map = dict()
>>         for nm, et in nodes.items():
>>             id_map[nm.lower()] = upsert_entity(db, nm, et, source="moa_rtx3060")
>>         added_e = 0
>>         for (s, d), lbl in edges.items():
>>             sid, tid = id_map.get(s.lower()), id_map.get(d.lower())
>>             if sid and tid and upsert_relation(db, sid, tid, lbl, False, 0.95, "moa_rtx3060"): added_e += 1
>>         db.commit()
>>     reindex_vectors()
>>     broadcast("moa_done", {"nodes": len(nodes), "edges": added_e})
>>     return {"models": pool, "nodes_added": len(nodes), "edges_added": added_e}
>>
>> def sync_empire_cluster():
>>     init_db()
>>     with _db_lock, get_conn() as db:
>>         hub = upsert_entity(db, "EMPIRE APEX STUDIO (RTX 3060 12GB)", "person", code="DESKTOP-RIBA570", source="empire_core")
>>         for nm, et, role in [
>>             ("sabrina-2027:latest (8.0 GB)", "company", "Главный оркестратор"),
>>             ("sabrina-director-turbo:latest (8.0 GB)", "company", "Турбо-режиссёр"),
>>             ("qwen2.5:14b (9.0 GB)", "company", "Глубокий аналитик JSON"),
>>             ("gemma4-gpu:latest (8.0 GB)", "company", "CUDA Vision Critic"),
>>             ("qwen2.5vl:7b (6.0 GB)", "vehicle", "Мультимодальный OCR"),
>>             ("ComfyUI Production (:8188)", "vehicle", "Рендер RTX 3060 (--fp32-vae)"),
>>             ("Empire Studio Hub (:9000)", "vehicle", "Очередь задач"),
>>
>>
>>
>>
```
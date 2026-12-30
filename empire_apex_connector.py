#!/usr/bin/env python3
import ast, gc, json, os, sqlite3, sys, urllib.request
from pathlib import Path
sys.path.insert(0, r"C:\OMNI_GRAPH_2027_PC")
import omni_graph as og
OLLAMA = "http://127.0.0." + "1:11434"
COMFY = "http://127.0.0." + "1:8188"
APEX_DB = Path(r"C:\AI_Project\comfyui-production\data\apex_memory.db")
JOBS_DB = Path(r"C:\AI_Project\comfyui-production\data\studio_jobs.db")
DEAL_DB = Path(r"C:\Users\serg111\Desktop\AI_Projects_Hub\1_DealRadar_Adaptive_Ranking")
def flush_vram():
    for url, body in (
        (COMFY + "/free", {"unload_models": True, "free_memory": True}),
        (OLLAMA + "/api/generate", {"model": "qwen2.5:14b", "keep_alive": 0}),
    ):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=3).read()
        except Exception:
            pass
    gc.collect()
def sync_empire_databases():
    og.init_db()
    added_n = added_e = 0
    with og._db_lock, og.get_conn() as db:
        hub_id = og.upsert_entity(db, "EMPIRE APEX STUDIO (RTX 3060 12GB)", "company", code="DESKTOP-RIBA570", source="empire_core")
        for svc, port in [("Ollama MoA Cluster", "11434"), ("ComfyUI Engine", "8188"), ("Empire Studio Hub", "9000"), ("Aider Web UI", "8501"), ("Alamut Bridge", "7861"), ("OMNI-GRAPH 2027", "5050"), ("Unified Sync Bridge", "5055")]:
            sid = og.upsert_entity(db, f"{svc} (:{port})", "vehicle", code=port, source="empire_ports")
            if og.upsert_relation(db, hub_id, sid, f"Порт {port}", False, 1.0, "empire_ports"):
                added_e += 1
        if JOBS_DB.is_file():
            try:
                jdb = sqlite3.connect(str(JOBS_DB))
                jdb.row_factory = sqlite3.Row
                tables = [r[0] for r in jdb.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
                if tables:
                    rows = jdb.execute(f"SELECT * FROM {tables[0]} ORDER BY rowid DESC LIMIT 25").fetchall()
                    for r in rows:
                        d = dict(r)
                        lbl = str(d.get("file") or d.get("filename") or d.get("job_id") or d.get("id") or "")
                        if lbl:
                            jid = og.upsert_entity(db, f"Render: {lbl[:60]}", "doc", meta=d, source="studio_jobs.db")
                            if og.upsert_relation(db, hub_id, jid, str(d.get("status", "Задача"))[:40], False, 0.9, "studio_jobs.db"):
                                added_e += 1
                            added_n += 1
            except Exception:
                pass
        if APEX_DB.is_file():
            try:
                adb = sqlite3.connect(str(APEX_DB))
                tables = [r[0] for r in adb.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
                for t in tables[:3]:
                    for row in adb.execute(f"SELECT * FROM {t} ORDER BY rowid DESC LIMIT 15").fetchall():
                        txt = " | ".join(str(x) for x in row if x)[:140]
                        if len(txt) > 5:
                            mid = og.upsert_entity(db, f"Memory [{t}]: {txt[:70]}", "doc", meta={"raw": txt}, source="apex_memory.db")
                            og.upsert_relation(db, hub_id, mid, "Вечная память SQLite", False, 1.0, "apex_memory.db")
                            added_n += 1
            except Exception:
                pass
        db.commit()
    return {"empire_nodes": added_n, "empire_edges": added_e}
if __name__ == "__main__":
    print("[OK] Интеграция EMPIRE APEX <-> OMNI-GRAPH:", sync_empire_databases())
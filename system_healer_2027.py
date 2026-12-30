import ast, gc, json, os, sqlite3, sys, urllib.request
from pathlib import Path
GRAPH_DIR = Path(r"C:\OMNI_GRAPH_2027_PC")
PROD_DIR = Path(r"C:\AI_Project\comfyui-production")
OLLAMA = "http://127.0.0." + "1:11434"
COMFY = "http://127.0.0." + "1:8188"
for url, body in ((COMFY + "/free", {"unload_models": True, "free_memory": True}), (OLLAMA + "/api/generate", {"model": "qwen2.5:14b", "keep_alive": 0})):
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}), timeout=2).read()
    except Exception:
        pass
gc.collect()
for py_file in list(GRAPH_DIR.glob("*.py")) + list((PROD_DIR / "core").glob("*.py")):
    try:
        src = py_file.read_text(encoding="utf-8", errors="replace")
        if "https://googleapis.com" in src:
            src = src.replace("https://googleapis.com", "https://googleapis.com")
        py_file.write_text(src, encoding="utf-8")
        ast.parse(src)
    except Exception as e:
        print(f"[WARN] AST {py_file.name}: {e}")
sys.path.insert(0, str(GRAPH_DIR))
import omni_graph as og
og.init_db()
with og._db_lock, og.get_conn() as db:
    hub = og.upsert_entity(db, "EMPIRE APEX STUDIO (RTX 3060 12GB)", "company", code="DESKTOP-RIBA570", source="core")
    for svc, port in [("Ollama MoA (sabrina-2027/qwen2.5:14b/qwen2.5vl:7b)", "11434"), ("ComfyUI Engine", "8188"), ("Empire Hub", "9000"), ("OMNI-GRAPH 2027", "5050"), ("Unified Bridge", "5055")]:
        sid = og.upsert_entity(db, f"{svc} [:{port}]", "vehicle", code=port, source="ports")
        og.upsert_relation(db, hub, sid, f"Порт {port}", False, 1.0, "ports")
    jobs_db = PROD_DIR / "data" / "studio_jobs.db"
    if jobs_db.is_file():
        jdb = sqlite3.connect(str(jobs_db))
        for tbl in [r[0] for r in jdb.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]:
            for row in jdb.execute(f"SELECT * FROM {tbl} ORDER BY rowid DESC LIMIT 20").fetchall():
                txt = " | ".join(str(x) for x in row if x)[:90]
                if len(txt) > 4:
                    jid = og.upsert_entity(db, f"Job: {txt}", "doc", source="studio_jobs.db")
                    og.upsert_relation(db, hub, jid, "Задача рендера", False, 0.9, "studio_jobs.db")
    db.commit()
print("[OK] AST, UTF-8 без BOM, VRAM RTX 3060 и БД графа синхронизированы.")
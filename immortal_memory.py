import sqlite3, time
DB = r"C:\AI_Project\comfyui-production\data\apex_memory.db"
def remember(key: str, value: str) -> None:
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS facts (k TEXT PRIMARY KEY, v TEXT, ts REAL)")
        c.execute("INSERT OR REPLACE INTO facts VALUES (?, ?, ?)", (key, value, time.time()))
def recall_all() -> str:
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS facts (k TEXT PRIMARY KEY, v TEXT, ts REAL)")
        rows = c.execute("SELECT k, v FROM facts ORDER BY ts DESC LIMIT 30").fetchall()
    return "\n".join(f"- {k}: {v}" for k, v in rows)
remember("cluster_node", "DESKTOP-RIBA570 | Ryzen 7 3700X | 48GB RAM | RTX 3060 12GB CUDA 12.6")
remember("invariants", "UTF-8 no-BOM, ast.parse(), --fp32-vae, no system Python310")
print("[OK] IMMORTAL MEMORY DB INITIALIZED")
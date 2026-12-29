#!/usr/bin/env python3
import concurrent.futures, hashlib, json, math, os, re, sqlite3, urllib.request
BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "omni_graph_2027.db")
OLLAMA = "http://127.0.0." + "1:11434"
MCP = "http://127.0.0." + "1:5050/mcp"
MOA_POOL = ["sabrina-2027:latest", "sabrina-director-turbo:latest", "qwen2.5:14b", "gemma4-gpu:latest"]
def _api(url, payload=None, timeout=90):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST" if payload is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="ignore"))
def init_vector_store():
    with sqlite3.connect(DB) as db:
        db.execute("PRAGMA journal_mode=WAL;")
        db.execute("""CREATE TABLE IF NOT EXISTS entity_vectors (
            entity_id INTEGER PRIMARY KEY,
            sha256 TEXT NOT NULL,
            vec_json TEXT NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );""")
        db.commit()
def get_embedding(text):
    try:
        res = _api(OLLAMA + "/api/embeddings", {"model": "nomic-embed-text", "prompt": text[:2000]}, timeout=15)
        return res.get("embedding", [])
    except Exception:
        return []
def index_all_entities():
    init_vector_store()
    indexed = 0
    with sqlite3.connect(DB) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT id, name, entity_type, code, meta_json FROM entities").fetchall()
        for r in rows:
            blob = f"{r['name']} | {r['entity_type']} | {r['code'] or ''} | {r['meta_json'] or ''}"
            h = hashlib.sha256(blob.encode("utf-8")).hexdigest()
            cur = db.execute("SELECT sha256 FROM entity_vectors WHERE entity_id=?", (r["id"],)).fetchone()
            if cur and cur["sha256"] == h:
                continue
            vec = get_embedding(blob)
            if vec:
                db.execute("INSERT OR REPLACE INTO entity_vectors(entity_id, sha256, vec_json) VALUES(?,?,?)", (r["id"], h, json.dumps(vec)))
                indexed += 1
        db.commit()
    return indexed
def semantic_search(query, top_k=8):
    q_vec = get_embedding(query)
    if not q_vec:
        return []
    q_norm = math.sqrt(sum(x * x for x in q_vec)) or 1.0
    scored = []
    with sqlite3.connect(DB) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT e.id, e.name, e.entity_type, v.vec_json FROM entities e JOIN entity_vectors v ON e.id=v.entity_id").fetchall()
        for r in rows:
            v = json.loads(r["vec_json"])
            if len(v) != len(q_vec): continue
            dot = sum(a * b for a, b in zip(q_vec, v))
            v_norm = math.sqrt(sum(x * x for x in v)) or 1.0
            scored.append((round(dot / (q_norm * v_norm), 4), r["id"], r["name"], r["entity_type"]))
    scored.sort(reverse=True)
    return [{"score": s, "id": i, "name": n, "type": t} for s, i, n, t in scored[:top_k]]
if __name__ == "__main__":
    cnt = index_all_entities()
    print(f"[OK] GraphRAG Vector Store: проиндексировано {cnt} новых векторов.")
    print("[TEST] Семантический поиск 'ИИ оркестратор и видеокарта':", semantic_search("ИИ оркестратор и видеокарта", 3))
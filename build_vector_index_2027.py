import json, pathlib, sqlite3, struct, urllib.request
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
SRC_DB = VAULT / "ALAMUT_COLLECT" / "alamut_collect.db"
VEC_DB = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\vector_index_2027.db")
OLLAMA = "http://127.0.0.1:11434"
def get_emb(txt: str):
    payload = json.dumps({"model": "nomic-embed-text", "prompt": txt[:3500], "keep_alive": 0}).encode("utf-8")
    req = urllib.request.Request(OLLAMA + "/api/embeddings", data=payload, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8")).get("embedding", [])
def build_vectors():
    if not SRC_DB.exists():
        print("[!] alamut_collect.db не найден")
        return
    with sqlite3.connect(str(SRC_DB)) as sdb, sqlite3.connect(str(VEC_DB)) as vdb:
        vdb.execute("CREATE TABLE IF NOT EXISTS doc_vectors (sha256 TEXT PRIMARY KEY, name TEXT, dim INTEGER, vec BLOB)")
        done = {r[0] for r in vdb.execute("SELECT sha256 FROM doc_vectors")}
        rows = sdb.execute("SELECT sha256, name, text FROM docs").fetchall()
        added = 0
        for sha, name, txt in rows:
            if sha in done or not txt.strip():
                continue
            vec = get_emb(f"{name}\n{txt}")
            if vec:
                blob = struct.pack(f"<{len(vec)}f", *vec)
                vdb.execute("INSERT OR REPLACE INTO doc_vectors VALUES (?,?,?,?)", (sha, name, len(vec), blob))
                added += 1
        vdb.commit()
        tot = vdb.execute("SELECT COUNT(*) FROM doc_vectors").fetchone()[0]
        print(f"[VECTOR INDEX OK] Новых векторов: +{added} | Всего в RTX 3060 индексе: {tot} -> {VEC_DB.name}")
if __name__ == "__main__":
    build_vectors()
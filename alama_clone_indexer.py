import datetime, hashlib, json, pathlib, sqlite3, struct, urllib.request
CLONE = pathlib.Path(r"C:\ALAMA_CLONE_2027")
IDX_DB = CLONE / "DB" / "alama_clone_index.db"
HOST = "127.0.0." + "1"
API_EMB = f"http://{HOST}:11434/api/embeddings"
READONLY_ROOTS = [
    pathlib.Path(r"C:\SABRINA_UNIFIED_APEX_2027"),
    pathlib.Path(r"C:\OMNI_GRAPH_2027_PC"),
    pathlib.Path(r"C:\AI_Project"),
    pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
]
EXT_OK = {".md", ".txt", ".json", ".py", ".ps1", ".html"}
SKIP = {"venv_prod", ".git", "__pycache__", "node_modules", "models", "checkpoints", "loras", "vae"}
def embed_clone(txt: str):
    payload = json.dumps({"model": "nomic-embed-text", "prompt": txt[:3000], "keep_alive": 0}).encode("utf-8")
    try:
        req = urllib.request.Request(API_EMB, data=payload, headers={"Content-Type": "application/json"})
        return json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8")).get("embedding", [])
    except Exception:
        return []
def run_clone_index():
    with sqlite3.connect(str(IDX_DB)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS clone_docs (sha256 TEXT PRIMARY KEY, cat TEXT, name TEXT, path TEXT, dim INTEGER, vec BLOB, ts TEXT)")
        seen = {r[0] for r in db.execute("SELECT sha256 FROM clone_docs")}
        scanned, added = 0, 0
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        for root in READONLY_ROOTS:
            if not root.exists(): continue
            for f in root.rglob("*"):
                if not f.is_file() or f.suffix.lower() not in EXT_OK: continue
                if any(p in SKIP for p in f.parts): continue
                if f.stat().st_size > 1_500_000 or f.stat().st_size < 15: continue
                scanned += 1
                raw = f.read_text(encoding="utf-8-sig", errors="ignore")
                h = hashlib.sha256(raw.encode("utf-8", errors="ignore")).hexdigest()
                if h in seen: continue
                low = f.name.lower()
                cat = "PASSPORT_ENV" if any(k in low for k in ("passport", "паспорт", "manifest", "memory", "config", "env", "verdict")) else "DATA_CODE"
                v = embed_clone(f"{cat} | {f.name}\n{raw[:2500]}")
                blob = struct.pack(f"<{len(v)}f", *v) if v else b""
                db.execute("INSERT OR REPLACE INTO clone_docs VALUES (?,?,?,?,?,?,?)", (h, cat, f.name, str(f), len(v), blob, ts))
                seen.add(h)
                added += 1
        db.commit()
        tot = db.execute("SELECT COUNT(*) FROM clone_docs").fetchone()[0]
        passports = db.execute("SELECT name, path FROM clone_docs WHERE cat='PASSPORT_ENV' ORDER BY name").fetchall()
    lines = [
        f"# АЛАМА КЛОН // ИНКРЕМЕНТАЛЬНЫЙ ИНДЕКС ОКРУЖЕНИЯ ({ts})\n",
        f"- **Режим:** Изолированный клон (`C:\\ALAMA_CLONE_2027`), боевое ядро не затронуто.",
        f"- **Просканировано файлов:** {scanned} | **Добавлено новых:** +{added} | **Всего в базе клона:** {tot}\n",
        f"## НАЙДЕННЫЕ ПАСПОРТА И КОНФИГИ ОКРУЖЕНИЯ ({len(passports)}):"
    ]
    for nm, pt in passports[:50]:
        lines.append(f"- **{nm}** -> `{pt}`")
    if not passports:
        lines.append("- Все файлы окружения записаны в категорию `DATA_CODE`.")
    rep = CLONE / "REPORTS" / "ALAMA_CLONE_INDEX_REPORT.md"
    rep.write_text("\n".join(lines), encoding="utf-8-sig")
    print(f"[ALAMA CLONE OK] Всего в индексе клона: {tot} (+{added}) -> {rep}")
if __name__ == "__main__":
    run_clone_index()
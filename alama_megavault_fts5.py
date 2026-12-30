import datetime, hashlib, json, pathlib, re, sqlite3, urllib.request
CLONE = pathlib.Path(r"C:\ALAMA_CLONE_2027")
FTS_DB = CLONE / "DB" / "alama_megavault_fts5.db"
HOST = "127.0.0." + "1"
API_CHAT = f"http://{HOST}:11434/api/chat"
MEGA_TARGETS = [
    "ALL_REPORTS_FOR_AI.txt",
    "APEX_MASTER_CODEX_2027.txt",
    "System_Passport.txt",
    "TELEGRAM_AND_PHONE_INSIGHTS.txt",
    "VSE_MOI_TRUDY.txt",
    "ONLY_MY_QUERIES.txt",
    "discovered_assets.txt",
    "FULL_INDEX.txt",
    "PASSPORT_ACHIEVEMENTS.txt",
    "УЗЛЫ ПРОЕКТА.txt"
]
SEARCH_DIRS = [
    pathlib.Path(r"C:\SABRINA_UNIFIED_APEX_2027"),
    pathlib.Path(r"C:\_COLD_VAULT_LEGACY"),
    pathlib.Path(r"C:\OMNI_GRAPH_2027_PC"),
    pathlib.Path.home() / "Desktop"
]
def find_unique_mega_files():
    found = {}
    for d in SEARCH_DIRS:
        if not d.exists(): continue
        for name in MEGA_TARGETS:
            for f in d.rglob(name):
                if f.is_file() and f.stat().st_size > 100:
                    key = (f.name.lower(), f.stat().st_size)
                    if key not in found:
                        found[key] = f
    return list(found.values())
def build_fts5():
    files = find_unique_mega_files()
    with sqlite3.connect(str(FTS_DB)) as db:
        db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS mega_chunks USING fts5(doc_name, chunk_id, content, tokenize='unicode61')")
        db.execute("CREATE TABLE IF NOT EXISTS indexed_meta (path TEXT PRIMARY KEY, size INTEGER, chunks INTEGER)")
        done = {(r[0], r[1]) for r in db.execute("SELECT path, size FROM indexed_meta")}
        total_chunks = 0
        for f in files:
            st = (str(f), f.stat().st_size)
            if st in done: continue
            raw = f.read_text(encoding="utf-8-sig", errors="ignore")
            step = 4000
            c_idx = 0
            for pos in range(0, min(len(raw), 12_000_000), step):
                part = raw[pos:pos + step].strip()
                if len(part) > 50:
                    db.execute("INSERT INTO mega_chunks(doc_name, chunk_id, content) VALUES (?,?,?)", (f.name, c_idx, part))
                    c_idx += 1
            db.execute("INSERT OR REPLACE INTO indexed_meta VALUES (?,?,?)", (str(f), f.stat().st_size, c_idx))
            total_chunks += c_idx
        db.commit()
        all_chunks = db.execute("SELECT COUNT(*) FROM mega_chunks").fetchone()[0]
        queries = ["41251371", "38814318", "36790788", "38683110", "572:0083", "61013224", "Новіков", "Жуляни", "Магістраль"]
        hits_summary = []
        for q in queries:
            cnt = db.execute("SELECT COUNT(*) FROM mega_chunks WHERE mega_chunks MATCH ?", (f'"{q}"',)).fetchone()[0]
            sample = db.execute("SELECT doc_name, snippet(mega_chunks, 2, '[', ']', '...', 18) FROM mega_chunks WHERE mega_chunks MATCH ? LIMIT 2", (f'"{q}"',)).fetchall()
            hits_summary.append((q, cnt, sample))
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# АЛАМА КЛОН // ЕДИНЫЙ ИНДЕКС МЕГА-АРХИВОВ EVERYTHING (FTS5) - {ts}\n",
        f"- **Подключено уникальных мега-файлов (без дублей):** {len(files)}",
        f"- **Всего поисковых блоков в `alama_megavault_fts5.db`:** {all_chunks} (+{total_chunks} новых)\n",
        "## МГНОВЕННЫЙ ПОИСК ПО ВСЕМ 80+ МБ НАКОПЛЕННЫХ ТРУДОВ И ПАСПОРТОВ:"
    ]
    for q, cnt, samples in hits_summary:
        lines.append(f"- Ключ **`{q}`** - найдено в **{cnt}** блоках:")
        for dn, sn in samples:
            clean_sn = sn.replace("\n", " ").replace("\r", " ")
            lines.append(f"  - *{dn}*: `{clean_sn}`")
    rep = CLONE / "REPORTS" / "ALAMA_MEGAVAULT_FTS5_REPORT.md"
    rep.write_text("\n".join(lines), encoding="utf-8-sig")
    print(f"[MEGAVAULT FTS5 OK] Уникальных мега-файлов: {len(files)} | Блоков в FTS5: {all_chunks} -> {rep}")
if __name__ == "__main__":
    build_fts5()
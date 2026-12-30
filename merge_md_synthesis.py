import datetime, pathlib, sqlite3
CLONE = pathlib.Path(r"C:\ALAMA_CLONE_2027")
FTS_DB = CLONE / "DB" / "alama_megavault_fts5.db"
EXTRA_DIRS = [
    pathlib.Path(r"C:\SABRINA_UNIFIED_APEX_2027\03_LEGAL_AND_DOSSIERS"),
    pathlib.Path(r"C:\_COLD_VAULT_LEGACY")
]
EXTRA_NAMES = {"MASTER_INDEX.md", "ALAMA_10_MAIN_QUESTIONS_REPORT_2027.md", "DESKTOP_ENV_DISCOVERY_2027.md"}
with sqlite3.connect(str(FTS_DB)) as db:
    done = {(r[0], r[1]) for r in db.execute("SELECT path, size FROM indexed_meta")}
    added_blocks = 0
    for d in EXTRA_DIRS:
        if not d.exists(): continue
        for nm in EXTRA_NAMES:
            for f in d.rglob(nm):
                if f.is_file() and (str(f), f.stat().st_size) not in done:
                    raw = f.read_text(encoding="utf-8-sig", errors="ignore")
                    idx = 0
                    for pos in range(0, len(raw), 4000):
                        part = raw[pos:pos+4000].strip()
                        if len(part) > 40:
                            db.execute("INSERT INTO mega_chunks(doc_name, chunk_id, content) VALUES (?,?,?)", (f.name, idx, part))
                            idx += 1
                    db.execute("INSERT OR REPLACE INTO indexed_meta VALUES (?,?,?)", (str(f), f.stat().st_size, idx))
                    added_blocks += idx
    db.commit()
    tot_chunks = db.execute("SELECT COUNT(*) FROM mega_chunks").fetchone()[0]
    tot_files = db.execute("SELECT COUNT(*) FROM indexed_meta").fetchone()[0]
    deep_rep = CLONE / "REPORTS" / "ALAMA_CLONE_DEEP_HARVEST_2027.md"
    fts_rep = CLONE / "REPORTS" / "ALAMA_MEGAVAULT_FTS5_REPORT.md"
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    master = [
        f"# АЛАМА КЛОН // ЕДИНЫЙ СВОДНЫЙ ДАЙДЖЕСТ ВСЕХ АРХИВОВ ({ts})\n",
        f"- **Всего уникальных мега-файлов в FTS5:** {tot_files} | **Поисковых блоков:** {tot_chunks} (+{added_blocks} из .md отчётов)\n",
        "---\n"
    ]
    if fts_rep.exists():
        master.append(fts_rep.read_text(encoding="utf-8-sig"))
    if deep_rep.exists():
        master.append("\n---\n" + deep_rep.read_text(encoding="utf-8-sig"))
    out = CLONE / "REPORTS" / "ALAMA_CLONE_MASTER_SYNTHESIS_2027.md"
    out.write_text("\n".join(master), encoding="utf-8-sig")
    print(f"[SYNTHESIS ALL GREEN] Файлов в FTS5: {tot_files} | Блоков: {tot_chunks} -> {out}")
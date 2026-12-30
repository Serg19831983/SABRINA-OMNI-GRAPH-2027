import pathlib, re, sqlite3
DB = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db")
OUT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027" / "STAGE1_EVIDENCE_MATRIX_2027.md"
with sqlite3.connect(str(DB)) as db:
    ents = db.execute("SELECT id, name, entity_type FROM entities").fetchall()
    linked = 0
    for eid, ename, etype in ents:
        m = re.match(r"^(ЄДРПОУ|Кадастр|ВП №)\s+(.+)$", ename)
        if not m:
            continue
        code = m.group(2).strip()
        targets = db.execute("SELECT id, name FROM entities WHERE id != ? AND name LIKE ?", (eid, f"%{code}%")).fetchall()
        for tid, tname in targets:
            cur = db.execute("INSERT OR IGNORE INTO relations(source_id, target_id, label, source_ref) VALUES(?,?,?,?)", (eid, tid, "CANONICAL_MATCH", "stage1_linker"))
            linked += cur.rowcount
    db.commit()
    tot_e = db.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
    tot_r = db.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
    bridges = db.execute("""
        SELECT e1.name, r.label, e2.name FROM relations r
        JOIN entities e1 ON r.source_id = e1.id
        JOIN entities e2 ON r.target_id = e2.id
        WHERE r.source_ref = 'stage1_linker' ORDER BY e1.name
    """).fetchall()
lines = [f"# ЭТАП 1: МАТРИЦА ДОКАЗАТЕЛЬСТВ И СШИВКА УЗЛОВ ({tot_e} узлов / {tot_r} связей)\n", f"Новых канонических мостов: **{linked}**\n"]
for s, l, t in bridges:
    lines.append(f"- **{s}** `[{l}]` -> **{t}**")
OUT.write_text("\n".join(lines), encoding="utf-8-sig")
print(f"[STAGE-1 OK] Сшито мостов: +{linked} | Всего в БД: {tot_e}/{tot_r}")
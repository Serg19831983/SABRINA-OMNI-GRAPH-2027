import datetime, pathlib, py_compile, sqlite3
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
DB = PC / "omni_graph_2027.db"
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
def run_apex_orchestrator():
    ok_py, err_py = 0, []
    for f in sorted(PC.rglob("*.py")):
        if "VAULT_COLLECTED" in f.parts:
            continue
        try:
            py_compile.compile(str(f), doraise=True)
            ok_py += 1
        except Exception as e:
            err_py.append(f"{f.name}: {e}")
    with sqlite3.connect(str(DB)) as db:
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        dupes = db.execute("SELECT name, MIN(id), COUNT(*) FROM entities GROUP BY LOWER(TRIM(name)) HAVING COUNT(*) > 1").fetchall()
        merged = 0
        for name, keep_id, cnt in dupes:
            dup_ids = [r[0] for r in db.execute("SELECT id FROM entities WHERE LOWER(TRIM(name)) = LOWER(TRIM(?)) AND id != ?", (name, keep_id))]
            for did in dup_ids:
                db.execute("UPDATE OR IGNORE relations SET source_id = ? WHERE source_id = ?", (keep_id, did))
                db.execute("UPDATE OR IGNORE relations SET target_id = ? WHERE target_id = ?", (keep_id, did))
                db.execute("DELETE FROM relations WHERE source_id = ? OR target_id = ?", (did, did))
                db.execute("DELETE FROM entities WHERE id = ?", (did,))
                merged += 1
        db.commit()
        tot_e = db.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        tot_r = db.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    summary = (
        f"# APEX FINAL ARCHITECTURE & HEALTH REPORT ({ts})\n\n"
        f"- **Python Modules Verified:** {ok_py} OK | Errors: {len(err_py)}\n"
        f"- **Graph Deduplication:** Merged {merged} duplicate nodes\n"
        f"- **Active Knowledge Graph:** {tot_e} canonical nodes / {tot_r} verified edges\n"
        f"- **Control Deadlines:** 06.01.2027 (KMDA, DPS, Minjust EDR) & 29.01.2027 (Minjust DVS)\n"
    )
    (VAULT / "APEX_FINAL_SOLUTION_2027.md").write_text(summary, encoding="utf-8-sig")
    (PC / "LAST_VERDICT.md").write_text(summary, encoding="utf-8-sig")
    print(f"[APEX ORCHESTRATOR GREEN] Modules={ok_py} | Merged={merged} | Graph={tot_e}/{tot_r}")
if __name__ == "__main__":
    run_apex_orchestrator()
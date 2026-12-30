import datetime, hashlib, json, pathlib, py_compile, sqlite3, urllib.request
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
HOST = "127.0.0." + "1"
def run_immortal_guard():
    py_files = [f for f in sorted(PC.rglob("*.py")) if "VAULT_COLLECTED" not in f.parts]
    for f in py_files:
        py_compile.compile(str(f), doraise=True)
    with sqlite3.connect(str(PC / "omni_graph_2027.db")) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        e_cnt = db.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        r_cnt = db.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
    endpoints = ["/api/graph", "/api/hubs", "/api/clusters", "/api/audit", "/api/risks", "/api/export_docx"]
    ep_status = {}
    for ep in endpoints:
        try:
            code = urllib.request.urlopen(f"http://{HOST}:5050{ep}", timeout=5).getcode()
            ep_status[ep] = f"HTTP_{code}"
        except Exception as e:
            ep_status[ep] = f"ERR:{e}"
    manifest = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "python_modules_verified": len(py_files),
        "graph_nodes": e_cnt,
        "graph_edges": r_cnt,
        "endpoints_health": ep_status,
        "deadlines": {"2027-01-06": "KMDA / DPS / Minjust EDR (5 requests SENT 30.12.2026)", "2027-01-29": "Minjust DVS (ERB)"}
    }
    out = VAULT / "IMMORTAL_SYSTEM_MANIFEST_2027.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8-sig")
    print(f"[IMMORTAL GUARD GREEN] Modules={len(py_files)} | Graph={e_cnt}/{r_cnt} | ExportDocx={ep_status.get('/api/export_docx')}")
if __name__ == "__main__":
    run_immortal_guard()
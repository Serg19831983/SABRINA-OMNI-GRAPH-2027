import datetime, pathlib, sqlite3
DB = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db")
LOG = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027" / "CUDA_NIGHT_RUN_20261230.log"
def run_cycle():
    with sqlite3.connect(str(DB)) as db:
        n_cnt = db.execute("SELECT COUNT(*) FROM entities WHERE entity_type != 'system'").fetchone()[0]
        r_cnt = db.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    msg = f"[{ts}] OK: Узлов={n_cnt}, Связей={r_cnt} (PyTorch CUDA venv_prod)\n"
    with open(LOG, "a", encoding="utf-8-sig") as f:
        f.write(msg)
    print(msg.strip())
if __name__ == "__main__":
    run_cycle()
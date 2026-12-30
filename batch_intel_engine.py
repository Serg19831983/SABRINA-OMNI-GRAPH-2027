import pathlib, sqlite3
DB = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db")
def get_top_entities():
    with sqlite3.connect(str(DB)) as db:
        rows = db.execute("SELECT name, COUNT(*) AS cnt FROM entities WHERE entity_type != 'system' GROUP BY name ORDER BY cnt DESC LIMIT 10").fetchall()
    return [(nm, cnt) for nm, cnt in rows if len(nm) >= 2]
if __name__ == "__main__":
    print("[OK] batch_intel_engine:", get_top_entities())
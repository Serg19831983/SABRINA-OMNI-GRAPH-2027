import pathlib, re, sqlite3
DB = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db")
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
PATTERNS = {
    "edrpou": re.compile(r"(?:ЄДРПОУ|ЕГРПОУ|код)\s*[:№#]?\s*(\d{8})\b", re.I),
    "cadastre": re.compile(r"\b(\d{10}:\d{2}:\d{3}:\d{4})\b"),
    "vp_case": re.compile(r"\bВП\s*[№#]?\s*(\d{7,9})\b", re.I),
    "court_case": re.compile(r"\b(\d{3}/\d{3,6}/\d{2}(?:-[а-яіїєґ]+)?)\b", re.I),
    "email": re.compile(r"\b([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b"),
    "phone": re.compile(r"(\+?380\d{9})\b"),
}
def run_magnet():
    with sqlite3.connect(str(DB)) as db:
        e_cols = [r[1] for r in db.execute("PRAGMA table_info(entities)")]
        desc_col = next((c for c in ("description", "details", "info", "notes", "meta", "summary") if c in e_cols), None)
        def add_ent(name, etype, desc):
            row = db.execute("SELECT id FROM entities WHERE name=?", (name,)).fetchone()
            if row:
                return row[0], False
            if desc_col:
                cur = db.execute(f"INSERT INTO entities(name, entity_type, {desc_col}) VALUES(?,?,?)", (name, etype, desc))
            else:
                cur = db.execute("INSERT INTO entities(name, entity_type) VALUES(?,?)", (name, etype))
            return cur.lastrowid, True
        added_e, added_r = 0, 0
        files = [f for f in VAULT.rglob("*") if f.is_file() and f.suffix.lower() in (".md", ".txt", ".json", ".html", ".csv")]
        for f in files:
            if f.name.startswith("ALAMA_INTERACTIVE_ATLAS"):
                continue
            txt = f.read_text(encoding="utf-8-sig", errors="ignore")
            doc_id, is_new_doc = add_ent(f"Док: {f.name}", "document", f"Файл сейфа: {f.parent.name}/{f.name}")
            if is_new_doc:
                added_e += 1
            for kind, rx in PATTERNS.items():
                for val in set(rx.findall(txt)):
                    label_map = {
                        "edrpou": (f"ЄДРПОУ {val}", "company"),
                        "cadastre": (f"Кадастр {val}", "doc"),
                        "vp_case": (f"ВП № {val}", "doc"),
                        "court_case": (f"Справа № {val}", "doc"),
                        "email": (val.lower(), "contact"),
                        "phone": (val if val.startswith("+") else "+" + val, "contact"),
                    }
                    ename, etype = label_map[kind]
                    eid, is_new = add_ent(ename, etype, f"Витягнуто магнітом ({kind}) з {f.name}")
                    if is_new:
                        added_e += 1
                    cur = db.execute(
                        "INSERT OR IGNORE INTO relations(source_id, target_id, label, source_ref) VALUES(?,?,?,?)",
                        (doc_id, eid, f"MAGNET_{kind.upper()}", "omni_magnet_2027")
                    )
                    if cur.rowcount:
                        added_r += 1
        db.commit()
        tot_e = db.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        tot_r = db.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
        print(f"[MAGNET OK] Сканировано файлов: {len(files)} | Новых узлов: +{added_e} | Новых связей: +{added_r} | Итого в БД: {tot_e}/{tot_r}")
if __name__ == "__main__":
    run_magnet()
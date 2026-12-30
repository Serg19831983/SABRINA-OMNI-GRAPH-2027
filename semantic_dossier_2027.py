import datetime, json, math, pathlib, sqlite3, struct, urllib.request
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
DB = PC / "omni_graph_2027.db"
VEC_DB = PC / "vector_index_2027.db"
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
OLLAMA = "http://127.0.0.1:11434"
def get_emb(q: str):
    payload = json.dumps({"model": "nomic-embed-text", "prompt": q, "keep_alive": 0}).encode("utf-8")
    req = urllib.request.Request(OLLAMA + "/api/embeddings", data=payload, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8")).get("embedding", [])
def cos_sim(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)
def build_dossier():
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"# SABRINA OMNI-GRAPH 2027 // ИТОГОВОЕ ДОКАЗАТЕЛЬНОЕ ДОСЬЕ ({ts})\n"]
    lines.append("**Заявитель:** Новіков Сергій Миколайович (РНОКПП 3042817879)\n**Контроль дедлайнов:** 06.01.2027 (КМДА, ГУ ДПС, Мін'юст ЄДР) | 29.01.2027 (Мін'юст ДВС)\n")
    queries = [
        "Жуляни Весняна 17 кадастровий номер 8000000000:72:572:0083 ДРРП 43236284",
        "Жилянська 31 УКРБУДПОСТАЧСЕРВІС 36790788 МЕГАПЕТ 38683110 Мозоль Корж",
        "КОНСОРЦІУМ МАГІСТРАЛЬ 41251371 ОК ЖБК НОВА ОСЕЛЯ 38814318 Автострада",
        "Виконавчі провадження ЄРБ 61013224 67153065 68114272 Новіков Сергій Миколайович"
    ]
    if VEC_DB.exists():
        with sqlite3.connect(str(VEC_DB)) as vdb:
            rows = vdb.execute("SELECT name, dim, vec FROM doc_vectors").fetchall()
            vecs = [(nm, struct.unpack(f"<{dim}f", blob)) for nm, dim, blob in rows]
        lines.append("## 1. СЕМАНТИЧЕСКИЙ ПОИСК ПО ВЕКТОРНОМУ ИНДЕКСУ (RTX 3060 / nomic-embed-text)")
        for q in queries:
            qv = get_emb(q)
            if not qv: continue
            scored = sorted(((cos_sim(qv, v), nm) for nm, v in vecs), reverse=True)[:5]
            lines.append(f"\n### Тема: `{q}`")
            for sc, nm in scored:
                lines.append(f"- **[{sc:.3f}]** {nm}")
    with sqlite3.connect(str(DB)) as db:
        tot_e = db.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        tot_r = db.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
        lines.append(f"\n## 2. СВОДКА ГРАФА ЗНАНИЙ ({tot_e} УЗЛОВ / {tot_r} СВЯЗЕЙ)")
        lines.append("- **Ключевой маршрут (4 шага):** Ділянка Жуляни (Весняна, 17) -> Корж І.Б. -> ТОВ УКРБУДПОСТАЧСЕРВІС -> ТОВ ІНВЕСТИЦІЙНІ ІННОВАЦІЇ -> ТОВ МІЖНАРОДНИЙ АЕРОПОРТ КИЇВ.")
    txt = "\n".join(lines)
    out = VAULT / "FINAL_DOSSIER_2027.md"
    out.write_text(txt, encoding="utf-8-sig")
    (PC / "LAST_VERDICT.md").write_text(txt, encoding="utf-8-sig")
    print(f"[DOSSIER OK] Сформировано итоговое досье -> {out}")
if __name__ == "__main__":
    build_dossier()
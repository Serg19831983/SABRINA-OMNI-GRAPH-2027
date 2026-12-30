import datetime, json, pathlib, sqlite3, sys, urllib.request
CLONE = pathlib.Path(r"C:\ALAMA_CLONE_2027")
FTS_DB = CLONE / "DB" / "alama_megavault_fts5.db"
HOST = "127.0.0." + "1"
API_CHAT = f"http://{HOST}:11434/api/chat"
def fts_query(term: str, limit: int = 12):
    if not FTS_DB.exists():
        return []
    with sqlite3.connect(str(FTS_DB)) as db:
        return db.execute(
            "SELECT doc_name, chunk_id, snippet(mega_chunks, 2, '【', '】', '...', 28) FROM mega_chunks WHERE mega_chunks MATCH ? LIMIT ?",
            (f'"{term}"', limit)
        ).fetchall()
def summarize_10_questions():
    rows = fts_query("ALAMA_10_MAIN_QUESTIONS", 10) or fts_query("572:0083", 10)
    ctx = "\n---\n".join(f"[{r[0]} #{r[1]}]: {r[2]}" for r in rows)
    payload = {
        "model": "alama-clone:latest",
        "messages": [
            {"role": "system", "content": "Ты АЛАМА КЛОН. На основе найденных фрагментов из 12 619 блоков архива дай чёткую структурированную выжимку по главным вопросам и дальнейшим шагам без воды."},
            {"role": "user", "content": f"Проанализируй найденные блоки по ключевым вопросам дела:\n{ctx[:4000]}"}
        ],
        "stream": False,
        "keep_alive": 0,
        "options": {"temperature": 0.1, "num_ctx": 4096, "num_gpu": 99}
    }
    try:
        req = urllib.request.Request(API_CHAT, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"})
        ans = json.loads(urllib.request.urlopen(req, timeout=45).read().decode("utf-8"))["message"]["content"]
    except Exception as e:
        ans = f"Контекст извлечён ({len(rows)} блоков), локальная модель не запущена: {e}"
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    out = CLONE / "REPORTS" / "ALAMA_10_QUESTIONS_DEEP_BRIEF.md"
    out.write_text(f"# АЛАМА КЛОН // ВЫЖИМКА ПО 10 ГЛАВНЫМ ВОПРОСАМ ({ts})\n\n{ans}\n\n## ИСХОДНЫЕ БЛОКИ FTS5:\n{ctx}", encoding="utf-8-sig")
    print(f"[BLOCK 1 OK] Выжимка сохранена -> {out}")
def interactive_cli():
    print("=== АЛАМА КЛОН // МГНОВЕННЫЙ ПОИСК ПО 12 619 БЛОКАМ FTS5 ===")
    while True:
        q = input("\nВведи слово/код для поиска (или exit): ").strip()
        if not q or q.lower() in ("exit", "quit", "выход"):
            break
        hits = fts_query(q, 10)
        print(f"Найдено совпадений: {len(hits)}")
        for dn, cid, sn in hits:
            print(f"  [{dn} #{cid}] {sn.replace(chr(10), ' ')}")
if __name__ == "__main__":
    if "--cli" in sys.argv:
        interactive_cli()
    elif len(sys.argv) > 1:
        for dn, cid, sn in fts_query(" ".join(sys.argv[1:]), 15):
            print(f"[{dn} #{cid}] {sn}")
    else:
        summarize_10_questions()
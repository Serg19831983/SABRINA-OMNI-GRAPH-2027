import base64, json, pathlib, re, sqlite3, sys, urllib.request
DB = r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db"
OLLAMA = "http://127.0.0." + "1:11434/api/generate"
DEFAULT_IN = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\NEW_CASE_INPUT.txt")
target = pathlib.Path(sys.argv[1]) if len(sys.argv) in range(2, 10) else DEFAULT_IN
if not target.exists():
    DEFAULT_IN.write_text("Вставьте текст документа или передайте путь к PDF/PNG/JPG аргументом скрипта.", encoding="utf-8")
    print(f"[INFO] Создан {DEFAULT_IN}. Заполните его или укажите путь к файлу.")
    raise SystemExit(0)
ext = target.suffix.lower()
extracted_text = ""
if ext in (".png", ".jpg", ".jpeg", ".webp"):
    b64 = base64.b64encode(target.read_bytes()).decode("ascii")
    payload = {
        "model": "qwen2.5vl:7b",
        "prompt": "Извлеки весь текст, ФИО, названия компаний, коды ЄДРПОУ/РНОКПП, кадастровые номера, VIN и даты со скриншота.",
        "images": [b64],
        "stream": False,
        "keep_alive": 0,
        "options": {"num_ctx": 4096, "temperature": 0.1}
    }
    req = urllib.request.Request(OLLAMA, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    extracted_text = json.loads(urllib.request.urlopen(req, timeout=180).read().decode("utf-8")).get("response", "")
elif ext == ".pdf":
    try:
        import pypdf
        reader = pypdf.PdfReader(str(target))
        extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        extracted_text = target.read_bytes().decode("utf-8", errors="ignore")
else:
    extracted_text = target.read_text(encoding="utf-8", errors="ignore")
extracted_text = extracted_text.strip()
if len(extracted_text) in range(0, 20):
    print("[WARN] Недостаточно текста для разбора.")
    raise SystemExit(0)
p = f'Верни строго JSON {{"entities":[{{"name":"","type":"company|person|asset|legal","code":""}}],"relations":[{{"source":"","target":"","label":""}}]}} из текста:\n{extracted_text[:4500]}'
req2 = urllib.request.Request(OLLAMA, data=json.dumps({"model": "gemma4-gpu:latest", "prompt": p, "format": "json", "stream": False, "keep_alive": 0, "options": {"num_ctx": 4096, "temperature": 0.1}}, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"})
data = json.loads(json.loads(urllib.request.urlopen(req2, timeout=180).read().decode("utf-8")).get("response", "{}"))
norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'[«»"\'""`]', '', str(s or ''))).strip()
c = sqlite3.connect(DB)
def add(n, t="company", cd=""):
    n = norm(n)
    if not n: return None
    r = c.execute("SELECT id FROM entities WHERE lower(name)=?", (n.lower(),)).fetchone()
    if r: return r[0]
    c.execute("INSERT INTO entities (name,entity_type,code,source) VALUES (?,?,?,?)", (n, t, norm(cd), "mm_ingest"))
    return c.lastrowid
ae = sum(1 for e in data.get("entities", []) if add(e.get("name"), e.get("type", "company"), e.get("code", "")))
ar = sum(c.execute("INSERT OR IGNORE INTO relations (source_id,target_id,label,source_ref) VALUES (?,?,?,?)", (s, t, norm(r.get("label")), "mm_ingest")).rowcount for r in data.get("relations", []) if (s := add(r.get("source"))) and (t := add(r.get("target"))) and s != t and norm(r.get("label")))
c.execute("DELETE FROM entities_fts")
c.execute("INSERT INTO entities_fts (entity_id,search_blob) SELECT id, name||' '||COALESCE(code,'') FROM entities")
c.commit()
c.close()
print(f"[ALL GREEN] Мультимодальный разбор завершён! Сущностей: {ae} | Новых связей: {ar}")
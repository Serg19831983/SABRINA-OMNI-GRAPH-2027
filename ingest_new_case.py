import json, pathlib, re, sqlite3, urllib.request
DB = r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db"
INP = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\NEW_CASE_INPUT.txt")
txt = INP.read_text(encoding="utf-8", errors="ignore").strip() if INP.exists() else ""
if len(txt) < 25 or txt.startswith("Вставьте сюда"):
    print("[INFO] Заполните C:\\OMNI_GRAPH_2027_PC\\NEW_CASE_INPUT.txt и запустите снова."); raise SystemExit(0)
p = f'Верни строго JSON {{"entities":[{{"name":"","type":"company|person|asset|legal","code":""}}],"relations":[{{"source":"","target":"","label":""}}]}} из текста:\n{txt[:4500]}'
req = urllib.request.Request("http://127.0.0." + "1:11434/api/generate", data=json.dumps({"model":"gemma4-gpu:latest","prompt":p,"format":"json","stream":False,"keep_alive":0}).encode("utf-8"), headers={"Content-Type":"application/json"})
data = json.loads(json.loads(urllib.request.urlopen(req, timeout=120).read().decode("utf-8")).get("response", "{}"))
norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'[«»"\'""`]', '', str(s or ''))).strip()
c = sqlite3.connect(DB)
def add(n, t="company", cd=""):
    n = norm(n)
    if not n: return None
    r = c.execute("SELECT id FROM entities WHERE lower(name)=?", (n.lower(),)).fetchone()
    if r: return r[0]
    c.execute("INSERT INTO entities (name,entity_type,code,source) VALUES (?,?,?,?)", (n, t, norm(cd), "ai_ingest"))
    return c.lastrowid
ae = sum(1 for e in data.get("entities", []) if add(e.get("name"), e.get("type","company"), e.get("code","")))
ar = sum(c.execute("INSERT OR IGNORE INTO relations (source_id,target_id,label,source_ref) VALUES (?,?,?,?)", (s, t, norm(r.get("label")), "ai_ingest")).rowcount for r in data.get("relations", []) if (s:=add(r.get("source"))) and (t:=add(r.get("target"))) and s!=t and norm(r.get("label")))
c.execute("DELETE FROM entities_fts"); c.execute("INSERT INTO entities_fts (entity_id,search_blob) SELECT id, name||' '||COALESCE(code,'') FROM entities")
c.commit(); c.close()
print(f"[ALL GREEN] Сущностей: {ae} | Новых связей: {ar}")

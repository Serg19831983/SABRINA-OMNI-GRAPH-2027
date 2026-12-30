#!/usr/bin/env python3
import json, pathlib, re, shutil, sqlite3, urllib.request
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
DB = PC / "omni_graph_2027.db"
INBOX, DONE = PC / "INBOX", PC / "PROCESSED"
OLLAMA = "http://127.0.0." + "1:11434"
def extract_ai(text):
    prompt = 'Extract all persons, companies (with EDRPOU), land/vehicles, and relations into strict JSON {"nodes":[{"name":"","type":"person|company|vehicle|doc","code":""}],"edges":[{"src":"","dst":"","label":""}]}:\n' + text[:6000]
    req = urllib.request.Request(OLLAMA + "/api/generate", data=json.dumps({"model": "sabrina-2027:latest", "prompt": prompt, "format": "json", "stream": False, "keep_alive": "2m", "options": {"temperature": 0.1}}, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
    res = json.loads(urllib.request.urlopen(req, timeout=90).read().decode("utf-8", errors="ignore"))
    return json.loads(res.get("response", "{}"))
def run_batch():
    files = [f for f in INBOX.iterdir() if f.is_file() and f.suffix.lower() in (".txt", ".md", ".csv", ".json")]
    with sqlite3.connect(str(DB)) as db:
        for f in files:
            raw = f.read_text(encoding="utf-8", errors="ignore")
            data = extract_ai(raw)
            id_map = dict()
            for n in data.get("nodes", list()):
                nm = str(n.get("name", "")).strip()
                if len(nm) = 2 ORDER BY cnt DESC LIMIT 10").fetchall()
        db.commit()
    print(json.dumps({"processed_files": len(files), "key_hubs": cross}, ensure_ascii=False))
if __name__ == "__main__":
    run_batch()
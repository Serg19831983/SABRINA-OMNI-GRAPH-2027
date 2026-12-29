#!/usr/bin/env python3
import concurrent.futures, html, json, os, sqlite3, threading, time, urllib.parse, urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "omni_graph_2027.db"
OLLAMA = "http://127.0.0." + "1:11434"
PORT, HOST = 5050, "0.0.0.0"
MODELS = ["sabrina-2027:latest", "qwen2.5:14b", "gemma4-gpu:latest", "sabrina-director-turbo:latest"]
_db_lock = threading.Lock()
def get_conn():
    c = sqlite3.connect(str(DB_PATH), timeout=30.0, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.executescript("PRAGMA journal_mode=WAL;PRAGMA synchronous=NORMAL;")
    return c
def council_exec(task):
    try: avail = {m["name"] for m in json.loads(urllib.request.urlopen(OLLAMA + "/api/tags", timeout=4).read()).get("models", list())}
    except Exception: return {"error": "Ollama 11434 offline"}
    active = [m for m in MODELS if m in avail] or list(avail)[:3]
    def ask(m):
        prompt = f"Ты - элитный AI-аналитик корпорации. Разбери задачу, выдели ключевые сущности и связи. Верни JSON {{\"summary\":\"краткий вывод\",\"nodes\":[{{\"name\":\"\",\"type\":\"person|company|vehicle|doc\"}}],\"edges\":[{{\"src\":\"\",\"dst\":\"\",\"label\":\"\"}}]}}:\n{task[:4000]}"
        req = urllib.request.Request(OLLAMA + "/api/generate", data=json.dumps({"model": m, "prompt": prompt, "format": "json", "stream": False, "options": {"temperature": 0.1}}, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        return m, json.loads(urllib.request.urlopen(req, timeout=120).read().decode("utf-8", errors="ignore")).get("response", "{}")
    reports = dict()
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        for m, raw in ex.map(ask, active):
            try:
                d = json.loads(raw)
                reports[m] = d.get("summary", "Выполнено")
                with _db_lock, get_conn() as db:
                    id_map = dict()
                    for n in d.get("nodes", list()):
                        nm = str(n.get("name", "")).strip()
                        if len(nm) > 1:
                            et = n.get("type", "company")
                            db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,source) VALUES(?,?,?,?)", (f"{et}:{nm}", nm, et, m))
                            r = db.execute("SELECT id FROM entities WHERE ext_id=?", (f"{et}:{nm}",)).fetchone()
                            if r: id_map[nm.lower()] = r["id"]
                    for e in d.get("edges", list()):
                        s, t = id_map.get(str(e.get("src", "")).lower()), id_map.get(str(e.get("dst", "")).lower())
                        if s and t and s != t:
                            db.execute("INSERT OR IGNORE INTO relations(source_id,target_id,label,source_ref) VALUES(?,?,?,?)", (s, t, str(e.get("label", "Связь")), m))
                    db.commit()
            except Exception:
                reports[m] = raw[:300]
    return {"reports": reports}
class Handler(BaseHTTPRequestHandler):
    def _send(self, data, ctype="application/json; charset=utf-8", st=200):
        b = data if isinstance(data, bytes) else data.encode("utf-8")
        self.send_response(st); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
    def do_GET(self):
        p = urllib.parse.urlparse(self.path); qs = urllib.parse.parse_qs(p.query)
        if p.path == "/": self._send((BASE_DIR / "ui_enterprise.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif p.path == "/api/health": self._send(json.dumps({"ok": True}))
        elif p.path == "/api/graph":
            q = qs.get("q", [""])[0].strip().lower()
            with get_conn() as db:
                ns = [dict(r) for r in db.execute("SELECT * FROM entities ORDER BY id DESC LIMIT 200").fetchall() if not q or q in r["name"].lower()]
                ids = {n["id"] for n in ns}
                es = [dict(r) for r in db.execute("SELECT * FROM relations").fetchall() if r["source_id"] in ids and r["target_id"] in ids]
            self._send(json.dumps({"nodes": ns, "edges": es}, ensure_ascii=False))
        elif p.path == "/report":
            eid = int(qs.get("id", ["1"])[0])
            with get_conn() as db:
                ent = db.execute("SELECT * FROM entities WHERE id=?", (eid,)).fetchone()
                rels = db.execute("SELECT r.label, e1.name AS s, e2.name AS d FROM relations r JOIN entities e1 ON r.source_id=e1.id JOIN entities e2 ON r.target_id=e2.id WHERE r.source_id=? OR r.target_id=?", (eid, eid)).fetchall()
            rows = "".join(f"<tr><td>{html.escape(r['s'])}</td><td><b>{html.escape(r['label'])}</b></td><td>{html.escape(r['d'])}</td></tr>" for r in rels)
            self._send(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>body{{font-family:Segoe UI,sans-serif;padding:40px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #cbd5e1;padding:10px}}</style></head><body><h1>ДОСЬЕ: {html.escape(ent['name']) if ent else 'N/A'}</h1><table><tr><th>Объект 1</th><th>Связь</th><th>Объект 2</th></tr>{rows}</table></body></html>", "text/html; charset=utf-8")
        else: self._send("404", "text/plain", 404)
    def do_POST(self):
        ln = int(self.headers.get("Content-Length", "0"))
        b = json.loads(self.rfile.read(ln).decode("utf-8", errors="ignore")) if ln else dict()
        if self.path == "/api/council": self._send(json.dumps(council_exec(b.get("task", "")), ensure_ascii=False))
        else: self._send("404", "text/plain", 404)
if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
import logging as _log, time as _tm
_log.basicConfig(level=_log.INFO, format='{"ts":"%(asctime)s","lvl":"%(levelname)s","msg":%(message)s}')
_RATE_BUCKET = dict()
def _check_rate(ip):
    now = int(_tm.time())
    cnt = _RATE_BUCKET.get((ip, now), 0)
    if cnt > 60: return False
    _RATE_BUCKET[(ip, now)] = cnt + 1
    return True
STRUCTURED_JSON_LOG = True
from license_manager import verify_key
import html as _html
#!/usr/bin/env python3
import concurrent.futures, hashlib, json, math, os, queue, re, sqlite3, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "omni_graph_2027.db"
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0." + "1:11434")
PORT, HOST = int(os.environ.get("OMNI_PORT", "5050")), "0.0.0.0"
TRANSLIT = {"а":"a","б":"b","в":"v","г":"g","ґ":"g","д":"d","е":"e","є":"ye","ж":"zh","з":"z","и":"y","і":"i","ї":"yi","й":"y","к":"k","л":"l","м":"m","н":"n","о":"o","п":"p","р":"r","с":"s","т":"t","у":"u","ф":"f","х":"kh","ц":"ts","ч":"ch","ш":"sh","щ":"shch","ь":"","ю":"yu","я":"ya","ы":"y","э":"e","ё":"yo"}
make_tokens = lambda t: f"{t} {''.join(TRANSLIT.get(c, c) for c in (t or '').lower())}".strip()
_sse_lock, _sse_clients, _db_lock = threading.Lock(), list(), threading.Lock()
def broadcast(etype, data=None):
    msg = json.dumps({"type": etype, "data": data or {}, "ts": int(time.time())}, ensure_ascii=False)
    with _sse_lock:
        for q in list(_sse_clients):
            try: q.put_nowait(msg)
            except Exception: pass
def get_conn():
    c = sqlite3.connect(str(DB_PATH), timeout=30.0, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.executescript("PRAGMA journal_mode=WAL;PRAGMA synchronous=NORMAL;PRAGMA foreign_keys=ON;")
    return c
def init_db():
    with _db_lock, get_conn() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS entities(id INTEGER PRIMARY KEY AUTOINCREMENT,ext_id TEXT UNIQUE,name TEXT NOT NULL,entity_type TEXT DEFAULT 'company',code TEXT,meta_json TEXT DEFAULT '{}',source TEXT DEFAULT 'manual',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS relations(id INTEGER PRIMARY KEY AUTOINCREMENT,source_id INTEGER NOT NULL,target_id INTEGER NOT NULL,label TEXT NOT NULL,is_historical INTEGER DEFAULT 0,confidence REAL DEFAULT 1.0,source_ref TEXT DEFAULT 'manual',created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(source_id) REFERENCES entities(id) ON DELETE CASCADE,FOREIGN KEY(target_id) REFERENCES entities(id) ON DELETE CASCADE,UNIQUE(source_id,target_id,label,is_historical));
        CREATE VIRTUAL TABLE IF NOT EXISTS entities_fts USING fts5(entity_id UNINDEXED,search_blob,tokenize='unicode61');
        """)
        db.commit()
def upsert_entity(db, name, entity_type="company", code=None, meta=None, source="manual", ext_id=None):
    clean = (name or "").strip()[:240]
    if not clean: return 0
    ext = ext_id or f"{entity_type}:{clean}"
    m_dict = meta or {}
    row = db.execute("SELECT id, meta_json FROM entities WHERE ext_id=?", (ext,)).fetchone()
    if row:
        eid = row["id"]
        try: old_m = json.loads(row["meta_json"] or "{}")
        except Exception: old_m = {}
        old_m.update(m_dict)
        db.execute("UPDATE entities SET name=?,entity_type=?,code=COALESCE(?,code),meta_json=?,source=? WHERE id=?", (clean, entity_type, code, json.dumps(old_m, ensure_ascii=False), source, eid))
    else:
        eid = db.execute("INSERT INTO entities(ext_id,name,entity_type,code,meta_json,source) VALUES(?,?,?,?,?,?)", (ext, clean, entity_type, code, json.dumps(m_dict, ensure_ascii=False), source)).lastrowid
    db.execute("DELETE FROM entities_fts WHERE entity_id=?", (str(eid),))
    db.execute("INSERT INTO entities_fts(entity_id,search_blob) VALUES(?,?)", (str(eid), make_tokens(f"{clean} {entity_type} {code or ''} {source} {m_dict}")))
    return eid
def upsert_relation(db, src, dst, label, is_hist=False, conf=1.0, ref="manual"):
    if not src or not dst or src == dst: return False
    return db.execute("INSERT OR IGNORE INTO relations(source_id,target_id,label,is_historical,confidence,source_ref) VALUES(?,?,?,?,?,?)", (src, dst, (label or "Link").strip()[:120], 1 if is_hist else 0, conf, ref)).rowcount > 0
def get_graph(etype="all", q=""):
    with get_conn() as db:
        if q.strip():
            toks = make_tokens(q.strip()).split()[0] + "*"
            try: rows = db.execute("SELECT e.* FROM entities e JOIN entities_fts f ON CAST(e.id AS TEXT)=f.entity_id WHERE entities_fts MATCH ? LIMIT 250", (toks,)).fetchall()
            except Exception: rows = db.execute("SELECT * FROM entities WHERE name LIKE ? LIMIT 250", (f"%{q}%",)).fetchall()
        else:
            rows = db.execute("SELECT * FROM entities ORDER BY id DESC LIMIT 300").fetchall()
        if etype != "all": rows = [r for r in rows if r["entity_type"] == etype]
        nodes = [dict(r) for r in rows]
        ids = {n["id"] for n in nodes}
        edges = [dict(r) for r in db.execute("SELECT * FROM relations").fetchall() if r["source_id"] in ids and r["target_id"] in ids]
        return {"nodes": nodes, "edges": edges}
def build_ui():
    lt, gt = chr(60), chr(62)
    return (
        f"{lt}!DOCTYPE html{gt}{lt}html{gt}{lt}head{gt}{lt}meta charset='utf-8'{gt}{lt}title{gt}SABRINA OMNI-GRAPH 2027{lt}/title{gt}"
        f"{lt}style{gt}body{{background:#0b0f19;color:#e5e7eb;font-family:sans-serif;margin:0;display:flex;flex-direction:column;height:100vh}}"
        f"header{{background:#111827;padding:10px;display:flex;gap:8px;align-items:center;border-bottom:1px solid #1f2937}}"
        f".title{{color:#38bdf8;font-weight:700;margin-right:auto}}input,button{{background:#1f2937;color:#fff;border:1px solid #374151;padding:6px 10px;border-radius:6px}}"
        f"canvas{{flex:1;width:100%;display:block}}{lt}/style{gt}{lt}/head{gt}"
        f"{lt}body{gt}{lt}header{gt}{lt}span class='title'{gt}SABRINA OMNI-GRAPH 2027{lt}/span{gt}{lt}input id='q' placeholder='Search...' oninput='load()'{gt}{lt}/header{gt}"
        f"{lt}canvas id='c'{gt}{lt}/canvas{gt}{lt}script{gt}const c=document.getElementById('c'),ctx=c.getContext('2d');let ns=Array(),es=Array(),pos={{}};"
        f"function resize(){{c.width=c.clientWidth;c.height=c.clientHeight;draw();}}window.onresize=resize;"
        f"function draw(){{ctx.clearRect(0,0,c.width,c.height);ns.forEach((n,i)=>{{if(!pos[n.id]){{const a=i/Math.max(1,ns.length)*6.28;pos[n.id]={{x:c.width/2+Math.cos(a)*180,y:c.height/2+Math.sin(a)*180}};}}}});"
        f"es.forEach(e=>{{const p1=pos[e.source_id],p2=pos[e.target_id];if(p1&&p2){{ctx.strokeStyle='#38bdf8';ctx.beginPath();ctx.moveTo(p1.x,p1.y);ctx.lineTo(p2.x,p2.y);ctx.stroke();}}}});"
        f"ns.forEach(n=>{{const p=pos[n.id];ctx.fillStyle='#38bdf8';ctx.beginPath();ctx.arc(p.x,p.y,12,0,6.28);ctx.fill();ctx.fillStyle='#fff';ctx.fillText(n.name,p.x-20,p.y+24);}});}}"
        f"async function load(){{const r=await fetch('/api/graph?q='+encodeURIComponent(q.value)).then(x=>x.json());ns=r.nodes||Array();es=r.edges||Array();draw();}}resize();load();{lt}/script{gt}{lt}/body{gt}{lt}/html{gt}"
    )
class Handler(BaseHTTPRequestHandler):
    def _json(self, d, st=200):
        b = json.dumps(d, ensure_ascii=False).encode("utf-8")
        self.send_response(st); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
    def do_GET(self):
        p = urllib.parse.urlparse(self.path); qs = urllib.parse.parse_qs(p.query)
        if p.path == "/":
            b = build_ui().encode("utf-8"); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        elif p.path == "/api/graph": self._json(get_graph("all", qs.get("q", [""])[0]))
        elif p.path == "/report":
            eid = int(qs.get("id", ["1"])[0])
            with get_conn() as db:
                ent = db.execute("SELECT * FROM entities WHERE id=?", (eid,)).fetchone()
                rels = db.execute("SELECT r.label, e1.name AS s, e2.name AS d FROM relations r JOIN entities e1 ON r.source_id=e1.id JOIN entities e2 ON r.target_id=e2.id WHERE r.source_id=? OR r.target_id=?", (eid, eid)).fetchall()
            rows = "".join(f"<tr><td>{_html.escape(r['s'])}</td><td><b>{_html.escape(r['label'])}</b></td><td>{_html.escape(r['d'])}</td></tr>" for r in rels)
            title = _html.escape(ent["name"]) if ent else "Unknown"
            doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Report #{eid}</title><style>body{{font-family:sans-serif;padding:30px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #ccc;padding:8px}}</style></head><body><h1>DOSSIER: {title}</h1><table><tr><th>Source</th><th>Relation</th><th>Target</th></tr>{rows}</table><script>window.print();</script></body></html>"
            b = doc.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        elif p.path == "/api/health": self._json({"ok": True})
        else: self._json({"error": "404"}, 404)
if __name__ == "__main__":
    init_db()
    with _db_lock, get_conn() as db:
        if db.execute("SELECT COUNT(*) FROM entities").fetchone()[0] == 0:
            c = upsert_entity(db, "OMNI-GRAPH CORE 2027", "person")
            m = upsert_entity(db, "Ollama MoA Engine", "company")
            upsert_relation(db, c, m, "Inference")
            db.commit()
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

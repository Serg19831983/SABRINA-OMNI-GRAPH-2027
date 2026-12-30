from cuda_vec_engine import gpu_cosine_scores
import socket
socket.setdefaulttimeout(60)
import base64 as _b64, zlib as _zl
import csv as _csv, io as _io
import os
import re
import shutil as _sh, time as _tm
import collections as _col
import subprocess as _sp, sys as _sys
#!/usr/bin/env python3
import concurrent.futures, html, json, os, sqlite3, threading, time, urllib.parse, urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
DEMO_MODE = False
DB_PATH = BASE_DIR / "omni_graph_2027.db"
OLLAMA = "http://127.0.0." + "1:11434"
PORT, HOST = 5050, "0.0.0.0"
MODELS = ["gemma4-gpu:latest", "sabrina-2027:latest"]
_db_lock = threading.Lock()
import hashlib as _hs, math as _mt
def _get_vec(t):
    for ep, key_in, key_out in (("/api/embed", "input", "embeddings"), ("/api/embeddings", "prompt", "embedding")):
        try:
            req = urllib.request.Request(OLLAMA + ep, data=json.dumps({"model": "nomic-embed-text:latest", key_in: t[:1500]}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            res = json.loads(urllib.request.urlopen(req, timeout=180).read())
            val = res.get(key_out)
            if isinstance(val, list) and val:
                return val[0] if isinstance(val[0], list) else val
        except Exception:
            pass
    return list()
def _vec_search(q, top_k=20):
    qv = _get_vec(q)
    if not qv: return list()
    qn = _mt.sqrt(sum(x*x for x in qv)) or 1.0
    scored = list()
    with get_conn() as db:
        db.execute("CREATE TABLE IF NOT EXISTS entity_vectors(entity_id INTEGER PRIMARY KEY, sha256 TEXT, vec_json TEXT)")
        for r in db.execute("SELECT id, name, entity_type, source FROM entities").fetchall():
            row_v = db.execute("SELECT vec_json FROM entity_vectors WHERE entity_id=?", (r["id"],)).fetchone()
            v = json.loads(row_v["vec_json"]) if row_v else _get_vec(f"{r['name']} {r['entity_type']}")
            if v and not row_v:
                db.execute("INSERT OR REPLACE INTO entity_vectors VALUES(?,?,?)", (r["id"], _hs.sha256(r["name"].encode()).hexdigest(), json.dumps(v)))
                db.commit()
            if len(v) == len(qv):
                sim = sum(a*b for a, b in zip(qv, v)) / (qn * (_mt.sqrt(sum(x*x for x in v)) or 1.0))
                d = dict(r); d["score"] = round(sim, 3); scored.append((sim, d))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [x[1] for x in scored[:top_k]]

def _extract_pdf_text(raw_bytes):
    out = list()
    for m in re.finditer(rb"stream[\r\n]+(.*?)[\r\n]+endstream", raw_bytes, re.S):
        try: chunk = _zl.decompress(m.group(1))
        except Exception: chunk = m.group(1)
        for t in re.findall(rb"\(([^()]{2,200})\)\s*Tj", chunk):
            out.append(t.decode("utf-8", errors="ignore"))
    return " ".join(out)[:6000]

def _rrf_search(q, all_rows):
    ql = urllib.parse.unquote(q).lower()
    txt_rank = {r["id"]: i + 1 for i, r in enumerate([r for r in all_rows if ql in r["name"].casefold() or ql in str(r.get("code") or "").lower()])}
    vec_rows = _vec_search(q, 30)
    vec_rank = {r["id"]: i + 1 for i, r in enumerate(vec_rows)}
    scores = dict()
    for r in all_rows:
        rid = r["id"]
        sc = (1.0 / (60 + txt_rank[rid]) if rid in txt_rank else 0.0) + (1.0 / (60 + vec_rank[rid]) if rid in vec_rank else 0.0)
        if sc > 0:
            d = dict(r); d["score"] = round(sc * 100, 2); scores[rid] = (sc, d)
    out = sorted(scores.values(), key=lambda x: x[0], reverse=True)
    return [x[1] for x in out[:30]]

def _clean_entity(s):
    s = re.sub(r'["\'«»„"]', '', str(s or "")).strip()
    s = re.sub(r'^(тов|пп|прат|го|грузовик|грузовой автомобиль|порт)\s+', '', s, flags=re.I)
    s = re.sub(r'\s*\(vin:.*?\)', '', s, flags=re.I)
    return re.sub(r'\s+', ' ', s).strip()

def get_conn():
    c = sqlite3.connect(str(DB_PATH), timeout=180.0, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.executescript("PRAGMA journal_mode=WAL;PRAGMA synchronous=NORMAL;")
    return c
def council_exec(task):
    try: avail = {m["name"] for m in json.loads(urllib.request.urlopen(OLLAMA + "/api/tags", timeout=4).read()).get("models", list())}
    except Exception: return {"error": "Ollama 11434 offline"}
    active = ([m for m in MODELS if m in avail] or list(avail))[:1]
    def ask(m):
        prompt = f"Ты - элитный AI-аналитик корпорации. Разбери задачу, выдели ключевые сущности и связи. Верни JSON {{\"summary\":\"краткий вывод\",\"nodes\":[{{\"name\":\"\",\"type\":\"person|company|vehicle|doc\"}}],\"edges\":[{{\"src\":\"\",\"dst\":\"\",\"label\":\"\"}}]}}:\n{task[:4000]}"
        req = urllib.request.Request(OLLAMA + "/api/generate", data=json.dumps({"model": m, "prompt": prompt, "format": "json", "stream": False, "keep_alive": "0", "options": {"temperature": 0.1, "num_predict": 450, "num_ctx": 8192}}, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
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
                        nm = _clean_entity(n.get("name", ""))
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
        try:
            p = urllib.parse.urlparse(self.path); qs = urllib.parse.parse_qs(p.query)
            if p.path == "/":
                self._send((BASE_DIR / "ui_enterprise.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
            elif p.path == "/api/hubs":
                with get_conn() as db:
                    rows = db.execute("SELECT e.id, e.name, e.entity_type, COUNT(r.id) as deg FROM entities e JOIN relations r ON e.id=r.source_id OR e.id=r.target_id GROUP BY e.id ORDER BY deg DESC LIMIT 12").fetchall()
                self._send(json.dumps({"hubs": [dict(r) for r in rows]}, ensure_ascii=False))
            elif p.path == "/export.csv":
                with get_conn() as db:
                    rows = db.execute("SELECT e1.name, e1.code, r.label, e2.name, e2.code, r.source_ref FROM relations r JOIN entities e1 ON r.source_id=e1.id JOIN entities e2 ON r.target_id=e2.id").fetchall()
                lines = ["Source;Source_Code;Relation;Target;Target_Code;Ref"] + [f"{r[0]};{r[1] or ''};{r[2]};{r[3]};{r[4] or ''};{r[5]}" for r in rows]
                b = ("\ufeff" + "\n".join(lines)).encode("utf-8")
                self.send_response(200); self.send_header("Content-Type", "text/csv; charset=utf-8"); self.send_header("Content-Disposition", "attachment; filename=omni_graph_export.csv"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            elif p.path == "/api/path":
                a, b = qs.get("a", [""])[0].lower(), qs.get("b", [""])[0].lower()
                with get_conn() as db:
                    ns = {r["id"]: r["name"] for r in db.execute("SELECT id, name FROM entities").fetchall()}
                    adj = _col.defaultdict(list)
                    for r in db.execute("SELECT source_id, target_id, label FROM relations").fetchall():
                        adj[r["source_id"]].append((r["target_id"], r["label"]))
                        adj[r["target_id"]].append((r["source_id"], r["label"]))
                starts = [i for i, n in ns.items() if a and a in n.lower()]
                ends = {i for i, n in ns.items() if b and b in n.lower()}
                chain = list()
                ids_path = list()
                q_bfs = _col.deque([(s, [ns[s]], [s]) for s in starts])
                vis = set(starts)
                while q_bfs:
                    cur, path, pids = q_bfs.popleft()
                    if cur in ends: chain = path; ids_path = pids; break
                    for nxt, lbl in adj[cur]:
                        if nxt not in vis: vis.add(nxt); q_bfs.append((nxt, path + [f"--({lbl})-->", ns[nxt]], pids + [nxt]))
                self._send(json.dumps({"chain": " ".join(chain) if chain else "Связь не найдена", "ids": ids_path}, ensure_ascii=False))
            elif p.path == "/export.html":
                with get_conn() as db:
                    ns = [dict(r) for r in db.execute("SELECT id, name, entity_type, code FROM entities WHERE entity_type != 'system' AND name NOT LIKE '%.py' AND name NOT LIKE '%.txt' AND name != 'EMPIRE STUDIO'").fetchall()]
                    es = [dict(r) for r in db.execute("SELECT source_id, target_id, label FROM relations").fetchall()]
                tpl = (BASE_DIR / "ui_enterprise.html").read_text(encoding="utf-8")
                snap = f"<script>window.__STATIC_DATA__={json.dumps({'nodes': ns, 'edges': es}, ensure_ascii=False)};</script>"
                tpl = tpl.replace("</head>", snap + "</head>").replace("(window.__STATIC_DATA__ ? Promise.resolve(window.__STATIC_DATA__) : (window.__STATIC_DATA__ ? Promise.resolve(window.__STATIC_DATA__) : fetch('/api/graph?mode='+searchMode.value+'&q='+encodeURIComponent(q.value)).then(x=>x.json())))", "Promise.resolve(window.__STATIC_DATA__)")
                b = tpl.encode("utf-8")
                self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Disposition", "attachment; filename=omni_graph_portable.html"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            elif p.path == "/api/audit":
                with get_conn() as db:
                    dup_codes = [dict(r) for r in db.execute("SELECT code, COUNT(*) c, GROUP_CONCAT(name, ' | ') names FROM entities WHERE code IS NOT NULL AND code != '' GROUP BY code HAVING c > 1").fetchall()]
                    conflicts = [dict(r) for r in db.execute("SELECT e.name target, COUNT(DISTINCT r.source_id) owners, GROUP_CONCAT(e1.name || ' (' || r.label || ')', '; ') details FROM relations r JOIN entities e ON r.target_id=e.id JOIN entities e1 ON r.source_id=e1.id WHERE LOWER(r.label) LIKE '%керівник%' OR LOWER(r.label) LIKE '%власник%' GROUP BY r.target_id HAVING owners > 1").fetchall()]
                self._send(json.dumps({"dup_codes": dup_codes, "conflicts": conflicts}, ensure_ascii=False))
            elif p.path == "/api/clusters":
                with get_conn() as db:
                    ns = {r["id"]: r["name"] for r in db.execute("SELECT id, name FROM entities").fetchall()}
                    adj = {i: set() for i in ns}
                    for r in db.execute("SELECT source_id, target_id FROM relations").fetchall():
                        if r["source_id"] in adj and r["target_id"] in adj:
                            adj[r["source_id"]].add(r["target_id"]); adj[r["target_id"]].add(r["source_id"])
                vis, comms = set(), list()
                for i in ns:
                    if i not in vis and adj[i]:
                        comp, st = list(), [i]
                        while st:
                            cur = st.pop()
                            if cur not in vis: vis.add(cur); comp.append(cur); st.extend(adj[cur] - vis)
                        hub = max(comp, key=lambda x: len(adj[x]))
                        comms.append({"hub": ns[hub], "size": len(comp), "members": [ns[x] for x in comp[:5]]})
                comms.sort(key=lambda x: x["size"], reverse=True)
                self._send(json.dumps({"clusters": comms[:8]}, ensure_ascii=False))
            elif p.path == "/api/sysmap":
                with get_conn() as db:
                    n_cnt = db.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
                    e_cnt = db.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
                    types = dict(db.execute("SELECT entity_type, COUNT(*) FROM entities GROUP BY entity_type").fetchall())
                smap = {"nodes": {"pc": "127.0.0." + "1:5050", "phone": "127.0.0." + "1:5051", "sync": "127.0.0." + "1:5055", "auth": "127.0.0." + "1:5060", "ollama": "127.0.0." + "1:11434"}, "db": {"entities": n_cnt, "relations": e_cnt, "by_type": types}}
                self._send(json.dumps(smap, ensure_ascii=False))
            elif p.path == "/api/risks":
                with get_conn() as db:
                    flags = list()
                    for r in db.execute("SELECT id, name, code FROM entities WHERE entity_type != 'system'").fetchall():
                        nm, cd = str(r["name"]), str(r["code"] or "")
                        if any(k in (nm + cd).lower() for k in ("limited", "ltd", "кіпр", "офшор", "масової реєстрації", "аффилирован")):
                            flags.append({"id": r["id"], "name": nm, "reason": "Нерезидент / Масова адреса / Ризик"})
                    for r in db.execute("SELECT e.id, e.name, COUNT(r.id) as c FROM entities e JOIN relations r ON e.id=r.target_id WHERE r.label LIKE '%керівник%' OR r.label LIKE '%директор%' GROUP BY e.id HAVING c >= 2").fetchall():
                        flags.append({"id": r["id"], "name": r["name"], "reason": f"Зміна керівників ({r['c']} зв.)"})
                self._send(json.dumps({"risks": flags}, ensure_ascii=False))
            elif p.path == "/favicon.ico":
                self.send_response(204); self.end_headers()
            elif p.path == "/api/export_docx":
                from xml.sax.saxutils import escape
                import zipfile, io
                txt = (BASE_DIR / "LAST_VERDICT.md").read_text(encoding="utf-8", errors="ignore") if (BASE_DIR / "LAST_VERDICT.md").exists() else "Нет отчёта"
                paras = "".join(f"<w:p><w:r><w:t>{escape(line)}</w:t></w:r></w:p>" for line in txt.splitlines())
                doc_xml = f'<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://openxmlformats.org"><w:body>{paras}</w:body></w:document>'
                ct = '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://openxmlformats.org"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
                rels = '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://openxmlformats.org"><Relationship Id="rId1" Type="http://openxmlformats.org" Target="word/document.xml"/></Relationships>'
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                    z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels); z.writestr("word/document.xml", doc_xml)
                self._send(buf.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "SABRINA_DOSSIER_2027.docx")
            elif p.path == "/api/health":
                self._send(json.dumps({"ok": True}))
            elif p.path == "/api/graph":
                q = urllib.parse.unquote(qs.get("q", [""])[0]).strip().casefold()
                mode = qs.get("mode", ["txt"])[0]
                tmode = qs.get("tmode", ["all"])[0]
                with get_conn() as db:
                    all_rows = [dict(r) for r in db.execute("SELECT * FROM entities ORDER BY id DESC LIMIT 200").fetchall()]
                    if q and mode == "rrf":
                        ns = _rrf_search(q, all_rows)
                    elif q and mode == "vec":
                        ns = _vec_search(q) or [r for r in all_rows if any(w in r["name"].casefold() for w in q.split())]
                    elif q:
                        ns = [r for r in all_rows if q in r["name"].casefold()]
                    else:
                        ns = all_rows
                    ids = {n["id"] for n in ns}
                    raw_e = [dict(r) for r in db.execute("SELECT * FROM relations").fetchall() if r["source_id"] in ids and r["target_id"] in ids]
                    if tmode == "hist":
                        es = [r for r in raw_e if r.get("is_historical") == 1 or "екс-" in r["label"].casefold() or "до " in r["label"].casefold()]
                    elif tmode == "curr":
                        es = [r for r in raw_e if not (r.get("is_historical") == 1 or "екс-" in r["label"].casefold() or "до " in r["label"].casefold())]
                    else:
                        es = raw_e
                self._send(json.dumps({"nodes": ns, "edges": es}, ensure_ascii=False))
            elif p.path == "/report":
                eid = int(qs.get("id", ["53"])[0])
                with get_conn() as db:
                    ent = db.execute("SELECT * FROM entities WHERE id=?", (eid,)).fetchone()
                    rels = db.execute("SELECT r.label, e1.name AS s, e2.name AS d FROM relations r JOIN entities e1 ON r.source_id=e1.id JOIN entities e2 ON r.target_id=e2.id WHERE (r.source_id = ? OR r.target_id = ?) AND e1.entity_type != 'system' AND e2.entity_type != 'system' AND e1.name NOT LIKE '%.py' AND e2.name NOT LIKE '%.py'", (eid, eid)).fetchall()
                rows = "".join(f"<tr><td>{html.escape(r['s'])}</td><td><b>{html.escape(r['label'])}</b></td><td>{html.escape(r['d'])}</td></tr>" for r in rels)
                self._send(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>body{{font-family:Segoe UI,sans-serif;padding:40px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #cbd5e1;padding:10px}}</style></head><body><h1>ДОСЬЕ: {html.escape(ent['name']) if ent else 'N/A'}</h1><table><tr><th>Объект 1</th><th>Связь</th><th>Объект 2</th></tr>{rows}</table></body></html>", "text/html; charset=utf-8")
            else:
                self._send("404", "text/plain", 404)
        except Exception as ex:
            self._send(json.dumps({"nodes": list(), "edges": list(), "error": str(ex)}, ensure_ascii=False))
    def do_POST(self):
        ln = int(self.headers.get("Content-Length", "0"))
        b = json.loads(self.rfile.read(ln).decode("utf-8", errors="ignore")) if ln else dict()
        if self.path == "/api/inbox":
            _sp.run([_sys.executable, str(BASE_DIR / "batch_intel_engine.py")], timeout=120)
            _sp.run([_sys.executable, str(BASE_DIR / "vision_inbox_worker.py")], timeout=120)
            self._send(json.dumps({"ok": True}))
        elif self.path == "/api/backup":
            bk_dir = BASE_DIR / "BACKUPS"
            bk_dir.mkdir(exist_ok=True)
            dst = bk_dir / f"omni_backup_{int(_tm.time())}.db"
            with _db_lock, get_conn() as db:
                db.execute("PRAGMA wal_checkpoint(TRUNCATE);")
            _sh.copy2(DB_PATH, dst)
            self._send(json.dumps({"ok": True, "file": dst.name}))
        elif self.path == "/api/dedup":
            with _db_lock, get_conn() as db:
                c1 = db.execute("DELETE FROM entities WHERE id NOT IN (SELECT MIN(id) FROM entities GROUP BY LOWER(TRIM(name)))").rowcount
                c2 = db.execute("DELETE FROM relations WHERE id NOT IN (SELECT MIN(id) FROM relations GROUP BY source_id, target_id, LOWER(TRIM(label)))").rowcount
                db.commit()
            self._send(json.dumps({"removed_nodes": c1, "removed_edges": c2}))
        elif self.path == "/api/civic_doc":
            target = str(b.get("target", "")).strip()
            dtype = str(b.get("type", "Запит на публічну інформацію")).strip()
            organ = str(b.get("organ", "Київська міська державна адміністрація (КМДА), вул. Хрещатик, 36, м. Київ, 01001")).strip()
            with get_conn() as db:
                ents = [dict(r) for r in db.execute("SELECT id, name, entity_type, code FROM entities").fetchall() if not target or target.casefold() in r["name"].casefold()]
                eids = {e["id"] for e in ents}
                rels = [dict(r) for r in db.execute("SELECT e1.name s, r.label l, e2.name t FROM relations r JOIN entities e1 ON r.source_id=e1.id JOIN entities e2 ON r.target_id=e2.id").fetchall() if not target or target.casefold() in r["s"].casefold() or target.casefold() in r["t"].casefold()]
            facts = "\n".join([f"- {e['name']} (Код: {e.get('code') or 'н/д'})" for e in ents[:10]] + [f"- Зв'язок: {r['s']} -> [{r['l']}] -> {r['t']}" for r in rels[:15]])
            prompt = (
                f"Склади офіційний юридичний документ українською мовою. Тип: {dtype}. Адресат: {organ}. "
                f"Обов'язково застосуй норми ЗУ 'Про звернення громадян' (ст. 5, 7, 15, 20) або ЗУ 'Про доступ до публічної інформації' (ст. 19, 20 - відповідь 5 робочих днів) для унеможливлення формальної відписки. "
                f"Включи виявлені факти з бази:\n{facts}\nЗалиш поля [ПІБ ЗАЯВНИКА], [АДРЕСА], [ТЕЛЕФОН/EMAIL], [ДАТА/ПІДПИС]."
            )
            res = council_exec(prompt)
            self._send(json.dumps({"doc": res.get("summary") or str(res)}, ensure_ascii=False))
        elif self.path == "/mcp":
            m, pr, rid = b.get("method", ""), b.get("params") or dict(), b.get("id", 1)
            if m == "tools/list":
                res = {"tools": [{"name": "search_graph"}, {"name": "get_hubs"}, {"name": "council_analyze"}, {"name": "find_path"}, {"name": "generate_civic_doc"}]}
            elif m == "tools/call":
                tn, args = pr.get("name", ""), pr.get("arguments") or dict()
                with get_conn() as db:
                    if tn == "search_graph":
                        q = str(args.get("query", "")).lower()
                        res = {"nodes": [dict(r) for r in db.execute("SELECT id, name, entity_type, code FROM entities").fetchall() if q in r["name"].casefold()][:20]}
                    elif tn == "get_hubs":
                        res = {"hubs": [dict(r) for r in db.execute("SELECT e.name, COUNT(r.id) as deg FROM entities e JOIN relations r ON e.id=r.source_id OR e.id=r.target_id GROUP BY e.id ORDER BY deg DESC LIMIT 10").fetchall()]}
                    elif tn == "council_analyze":
                        res = council_exec(str(args.get("text", "")))
                    else: res = {"error": "Unknown tool"}
            else: res = {"protocolVersion": "2025-11-05", "serverInfo": {"name": "omni-graph-2027", "version": "2027.23"}}
            self._send(json.dumps({"jsonrpc": "2.0", "id": rid, "result": res}, ensure_ascii=False))
        elif self.path == "/api/import_img":
            raw = _b64.b64decode(str(b.get("b64", "")).split(",")[-1])
            tmp_img = BASE_DIR / "INBOX" / f"ui_upload_{int(_tm.time())}.png"
            tmp_img.parent.mkdir(exist_ok=True)
            tmp_img.write_bytes(raw)
            _sp.run([_sys.executable, str(BASE_DIR / "vision_inbox_worker.py")], timeout=120)
            self._send(json.dumps({"ok": True}))
        elif self.path == "/api/import_pdf":
            raw = _b64.b64decode(str(b.get("b64", "")).split(",")[-1])
            txt = _extract_pdf_text(raw)
            res = council_exec(txt) if len(txt) > 10 else {"error": "No text layer in PDF"}
            self._send(json.dumps(res, ensure_ascii=False))
        elif self.path == "/api/import_csv":
            raw = str(b.get("csv", "")).strip()
            lines = raw.splitlines()
            delim = ";" if (lines and ";" in lines[0]) else ","
            added = 0
            with _db_lock, get_conn() as db:
                for row in _csv.reader(_io.StringIO(raw), delimiter=delim):
                    if len(row) == 3 and row[0].strip() and row[2].strip():
                        s, lbl, d = row[0].strip(), row[1].strip() or "Link", row[2].strip()
                        for nm in (s, d):
                            db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,source) VALUES(?,?,'company','csv')", (f"company:{nm}", nm))
                        sid = db.execute("SELECT id FROM entities WHERE ext_id=?", (f"company:{s}",)).fetchone()[0]
                        did = db.execute("SELECT id FROM entities WHERE ext_id=?", (f"company:{d}",)).fetchone()[0]
                        added += db.execute("INSERT OR IGNORE INTO relations(source_id,target_id,label,source_ref) VALUES(?,?,?,'csv')", (sid, did, lbl)).rowcount
                db.commit()
            self._send(json.dumps({"added": added}))
        elif self.path == "/api/tg_send":
            eid = int(b.get("id", 0))
            tok, cid = os.environ.get("TG_BOT_TOKEN", ""), os.environ.get("TG_CHAT_ID", "")
            with get_conn() as db:
                ent = db.execute("SELECT name, entity_type, code FROM entities WHERE id=?", (eid,)).fetchone()
                rels = db.execute("SELECT r.label, e1.name, e2.name FROM relations r JOIN entities e1 ON r.source_id=e1.id JOIN entities e2 ON r.target_id=e2.id WHERE (r.source_id = ? OR r.target_id = ?) AND e1.entity_type != 'system' AND e2.entity_type != 'system' AND e1.name NOT LIKE '%.py' AND e2.name NOT LIKE '%.py'", (eid, eid)).fetchall()
            msg = f"DOSSIER: {ent[0]} ({ent[1]} | {ent[2] or 'N/A'})\n" + "\n".join(f"- {r[1]} -> [{r[0]}] -> {r[2]}" for r in rels[:15])
            sent = False
            if tok and cid:
                u = f"https://telegram.org{tok}/sendMessage"
                urllib.request.urlopen(urllib.request.Request(u, data=json.dumps({"chat_id": cid, "text": msg}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST"), timeout=180).read()
                sent = True
            self._send(json.dumps({"sent": sent, "preview": msg}, ensure_ascii=False))
        elif self.path == "/api/web_osint":
            q = str(b.get("query", "")).strip()
            u = "https://duckduckgo.com" + urllib.parse.quote(q)
            raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=180).read().decode("utf-8", errors="ignore")
            snips = " ".join(re.sub(r"<[^>]+>", " ", m) for m in re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', raw, re.S))[:4500]
            res = council_exec(f"Запит: {q}\nЗнайдено в мережі: {snips}") if snips else {"error": "No snippets"}
            self._send(json.dumps({"ok": True, "snippets": snips[:600], "ai": res}, ensure_ascii=False))
        elif self.path == "/api/toggle_demo":
            global DEMO_MODE
            DEMO_MODE = not DEMO_MODE
            self._send(json.dumps({"demo": DEMO_MODE}))
        elif self.path == "/api/auto360":
            q = str(b.get("query", "")).strip()
            digits = "".join(c for c in q if c.isdigit())
            et = "company" if len(digits) == 8 else "person"
            title = q
            if len(digits) == 8:
                try:
                    raw = urllib.request.urlopen(urllib.request.Request("https://clarity-project." + f"info/edr/{digits}", headers={"User-Agent": "Mozilla/5.0"}), timeout=180).read().decode("utf-8", errors="ignore")
                    m = re.search(r"<title>(.*?)</title>", raw, re.S | re.I)
                    if m: title = html.unescape(m.group(1)).split("|")[0].strip()
                except Exception: pass
            with _db_lock, get_conn() as db:
                db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,code,source) VALUES(?,?,?,?,?)", (f"{et}:{q}", title, et, digits or None, "auto360"))
                root_id = db.execute("SELECT id FROM entities WHERE ext_id=?", (f"{et}:{q}",)).fetchone()[0]
                checks = [
                    (f"court:{q}", f"Суд: {title[:25]}", "https://court.gov." + "ua/affairs/?q=" + urllib.parse.quote(q), "Перевірка в ЄДРСР"),
                    (f"debt:{q}", f"Борги: {title[:25]}", "https://minjust.gov." + "ua/#/search-debtors", "Перевірка в ЄРБ")
                ]
                for ext, nm, url, lbl in checks:
                    db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,code,source) VALUES(?,?,'doc',?,'auto360')", (ext, nm, url))
                    cid = db.execute("SELECT id FROM entities WHERE ext_id=?", (ext,)).fetchone()[0]
                    db.execute("INSERT OR IGNORE INTO relations(source_id,target_id,label,source_ref) VALUES(?,?,?,'auto360')", (root_id, cid, lbl))
                db.commit()
            self._send(json.dumps({"ok": True, "title": title, "id": root_id}, ensure_ascii=False))
        elif self.path == "/api/debtor":
            q = str(b.get("query", "")).strip()
            u = "https://minjust.gov." + "ua/#/search-debtors"
            if len(q) > 2:
                with _db_lock, get_conn() as db:
                    db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,code,source) VALUES(?,?,'doc',?,'erb_minjust')", (f"debtor:{q}", f"Реєстр боржників: {q}", q))
                    db.commit()
            self._send(json.dumps({"url": u, "query": q}, ensure_ascii=False))
        elif self.path == "/api/court":
            q = str(b.get("query", "")).strip()
            u = "https://court.gov." + "ua/affairs/?q=" + urllib.parse.quote(q)
            if len(q) > 2:
                with _db_lock, get_conn() as db:
                    db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,code,source) VALUES(?,?,'doc',?,'court_gov')", (f"court:{q}", f"Судовий запит: {q}", u))
                    db.commit()
            self._send(json.dumps({"url": u, "query": q}, ensure_ascii=False))
        elif self.path == "/api/edrpou":
            code = "".join(c for c in str(b.get("code", "")) if c.isdigit())[:8]
            u = "https://clarity-project." + f"info/edr/{code}"
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=180).read().decode("utf-8", errors="ignore")
            m = re.search(r"<title>(.*?)</title>", raw, re.S | re.I)
            title = html.unescape(m.group(1)).split("|")[0].strip() if m else f"ЄДРПОУ {code}"
            if len(code) == 8:
                with _db_lock, get_conn() as db:
                    db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,code,source) VALUES(?,?,'company',?,'clarity')", (f"company:{code}", title, code))
                    db.commit()
            self._send(json.dumps({"company": title, "code": code}, ensure_ascii=False))
        elif self.path == "/api/vin":
            vin = str(b.get("vin", "")).strip().upper()
            url = f"https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValuesExtended/{vin}?format=json"
            res = json.loads(urllib.request.urlopen(url, timeout=180).read().decode("utf-8"))
            item = (res.get("Results") or [dict()])[0]
            label = f"{item.get('Make','')} {item.get('Model','')} ({item.get('ModelYear','')})".strip()
            if len(label) > 4:
                with _db_lock, get_conn() as db:
                    db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,code,source) VALUES(?,?,'vehicle',?,'nhtsa')", (f"vehicle:{vin}", label, vin))
                    db.commit()
            self._send(json.dumps({"vehicle": label}, ensure_ascii=False))
        elif self.path == "/api/edit":
            act = b.get("act", "")
            with _db_lock, get_conn() as db:
                if act == "add_node" and b.get("name"):
                    nm, et = b["name"].strip(), b.get("type", "company")
                    db.execute("INSERT OR IGNORE INTO entities(ext_id,name,entity_type,source) VALUES(?,?,?,'ui')", (f"{et}:{nm}:{int(time.time())}", nm, et))
                elif act == "add_edge" and b.get("src") and b.get("dst"):
                    db.execute("INSERT OR IGNORE INTO relations(source_id,target_id,label,source_ref) VALUES(?,?,?,'ui')", (int(b["src"]), int(b["dst"]), b.get("label", "Связь")))
                elif act == "del_node" and b.get("id"):
                    db.execute("DELETE FROM relations WHERE source_id=? OR target_id=?", (int(b["id"]), int(b["id"])))
                    db.execute("DELETE FROM entities WHERE id=?", (int(b["id"]),))
                db.commit()
            self._send(json.dumps({"ok": True}))
        elif self.path == "/api/council":
            self._send(json.dumps(council_exec(b.get("task", "")), ensure_ascii=False))
        else:
            self._send("404", "text/plain", 404)
if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

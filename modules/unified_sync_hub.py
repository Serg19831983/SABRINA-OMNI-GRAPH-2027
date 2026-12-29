import http.server, json, subprocess
SHARED_STATE = {"text": "", "out": "", "ver": 0}
ADB = r"C:\AI_Project\bin\adb.exe"
HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OMNI UNIFIED BRIDGE 2027</title>
<style>body{background:#0b0f19;color:#e5e7eb;font-family:sans-serif;margin:0;padding:10px;display:flex;flex-direction:column;height:100vh;box-sizing:border-box;gap:6px}
h3{margin:0;color:#38bdf8;font-size:14px}textarea{flex:2;background:#111827;color:#f9fafb;border:1px solid #374151;border-radius:8px;padding:8px;font-size:13px;resize:none;font-family:monospace}
pre{flex:1;background:#090d16;color:#34d399;border:1px solid #1f2937;border-radius:8px;padding:8px;margin:0;overflow:auto;font-size:12px}
.row{display:flex;gap:6px}button{flex:1;background:#0284c7;color:#fff;border:none;padding:9px;border-radius:6px;font-weight:700;cursor:pointer;font-size:12px}
button.run{background:#059669}button.sec{background:#1f2937}</style></head><body>
<h3>OMNI UNIFIED BRIDGE: ПК ↔ ТЕЛЕФОН ↔ TERMUX</h3>
<textarea id="box" placeholder="Вставьте сюда код из чата - он появится на ПК и телефоне..."></textarea>
<div class="row">
<button onclick="send(false)">Синхр. экран</button>
<button class="run" onclick="send(true)">Запустить в Termux</button>
<button class="sec" onclick="copyText()">Копировать</button>
<button class="sec" onclick="window.open('http://127.0.0.1:5050','_blank')">Граф</button>
</div>
<pre id="out">Готов к приёму команд...</pre>
<script>
let ver=0;
async function pull(){try{let r=await fetch('/state').then(x=>x.json());if(r.ver>ver){ver=r.ver;document.getElementById('box').value=r.text;if(r.out)document.getElementById('out').textContent=r.out;}}catch(e){}}
async function send(exec){let t=document.getElementById('box').value;let r=await fetch('/state',{method:'POST',body:JSON.stringify({text:t,exec:exec})}).then(x=>x.json());ver=r.ver;if(r.out)document.getElementById('out').textContent=r.out;}
function copyText(){let b=document.getElementById('box');b.select();document.execCommand('copy');}
setInterval(pull,800);pull();
</script></body></html>"""
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        b = json.dumps(SHARED_STATE, ensure_ascii=False).encode("utf-8") if self.path == "/state" else HTML.encode("utf-8")
        self.send_response(200); self.send_header("Content-Type","application/json" if self.path=="/state" else "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8"))
        SHARED_STATE["text"] = d.get("text", "")
        try: subprocess.run(["clip"], input=SHARED_STATE["text"].encode("utf-16le"), check=False)
        except Exception: pass
        if d.get("exec") and SHARED_STATE["text"].strip():
            cmd = f'export PATH=/data/data/com.termux/files/usr/bin:$PATH; export HOME=/data/data/com.termux/files/home; cd $HOME; {SHARED_STATE["text"]}'
            res = subprocess.run([ADB, "shell", "run-as", "com.termux", "sh", "-c", cmd], capture_output=True, text=True, timeout=25)
            SHARED_STATE["out"] = (res.stdout + "\n" + res.stderr).strip() or "[OK] Выполнено"
        SHARED_STATE["ver"] += 1
        b = json.dumps(SHARED_STATE, ensure_ascii=False).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(b)
http.server.ThreadingHTTPServer(("0.0.0.0", 5055), H).serve_forever()
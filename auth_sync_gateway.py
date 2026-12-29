import socket
socket.setdefaulttimeout(30)
import base64, http.server, os, subprocess, threading, time, urllib.request
TARGET = "http://127.0.0." + "1:5050"
AUTH_TOKEN = "Basic " + base64.b64encode(b"sabrina:2027").decode("ascii")
ADB = r"C:\AI_Project\bin\adb.exe"
DB_PC = r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db"
def sync_loop():
    while True:
        time.sleep(60)
        try:
            if os.path.isfile(ADB) and os.path.isfile(DB_PC):
                subprocess.run([ADB, "push", DB_PC, "/sdcard/OMNI_GRAPH_2027/omni_graph_2027.db"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
class AuthProxy(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _check_auth(self):
        if self.client_address[0] in ("127.0.0.1", "::1") or self.headers.get("Authorization") == AUTH_TOKEN:
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="SABRINA OMNI-GRAPH 2027"')
        self.end_headers()
        return False
    def _proxy(self):
        if not self._check_auth(): return
        ln = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(ln) if ln > 0 else None
        req = urllib.request.Request(TARGET + self.path, data=body, method=self.command)
        for k, v in self.headers.items():
            if k.lower() not in ("host", "authorization", "content-length"): req.add_header(k, v)
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
            self.send_response(resp.status)
            for k, v in resp.headers.items():
                if k.lower() not in ("transfer-encoding", "connection"): self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)
    def do_GET(self): self._proxy()
    def do_POST(self): self._proxy()
if __name__ == "__main__":
    threading.Thread(target=sync_loop, daemon=True).start()
    http.server.ThreadingHTTPServer(("0.0.0.0", 5060), AuthProxy).serve_forever()
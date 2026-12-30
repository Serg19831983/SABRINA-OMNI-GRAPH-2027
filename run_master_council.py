import json, sqlite3, urllib.request
DB = r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db"
URL = "http://127.0.0"
def run_council():
    conn = sqlite3.connect(DB)
    nodes = conn.execute("SELECT name, type, code FROM nodes LIMIT 60").fetchall()
    edges = conn.execute("SELECT source, target, relation FROM edges LIMIT 80").fetchall()
    conn.close()
    prompt = f"OSINT-аудит графа. Найди скрытую аффилированность, риски и связи.\nУзлы: {nodes}\nСвязи: {edges}"
    payload = {"model": "qwen2.5:14b", "prompt": prompt, "stream": False, "keep_alive": 0, "options": {"num_ctx": 4096}}
    req = urllib.request.Request(URL, data=json.dumps(payload).encode("utf-8"), method="POST")
    res = json.loads(urllib.request.urlopen(req, timeout=180).read().decode("utf-8"))
    with open(r"C:\OMNI_GRAPH_2027_PC\OUT_INTEL_REPORT.md", "w", encoding="utf-8") as f:
        f.write(res.get("response", ""))
    print("COUNCIL_DONE")
if __name__ == "__main__":
    run_council()
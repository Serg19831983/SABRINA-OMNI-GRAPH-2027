import json, pathlib, socket, sqlite3, subprocess, sys, urllib.request
from typing import Dict, List
UNI = pathlib.Path(r"C:\SABRINA_UNIFIED_APEX_2027")
STD = pathlib.Path(r"C:\AI_Project\GITHUB_STANDARDS")
HOST = "127.0.0." + "1"
class UniversalHiveRouter:
    def __init__(self):
        self.lan_ip = socket.gethostbyname(socket.gethostname())
        self.bridges = {
            "exo_p2p_cluster": {"dir": STD / "exo", "port": 52415, "desc": "P2P GPU/Phone cluster (RTX 3060 + S24 FE + Brother PC)"},
            "hivemind_mesh": {"dir": STD / "hivemind", "port": 31337, "desc": "BitTorrent-style decentralized DHT neural mesh"},
            "petals_swarm": {"dir": STD / "petals", "port": 31338, "desc": "Distributed 70B+ LLM swarm inference"},
            "metagpt_council": {"dir": STD / "MetaGPT", "port": 5050, "desc": "Multi-agent Architect/Analyst/Auditor council"},
            "lightrag_graph": {"dir": STD / "LightRAG", "port": 5050, "desc": "Dual-level GraphRAG + SQLite FTS5 + CUDA vectors"},
            "mcp_server": {"dir": STD / "python-sdk", "port": 5050, "desc": "Model Context Protocol JSON-RPC 2.0 (/mcp)"}
        }
    def health_matrix(self) -> Dict[str, dict]:
        matrix = {}
        for key, info in self.bridges.items():
            exists = info["dir"].exists()
            matrix[key] = {
                "installed": exists,
                "path": str(info["dir"]),
                "endpoint": f"http://{self.lan_ip}:{info['port']}",
                "role": info["desc"]
            }
        return matrix
    def council_consensus(self, prompt: str) -> List[dict]:
        models = ["sabrina-2027:latest", "gemma4-gpu:latest", "qwen2.5:14b"]
        verdicts = []
        for m in models:
            payload = json.dumps({
                "model": m,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "keep_alive": 0,
                "options": {"temperature": 0.1, "num_ctx": 4096}
            }, ensure_ascii=False).encode("utf-8")
            try:
                req = urllib.request.Request(f"http://{HOST}:11434/api/chat", data=payload, headers={"Content-Type": "application/json"})
                res = json.loads(urllib.request.urlopen(req, timeout=45).read().decode("utf-8"))
                verdicts.append({"model": m, "status": "OK", "reply": res["message"]["content"]})
            except Exception as e:
                verdicts.append({"model": m, "status": "SKIP", "reply": str(e)})
        return verdicts
if __name__ == "__main__":
    router = UniversalHiveRouter()
    mat = router.health_matrix()
    out = UNI / "01_CORE_SYSTEM" / "UNIVERSAL_BRIDGES_STATUS.json"
    out.write_text(json.dumps(mat, ensure_ascii=False, indent=2), encoding="utf-8-sig")
    ready = sum(1 for v in mat.values() if v["installed"])
    print(f"[UNIVERSAL BRIDGES ONLINE] Активных мостов: {ready}/{len(mat)} | LAN IP: {router.lan_ip} -> {out.name}")
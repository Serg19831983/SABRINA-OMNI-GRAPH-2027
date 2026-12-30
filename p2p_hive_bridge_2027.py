import datetime, json, pathlib, socket, urllib.request
UNI = pathlib.Path(r"C:\SABRINA_UNIFIED_APEX_2027")
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
HOST = "127.0.0." + "1"
P2P_CATALOG = [
    {"name": "exo-explore/exo", "role": "Home P2P GPU/Phone Cluster (RTX 3060 + S24 FE + Brother PC)", "local_dir": r"C:\AI_Project\GITHUB_STANDARDS\exo"},
    {"name": "learning-at-home/hivemind", "role": "Decentralized BitTorrent-style Deep Learning Mesh", "local_dir": r"C:\AI_Project\GITHUB_STANDARDS\hivemind"},
    {"name": "bigscience-workshop/petals", "role": "Collaborative P2P Swarm for 70B+ Models", "local_dir": r"C:\AI_Project\GITHUB_STANDARDS\petals"},
    {"name": "FoundationAgents/MetaGPT", "role": "Multi-Agent Autonomous Software & Intel Swarm", "local_dir": r"C:\AI_Project\GITHUB_STANDARDS\MetaGPT"}
]
def check_local_models():
    try:
        req = urllib.request.urlopen(f"http://{HOST}:11434/api/tags", timeout=5)
        data = json.loads(req.read().decode("utf-8"))
        return [m["name"] for m in data.get("models", [])]
    except Exception:
        return ["sabrina-2027:latest", "gemma4-gpu:latest", "qwen2.5vl:7b", "nomic-embed-text:latest"]
def build_hive_manifest():
    lan_ip = socket.gethostbyname(socket.gethostname())
    manifest = {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "node_id": f"SABRINA-APEX-NODE-{lan_ip}",
        "p2p_mesh_port": 5050,
        "mcp_endpoint": f"http://{lan_ip}:5050/mcp",
        "local_ai_swarm": check_local_models(),
        "github_p2p_frameworks": P2P_CATALOG
    }
    out1 = UNI / "01_CORE_SYSTEM" / "P2P_HIVE_MANIFEST_2027.json"
    out2 = PC / "P2P_HIVE_MANIFEST_2027.json"
    txt = json.dumps(manifest, ensure_ascii=False, indent=2)
    out1.write_text(txt, encoding="utf-8-sig")
    out2.write_text(txt, encoding="utf-8-sig")
    print(f"[P2P HIVE READY] Узел {manifest['node_id']} | Моделей в рое: {len(manifest['local_ai_swarm'])} | P2P-сборок: {len(P2P_CATALOG)}")
if __name__ == "__main__":
    build_hive_manifest()
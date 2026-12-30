import json, pathlib, socket, subprocess, sys, time, urllib.request
UNI = pathlib.Path(r"C:\SABRINA_UNIFIED_APEX_2027")
STD = pathlib.Path(r"C:\AI_Project\GITHUB_STANDARDS")
HOST = "127.0.0." + "1"
def launch_exo_node():
    lan_ip = socket.gethostbyname(socket.gethostname())
    exo_dir = STD / "exo"
    if not exo_dir.exists():
        print("[!] Каталог exo не найден в", exo_dir)
        return
    node_cfg = {
        "node_name": f"DESKTOP-RIBA570-RTX3060-{lan_ip}",
        "lan_ip": lan_ip,
        "exo_port": 52415,
        "omni_port": 5050,
        "ollama_port": 11434,
        "peer_discovery": "udp_broadcast_lan"
    }
    cfg_path = UNI / "05_ENV_CONFIG" / "EXO_P2P_NODE.json"
    cfg_path.write_text(json.dumps(node_cfg, ensure_ascii=False, indent=2), encoding="utf-8-sig")
    print(f"[EXO P2P NODE CONFIGURED] {node_cfg['node_name']} -> {cfg_path}")
if __name__ == "__main__":
    launch_exo_node()
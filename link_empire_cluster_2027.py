import datetime, json, pathlib, py_compile
ai_dir = pathlib.Path(r"C:\AI_Project")
pc_dir = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
vault = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
targets = [
    "RENDER_MASTER_2027.py",
    "pipeline_orchestrator.py",
    "UNIFIED_AI_ENGINE_V2_KV.py",
    "vram_and_audit.py",
    "master_cluster_sync.py",
    "cuda_video_turbo.py",
]
found_mods, mem_data = [], {}
for name in targets:
    matches = list(ai_dir.rglob(name))
    if matches:
        p = matches[0]
        try:
            py_compile.compile(str(p), doraise=True)
            st = "COMPILED_OK"
        except Exception as e:
            st = f"ERR:{e}"
        found_mods.append({"name": name, "path": str(p), "status": st})
for m in ai_dir.rglob("SABRINA_MEMORY.JSON"):
    try:
        mem_data = json.loads(m.read_text(encoding="utf-8-sig"))
        break
    except Exception:
        pass
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
manifest = {
    "timestamp": ts,
    "ai_project_modules": found_mods,
    "sabrina_memory_dna": mem_data,
    "hardware_profile": {
        "cpu": "Ryzen 7 3700X",
        "ram_gb": 48,
        "gpu": "NVIDIA RTX 3060 12GB",
        "comfy_flags": "--use-sage-attention --fp32-vae",
        "wan_block_swap": 10,
        "mobile_node": "Samsung Galaxy S24 FE SM-S721U1 (ADB 11434/8188/9000)"
    }
}
out_json = pc_dir / "empire_cluster_bridge_2027.json"
out_json.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8-sig")
(vault / "EMPIRE_CLUSTER_BRIDGE_2027.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8-sig")
print(f"[EMPIRE BRIDGE OK] Найдено модулей C:\\AI_Project: {len(found_mods)}/{len(targets)} | DNA level: {mem_data.get('level', 'N/A')}")
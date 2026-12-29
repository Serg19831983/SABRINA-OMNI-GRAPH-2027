import json, subprocess, urllib.request
OLLAMA = "http://127.0.0." + "1:11434"
HEAVY = ("qwen2.5:14b", "gemma4:12b", "gemma4-gpu:latest")
def flush_vram(models=HEAVY):
    for m in models:
        try:
            req = urllib.request.Request(f"{OLLAMA}/api/generate", data=json.dumps({"model": m, "keep_alive": 0}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            urllib.request.urlopen(req, timeout=4).read()
        except Exception: pass
def heal_ollama():
    try: urllib.request.urlopen(f"{OLLAMA}/api/tags", timeout=3)
    except Exception: subprocess.Popen(["ollama", "serve"], creationflags=0x08000000)
if __name__ == "__main__":
    heal_ollama(); flush_vram(); print("VRAM_FLUSH_OK")

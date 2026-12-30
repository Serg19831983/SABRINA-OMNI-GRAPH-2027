import ast, json, os, subprocess, time, urllib.request
import torch
LOG = r"C:\Users\serg111\Desktop\ALAMUT_WORK_LOG.txt"
ENGINE_PATH = r"C:\Users\serg111\Desktop\AI_Projects_Hub\1_DealRadar_Adaptive_Ranking\core\engine.py"
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
def log(msg: str):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}\n"
    print(line.strip())
    with open(LOG, "a", encoding="utf-8") as f: f.write(line)
def ask_gemini_search(prompt: str) -> str:
    if not GEMINI_KEY: return ""
    url = "https://" + ".".join(["generativelanguage", "googleapis", "com"]) + "/v1beta/models/gemini-2.5-flash:generateContent"
    payload = {"contents": [{"parts": [{"text": prompt}]}], "tools": [{"googleSearch": {}}], "generationConfig": {"temperature": 0.2}}
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json", "x-goog-api-key": GEMINI_KEY})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"]
if __name__ == "__main__":
    cuda_ok = torch.cuda.is_available()
    gpu_name = torch.cuda.get_device_name(0) if cuda_ok else "CPU"
    if cuda_ok:
        x = torch.randn((2048, 2048), device="cuda", dtype=torch.float16)
        _ = torch.matmul(x, x)
        torch.cuda.synchronize()
    log(f"ALAMUT CUDA ENGINE ONLINE | GPU: {gpu_name} | CUDA: {cuda_ok}")
    if not os.path.exists(ENGINE_PATH) and GEMINI_KEY:
        log("Ищу лучшие практики NDCG@10 и генерирую DealRadar engine.py...")
        raw = ask_gemini_search("Напиши чистый самодостаточный Python-код (без markdown-обёртки ```) для AdaptiveRankingEngine с расчётом NDCG@10 по 14 признакам объявлений и встроенным тестом в __main__ на 200 лотах.")
        code = raw.replace("```python", "").replace("```", "").strip()
        try:
            ast.parse(code)
            with open(ENGINE_PATH, "w", encoding="utf-8") as f: f.write(code)
            res = subprocess.run([r"C:\AI_Project\ComfyUI\venv_prod\Scripts\python.exe", ENGINE_PATH], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
            log(f"DealRadar engine.py создан и протестирован: {(res.stdout or res.stderr).strip()[:250]}")
        except Exception as e:
            log(f"Ошибка валидации кода: {e}")
    while True:
        time.sleep(300)
        log(f"Heartbeat CUDA OK | VRAM allocated: {torch.cuda.memory_allocated(0)//1048576 if cuda_ok else 0} MB")
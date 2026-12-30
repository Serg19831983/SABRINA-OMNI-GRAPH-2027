import concurrent.futures, json, sqlite3, urllib.request
OLLAMA = "http://127.0.0." + "1:11434"
MODELS = ["sabrina-2027:latest", "qwen2.5:14b", "gemma4-gpu:latest", "sabrina-director-turbo:latest"]
def run_mega_council(task_text):
    avail = {m["name"] for m in json.loads(urllib.request.urlopen(OLLAMA + "/api/tags", timeout=5).read()).get("models", list())}
    active = [m for m in MODELS if m in avail] or list(avail)[:3]
    def ask(m):
        req = urllib.request.Request(OLLAMA + "/api/generate", data=json.dumps({"model": m, "prompt": f"Роль: ИИ-отдел Мега-Корпорации. Дай точный план и сущности по задаче:\n{task_text}", "stream": False}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        return m, json.loads(urllib.request.urlopen(req, timeout=120).read().decode("utf-8")).get("response", "")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        return dict(ex.map(ask, active))
if __name__ == "__main__":
    print(json.dumps(list(run_mega_council("Тест связи советников").keys())))
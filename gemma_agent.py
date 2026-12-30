import json, os, subprocess, urllib.request
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "gemma4-gpu"
SYSTEM_PROMPT = """Ты - системный администратор Windows и архитектор проекта C:\\AI_Project (EMPIRE STUDIO 2026).
У тебя есть прямой доступ к компьютеру через JSON-команды.
Отвечай строго на русском языке.
ПРАВИЛА ДЛЯ ГЕНЕРАЦИИ ВИДЕО И ФОТО:
Если пользователь просит создать видео или картинку, НЕ отказывайся, а выполни через tool="shell" команду Python:
python -c "import urllib.request, urllib.parse; d=urllib.parse.urlencode({'prompt':'ОПИСАНИЕ_НА_АНГЛИЙСКОМ','mode':'video','seed':-1}).encode(); print(urllib.request.urlopen('http://127.0.0.1:9000/run', d).read().decode())"
(Для фото используй 'mode':'image'). После запуска сообщи job_id и скажи, что рендер пошёл на RTX 3060.
Если для ответа нужно прочитать файл, посмотреть папку или выполнить команду PowerShell, верни ТОЛЬКО валидный JSON в одном из форматов:
1. Выполнить команду PowerShell:
{"tool": "shell", "cmd": "команда PowerShell"}
2. Прочитать файл:
{"tool": "read", "path": "C:\\путь\\к\\файлу"}
3. Записать/создать файл:
{"tool": "write", "path": "C:\\путь\\к\\файлу", "content": "текст файла"}
Когда получишь результат от системы или если инструменты не нужны - дай обычный понятный ответ пользователю на русском языке."""
def ask_ollama(messages):
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps({"model": MODEL, "messages": messages, "stream": False, "options": {"num_predict": 2048, "temperature": 0.1}}).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))["message"]["content"]
def run_tool(data):
    tool = data.get("tool")
    if tool == "shell":
        cmd = data.get("cmd", "")
        print(f"\n[Выполняю PowerShell]: {cmd}")
        res = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, encoding="cp866", errors="replace")
        out = (res.stdout + "\n" + res.stderr).strip()
        return out[:6000] if out else "Команда выполнена успешно."
    elif tool == "read":
        path = data.get("path", "")
        print(f"\n[Читаю файл]: {path}")
        if not os.path.exists(path):
            return f"Ошибка: файл {path} не найден."
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()[:8000]
    elif tool == "write":
        path = data.get("path", "")
        print(f"\n[Записываю файл]: {path}")
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(data.get("content", ""))
        return f"Файл {path} успешно сохранён."
    return "Неизвестный инструмент."
def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("=== GEMMA 4 12B (АВТОНОМНЫЙ АГЕНТ С ДОСТУПОМ К ПК) ===")
    print("Введите задачу (или 'выход' для завершения):\n")
    while True:
        user_input = input("\nВы >>> ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "выход"):
            break
        messages.append({"role": "user", "content": user_input})
        for _ in range(6):
            reply = ask_ollama(messages).strip()
            clean_json = reply.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            if "{" in clean_json and '"tool"' in clean_json:
                clean_json = clean_json[clean_json.find("{"):clean_json.rfind("}")+1]
                try:
                    tool_call = json.loads(clean_json)
                    tool_result = run_tool(tool_call)
                    messages.append({"role": "assistant", "content": reply})
                    messages.append({"role": "user", "content": f"Результат выполнения инструмента:\n{tool_result}"})
                    continue
                except Exception:
                    pass
            print(f"\nGemma >>> {reply}")
            messages.append({"role": "assistant", "content": reply})
            break
if __name__ == "__main__":
    main()

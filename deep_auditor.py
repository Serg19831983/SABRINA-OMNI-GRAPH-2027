import ast, glob, json, os, socket, sqlite3, urllib.request
PROD = r"C:\AI_Project\comfyui-production"
HUB = r"C:\Users\serg111\Desktop\AI_Projects_Hub"
errors, warnings = [], []
# 1. Проверка BOM и синтаксиса AST во всех проектах
py_files = glob.glob(os.path.join(PROD, "core", "*.py")) + glob.glob(os.path.join(HUB, "**", "*.py"), recursive=True)
py_files = [f for f in py_files if "venv" not in f.lower() and "_bak" not in f.lower()]
for f in py_files:
    raw = open(f, "rb").read()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append(f"[BOM] Найдена сигнатура UTF-8 BOM: {f}")
    try:
        txt = raw.decode("utf-8")
        ast.parse(txt)
        if "googleapis.com" in txt and "generativelanguage" not in txt:
            errors.append(f"[URL_BUG] Обрезан субдомен Gemini API в {f}")
        if "http://127.0.0.1:8188" in txt:
            errors.append(f"[URL_BUG] Повреждён URL (http://127.0.0.1:8188) в {f}")
    except Exception as e:
        errors.append(f"[AST_ERR] {f}: {e}")
# 2. Проверка портов и сервисов
for name, port in [("Ollama", 11434), ("ComfyUI", 8188), ("StudioHub", 9000), ("Aider", 8501), ("Alamut", 7861)]:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        if s.connect_ex(("127.0.0.1", port)) != 0:
            warnings.append(f"[PORT_OFFLINE] {name} (127.0.0.1:{port}) не запущен")
# 3. Проверка целостности базы SQLite
db = os.path.join(PROD, "data", "studio_jobs.db")
if os.path.exists(db):
    try:
        res = sqlite3.connect(db).execute("PRAGMA integrity_check;").fetchone()[0]
        if res != "ok":
            errors.append(f"[DB_ERR] studio_jobs.db: {res}")
    except Exception as e:
        errors.append(f"[DB_LOCK] {e}")
# 4. Проверка критических бинарников
for p in [r"C:\AI_Project\ComfyUI\venv_prod\Scripts\python.exe", r"C:\AI_Project\bin\adb.exe"]:
    if not os.path.exists(p):
        errors.append(f"[MISSING_PATH] Не найден файл: {p}")
print(f"=== DEEP AUDIT COMPLETE | FILES: {len(py_files)} | ERRORS: {len(errors)} | WARNINGS: {len(warnings)} ===")
for e in errors: print("  ERROR ->", e)
for w in warnings: print("  WARN  ->", w)
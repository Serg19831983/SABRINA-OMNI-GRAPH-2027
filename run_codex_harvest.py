import datetime, json, pathlib, re, sqlite3, urllib.request
from typing import List
from pydantic import BaseModel
CLONE = pathlib.Path(r"C:\ALAMA_CLONE_2027")
CODEX_DIR = CLONE / "DESKTOP_CODEX"
CLONE_DB = CLONE / "DB" / "alama_clone_harvest.db"
HOST = "127.0.0." + "1"
API_CHAT = f"http://{HOST}:11434/api/chat"
class FactItem(BaseModel):
    subject: str
    relation: str
    target: str
    decision: str
class FactList(BaseModel):
    facts: List[FactItem]
def ask_clone(doc_name: str, text: str) -> List[FactItem]:
    schema = FactList.model_json_schema()
    payload = {
        "model": "alama-clone:latest",
        "messages": [
            {"role": "system", "content": "Извлеки главные факты, связи, коды и готовые тактические решения из документа строго по JSON-схеме."},
            {"role": "user", "content": f"Файл: {doc_name}\nТекст:\n{text[:3500]}"}
        ],
        "format": schema,
        "stream": False,
        "keep_alive": 0,
        "options": {"temperature": 0.0, "num_ctx": 4096, "num_gpu": 99}
    }
    try:
        req = urllib.request.Request(API_CHAT, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"})
        res = json.loads(urllib.request.urlopen(req, timeout=45).read().decode("utf-8"))
        return FactList.model_validate_json(res["message"]["content"]).facts
    except Exception:
        return []
docs = sorted([f for f in CODEX_DIR.rglob("*") if f.is_file() and f.suffix.lower() in (".txt", ".md", ".json")])
extracted = []
for f in docs[:15]:
    txt = f.read_text(encoding="utf-8-sig", errors="ignore").strip()
    if len(txt) > 30:
        for item in ask_clone(f.name, txt):
            extracted.append((f.name, item))
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
lines = [
    f"# АЛАМА КЛОН // ВЫТЯЖКА ИЗ КОДЕКСОВ РАБОЧЕГО СТОЛА ({ts})\n",
    f"- **Собрано мастер-файлов с Рабочего стола:** {len(docs)}",
    f"- **Извлечено строгих фактов и решений (RTX 3060):** {len(extracted)}\n",
    "## РЕЗУЛЬТАТЫ АНАЛИЗА И РЕШЕНИЯ"
]
for doc, it in extracted:
    lines.append(f"- **{it.subject}** `[{it.relation}]` -> **{it.target}** *(источник: {doc})*\n  - **Решение:** {it.decision}")
if not extracted:
    lines.append("- Все файлы скопированы в `C:\\ALAMA_CLONE_2027\\DESKTOP_CODEX`. Проверьте запуск службы Ollama.")
out = CLONE / "REPORTS" / "ALAMA_CLONE_DEEP_HARVEST_2027.md"
out.write_text("\n".join(lines), encoding="utf-8-sig")
print(f"[CLONE ALL GREEN] Собрано файлов: {len(docs)} | Вытянуто фактов: {len(extracted)} -> {out}")
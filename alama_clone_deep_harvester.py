import concurrent.futures, datetime, json, pathlib, re, sqlite3, urllib.request
from typing import List
import torch
from pydantic import BaseModel, Field
CLONE = pathlib.Path(r"C:\ALAMA_CLONE_2027")
CLONE_DB = CLONE / "DB" / "alama_clone_harvest.db"
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
SRC_DB = VAULT / "ALAMUT_COLLECT" / "alamut_collect.db"
HOST = "127.0.0." + "1"
API_CHAT = f"http://{HOST}:11434/api/chat"
class ExtractedLink(BaseModel):
    subject: str
    relation: str
    object_or_code: str
    actionable_decision: str
class DeepHarvestBatch(BaseModel):
    items: List[ExtractedLink]
def regex_pre_scan(row):
    sha, name, text = row
    patterns = re.findall(r"\b(?:\d{8}|\d{10}:\d{2}:\d{3}:\d{4}|ВП\s*№?\s*\d{7,9}|\d{3}/\d{3,6}/\d{2})\b", text)
    if not patterns:
        return None
    return (sha, name, sorted(set(patterns)), text[:3800])
def gpu_deep_mine(item):
    sha, name, codes, snippet = item
    schema = DeepHarvestBatch.model_json_schema()
    payload = {
        "model": "alama-clone:latest",
        "messages": [
            {"role": "system", "content": "Ты АЛАМА КЛОН. Вытяни максимум точных связей (кто, с кем, через какой код/адрес/дело связан) и конкретное юридическое/тактическое решение строго по JSON-схеме без воды."},
            {"role": "user", "content": f"Файл: {name}\nНайденные коды: {', '.join(codes)}\nТекст:\n{snippet}"}
        ],
        "format": schema,
        "stream": False,
        "options": {"temperature": 0.0, "num_ctx": 4096, "num_gpu": 99}
    }
    try:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(API_CHAT, data=raw, headers={"Content-Type": "application/json"})
        res = json.loads(urllib.request.urlopen(req, timeout=50).read().decode("utf-8"))
        return (sha, name, DeepHarvestBatch.model_validate_json(res["message"]["content"]).items)
    except Exception:
        return (sha, name, [])
def unload_clone():
    try:
        req = urllib.request.Request(API_CHAT, data=json.dumps({"model": "alama-clone:latest", "keep_alive": 0}).encode("utf-8"), headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10).read()
    except Exception:
        pass
def main():
    assert torch.cuda.is_available(), "CUDA offline"
    with sqlite3.connect(str(SRC_DB)) as sdb:
        rows = sdb.execute("SELECT sha256, name, text FROM docs WHERE LENGTH(TRIM(text)) > 60").fetchall()
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        candidates = [r for r in pool.map(regex_pre_scan, rows) if r]
    with sqlite3.connect(str(CLONE_DB)) as cdb:
        cdb.execute("CREATE TABLE IF NOT EXISTS clone_facts (id INTEGER PRIMARY KEY AUTOINCREMENT, doc_name TEXT, subject TEXT, relation TEXT, obj TEXT, decision TEXT, UNIQUE(doc_name, subject, relation, obj))")
        done_docs = {r[0] for r in cdb.execute("SELECT DISTINCT doc_name FROM clone_facts")}
        todo = [c for c in candidates if c[1] not in done_docs][:30]
        new_facts = 0
        for item in todo:
            sha, name, links = gpu_deep_mine(item)
            for lk in links:
                if len(lk.subject) > 2 and len(lk.object_or_code) > 2:
                    cur = cdb.execute(
                        "INSERT OR IGNORE INTO clone_facts(doc_name, subject, relation, obj, decision) VALUES (?,?,?,?,?)",
                        (name, lk.subject.strip(), lk.relation.strip(), lk.object_or_code.strip(), lk.actionable_decision.strip())
                    )
                    new_facts += cur.rowcount
        cdb.commit()
        tot_facts = cdb.execute("SELECT COUNT(*) FROM clone_facts").fetchone()[0]
        all_rows = cdb.execute("SELECT doc_name, subject, relation, obj, decision FROM clone_facts ORDER BY id DESC LIMIT 60").fetchall()
    unload_clone()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# АЛАМА КЛОН // МАКСИМАЛЬНАЯ ВЫТЯЖКА И РЕШЕНИЯ ({ts})\n",
        f"- **Проверено документов (16 потоков Ryzen 7):** {len(rows)} | **С целевыми кодами:** {len(candidates)}",
        f"- **Прогнано через RTX 3060 (Pydantic Strict):** {len(todo)} | **Новых фактов:** +{new_facts} | **Всего в базе клона:** {tot_facts}\n",
        "## ВЫТЯЖКА СВЯЗЕЙ И КОНКРЕТНЫЕ РЕШЕНИЯ"
    ]
    for doc, s, r, o, dec in all_rows:
        lines.append(f"- **{s}** - `[{r}]` -> **{o}** *(док: {doc})*\n  - **Решение:** {dec}")
    rep = CLONE / "REPORTS" / "ALAMA_CLONE_DEEP_HARVEST_2027.md"
    rep.write_text("\n".join(lines), encoding="utf-8-sig")
    print(f"[CLONE HARVEST OK] Новых фактов: +{new_facts} | Всего в базе клона: {tot_facts} -> {rep}")
if __name__ == "__main__":
    main()
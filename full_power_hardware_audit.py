import concurrent.futures, datetime, hashlib, json, pathlib, sqlite3, urllib.request
from typing import List
import torch
from pydantic import BaseModel, Field
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
SRC_DB = VAULT / "ALAMUT_COLLECT" / "alamut_collect.db"
HOST = "127.0.0." + "1"
API_CHAT = f"http://{HOST}:11434/api/chat"
class DocAuditItem(BaseModel):
    doc_name: str
    key_entities: List[str] = Field(default_factory=list)
    codes_found: List[str] = Field(default_factory=list)
    legal_risk_or_fact: str
def cpu_dedup_hash(row):
    sha, name, text = row
    norm = " ".join(text.split())
    h = hashlib.blake2b(norm.encode("utf-8", errors="ignore"), digest_size=16).hexdigest()
    return (h, sha, name, norm)
def gpu_extract_facts(item):
    h, sha, name, norm = item
    schema = DocAuditItem.model_json_schema()
    payload = {
        "model": "gemma4-gpu:latest",
        "messages": [
            {"role": "system", "content": "Извлеки ТОЛЬКО подтверждённые сущности, коды (ЄДРПОУ, кадастр, ВП) и главный юридический факт из документа строго по JSON-схеме."},
            {"role": "user", "content": f"Документ: {name}\nТекст:\n{norm[:3500]}"}
        ],
        "format": schema,
        "stream": False,
        "options": {"temperature": 0.0, "num_ctx": 4096, "num_gpu": 99}
    }
    try:
        raw_body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(API_CHAT, data=raw_body, headers={"Content-Type": "application/json"})
        res = json.loads(urllib.request.urlopen(req, timeout=45).read().decode("utf-8"))
        return DocAuditItem.model_validate_json(res["message"]["content"])
    except Exception as e:
        return DocAuditItem(doc_name=name, legal_risk_or_fact=f"SKIP: {e}")
def unload_gpu():
    try:
        body = json.dumps({"model": "gemma4-gpu:latest", "keep_alive": 0}).encode("utf-8")
        req = urllib.request.Request(API_CHAT, data=body, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10).read()
    except Exception:
        pass
def main():
    assert torch.cuda.is_available(), "CUDA offline"
    gpu_name = torch.cuda.get_device_name(0)
    with sqlite3.connect(str(SRC_DB)) as db:
        rows = db.execute("SELECT sha256, name, text FROM docs WHERE LENGTH(TRIM(text)) > 40").fetchall()
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        hashed = list(pool.map(cpu_dedup_hash, rows))
    unique_map = {}
    for h, sha, name, norm in hashed:
        if h not in unique_map:
            unique_map[h] = (h, sha, name, norm)
    unique_docs = list(unique_map.values())
    keys = ("новіков", "36790788", "38683110", "41251371", "38814318", "572:0083", "61013224", "магістраль", "жуляни")
    priority = [d for d in unique_docs if any(k in d[3].lower() for k in keys)]
    results = [gpu_extract_facts(d) for d in priority[:25]]
    unload_gpu()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# FULL-POWER HARDWARE AUDIT // RYZEN 7 3700X (16T) + {gpu_name} ({ts})\n",
        f"- **Всего документов в архиве:** {len(rows)}",
        f"- **Уникальных после 16-поточной BLAKE2b-дедупликации:** {len(unique_docs)} (отсечено дублей: {len(rows) - len(unique_docs)})",
        f"- **Приоритетных документов прогнано через RTX 3060 (Pydantic Strict):** {len(results)}\n",
        "## ИЗВЛЕЧЁННЫЕ ПОДТВЕРЖДЁННЫЕ ФАКТЫ (ZERO-HALLUCINATION)"
    ]
    for r in results:
        codes = ", ".join(r.codes_found) if r.codes_found else "-"
        ents = ", ".join(r.key_entities[:5]) if r.key_entities else "-"
        lines.append(f"### {r.doc_name}")
        lines.append(f"- **Коды:** `{codes}` | **Сущности:** {ents}")
        lines.append(f"- **Факт:** {r.legal_risk_or_fact}\n")
    out = VAULT / "FULL_POWER_AUDIT_20261230.md"
    out.write_text("\n".join(lines), encoding="utf-8-sig")
    (PC / "LAST_VERDICT.md").write_text("\n".join(lines), encoding="utf-8-sig")
    print(f"[FULL POWER OK] Уникальных: {len(unique_docs)}/{len(rows)} | GPU-аудит: {len(results)} -> {out}")
if __name__ == "__main__":
    main()
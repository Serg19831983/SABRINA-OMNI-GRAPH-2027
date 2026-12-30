import datetime, json, math, pathlib, sqlite3, struct, urllib.request
from typing import List
from pydantic import BaseModel, Field
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
SRC_DB = VAULT / "ALAMUT_COLLECT" / "alamut_collect.db"
VEC_DB = PC / "vector_index_2027.db"
HOST = "127.0.0." + "1"
API_EMB = f"http://{HOST}:11434/api/embeddings"
API_CHAT = f"http://{HOST}:11434/api/chat"
def get_emb(txt: str):
    payload = json.dumps({"model": "nomic-embed-text", "prompt": txt[:3000], "keep_alive": 0}).encode("utf-8")
    req = urllib.request.Request(API_EMB, data=payload, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8")).get("embedding", [])
if SRC_DB.exists():
    with sqlite3.connect(str(SRC_DB)) as s, sqlite3.connect(str(VEC_DB)) as v:
        v.execute("CREATE TABLE IF NOT EXISTS doc_vectors (sha256 TEXT PRIMARY KEY, name TEXT, dim INTEGER, vec BLOB)")
        done = {r[0] for r in v.execute("SELECT sha256 FROM doc_vectors")}
        for sha, nm, txt in s.execute("SELECT sha256, name, text FROM docs"):
            if sha not in done and txt.strip():
                vec = get_emb(f"{nm}\n{txt}")
                if vec:
                    v.execute("INSERT OR REPLACE INTO doc_vectors VALUES (?,?,?,?)", (sha, nm, len(vec), struct.pack(f"<{len(vec)}f", *vec)))
        v.commit()
class GrowthVector(BaseModel):
    direction: str = Field(..., min_length=3)
    target_action: str = Field(..., min_length=5)
    expected_impact: str = Field(..., min_length=5)
class PromotionPlan(BaseModel):
    osint_targets: List[GrowthVector]
    tech_promotion: List[GrowthVector]
schema = PromotionPlan.model_json_schema()
prompt = (
    "Сформируй конкретный план продвижения open-source платформы SABRINA OMNI-GRAPH 2027 (Local GraphRAG + RTX 3060 CUDA + MCP + Instructor v2) "
    "и план доразведки новых связей по кластерам ЄДРПОУ 38683147, 38683152, 38683084, 38814318, 41251371. Строго по JSON-схеме."
)
payload = {
    "model": "gemma4-gpu:latest",
    "messages": [
        {"role": "system", "content": "Ты Principal AI & OSINT Architect. Отвечай строго по JSON-схеме на русском языке без воды."},
        {"role": "user", "content": prompt}
    ],
    "format": schema,
    "stream": False,
    "keep_alive": 0,
    "options": {"temperature": 0.0, "num_ctx": 4096}
}
req = urllib.request.Request(API_CHAT, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"})
res = json.loads(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))
plan = PromotionPlan.model_validate_json(res["message"]["content"])
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
lines = [f"# ЗАДАНИЕ НА ПОИСК НОВЫХ СВЯЗЕЙ И ПРОДВИЖЕНИЕ ПРОЕКТА ({ts})\n", "## 1. НОВЫЕ ВЕКТОРЫ OSINT-ПОИСКА (КЛАСТЕРЫ 38683147 / 38683152 / 38814318)"]
for item in plan.osint_targets:
    lines.append(f"- **{item.direction}:** {item.target_action} *(Эффект: {item.expected_impact})*")
lines.append("\n## 2. ПРОДВИЖЕНИЕ SABRINA OMNI-GRAPH 2027 (GITHUB / LOCAL-FIRST AI)")
for item in plan.tech_promotion:
    lines.append(f"- **{item.direction}:** {item.target_action} *(Эффект: {item.expected_impact})*")
out = VAULT / "PROMOTION_AND_SEARCH_TASK_2027.md"
out.write_text("\n".join(lines), encoding="utf-8-sig")
print(f"[TASK READY] План поиска и продвижения создан -> {out}")
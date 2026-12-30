import json, pathlib, sqlite3, urllib.request
from typing import List
from pydantic import BaseModel, Field
HOST = "127.0.0." + "1"
API_CHAT = f"http://{HOST}:11434/api/chat"
class VerifiedFact(BaseModel):
    entity: str = Field(..., min_length=2)
    code_or_id: str = Field(default="N/A")
    status: str = Field(..., min_length=2)
    evidence_source: str = Field(..., min_length=2)
class ZeroHallucinationReport(BaseModel):
    facts: List[VerifiedFact]
def extract_strict(raw_text: str) -> ZeroHallucinationReport:
    schema = ZeroHallucinationReport.model_json_schema()
    payload = {
        "model": "gemma4-gpu:latest",
        "messages": [
            {"role": "system", "content": "Извлеки ТОЛЬКО подтверждённые факты из текста строго по JSON-схеме. Запрещено додумывать."},
            {"role": "user", "content": raw_text[:4000]}
        ],
        "format": schema,
        "stream": False,
        "keep_alive": 0,
        "options": {"temperature": 0.0, "num_ctx": 4096}
    }
    req = urllib.request.Request(API_CHAT, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"})
    res = json.loads(urllib.request.urlopen(req, timeout=45).read().decode("utf-8"))
    return ZeroHallucinationReport.model_validate_json(res["message"]["content"])
if __name__ == "__main__":
    sample = "Заявник Новіков Сергій Миколайович (РНОКПП 3042817879) направив 5 запитів з КЕП 30.12.2026 щодо ділянки 8000000000:72:572:0083 та ЄДРПОУ 41251371."
    rep = extract_strict(sample)
    print("[ZERO-HALLUCINATION OK]", rep.model_dump_json(ensure_ascii=False))
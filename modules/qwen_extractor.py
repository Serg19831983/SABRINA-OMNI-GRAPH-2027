import json, re, urllib.request
SYSTEM_PROMPT_2027 = (
    "Ты - точный аналитик графа связей. Извлеки из текста только фактические сущности и связи. "
    "Отвечай СТРОГО валидным JSON без markdown-обёрток по схеме: "
    '{"entities": [{"name": "Полное ФИО или название", "type": "person|company|vehicle|address", "code": "ЄДРПОУ или VIN или пусто"}], '
    '"relations": [{"source": "Имя1", "target": "Имя2", "label": "Керівник|Бенефіціар|Засновник|Власник|Контрагент|Пов\'язаний", "historical": false}]}. '
    "Запрещено выдумывать данные. Нормализуй организационно-правовые формы (ТОВ, ПП, ГО)."
)
def norm_name(s):
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r'["«»„"]', '"', s)
    return s[:140]
def extract_strict_qwen(text, model="qwen2.5:14b", host="127.0.0.1:11434"):
    payload = {
        "model": model,
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.05, "num_ctx": 8192},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT_2027},
            {"role": "user", "content": str(text)[:12000]}
        ]
    }
    req = urllib.request.Request(f"http://{host}/api/chat", data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw = json.loads(resp.read().decode("utf-8")).get("message", {}).get("content", "{}")
    data = json.loads(raw)
    ents, rels = list(), list()
    for e in data.get("entities") or list():
        nm = norm_name(e.get("name"))
        if len(nm) >= 2:
            tp = e.get("type") if e.get("type") in ("person", "company", "vehicle", "address") else "company"
            cd = re.sub(r"[^A-Za-z0-9]", "", str(e.get("code") or ""))
            ents.append({"name": nm, "type": tp, "code": cd})
    for r in data.get("relations") or list():
        s, t = norm_name(r.get("source")), norm_name(r.get("target"))
        if len(s) >= 2 and len(t) >= 2 and s != t:
            rels.append({"source": s, "target": t, "label": norm_name(r.get("label") or "Пов\'язаний"), "historical": bool(r.get("historical"))})
    return {"entities": ents, "relations": rels}

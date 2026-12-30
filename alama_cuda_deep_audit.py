import json, pathlib, sqlite3, time, urllib.request
import torch
t0 = time.time()
assert torch.cuda.is_available(), "CUDA недоступна!"
dev = torch.device("cuda:0")
gpu_name = torch.cuda.get_device_name(0)
print(f"[CUDA] Активен ускоритель: {gpu_name} | Ядра готовы к тензорным расчётам...")
DB = r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db"
OLLAMA = "http://127.0.0." + "1:11434"
conn = sqlite3.connect(DB)
entities = conn.execute("SELECT id, name, entity_type, COALESCE(code,'') FROM entities ORDER BY id").fetchall()
relations = conn.execute("SELECT source_id, target_id, label FROM relations").fetchall()
conn.close()
existing_pairs = {(s, t) for s, t, _ in relations} | {(t, s) for s, t, _ in relations}
vecs = []
for eid, name, etype, code in entities:
    blob = f"{name} ({etype}) {code}".strip()
    req = urllib.request.Request(f"{OLLAMA}/api/embeddings", data=json.dumps({"model": "nomic-embed-text", "prompt": blob}).encode("utf-8"), headers={"Content-Type": "application/json"})
    emb = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))["embedding"]
    vecs.append(emb)
T = torch.tensor(vecs, dtype=torch.float32, device=dev)
T = torch.nn.functional.normalize(T, p=2, dim=1)
sim_matrix = torch.matmul(T, T.T)
hidden_links = []
n = len(entities)
for i in range(n):
    for j in range(i + 1, n):
        score = float(sim_matrix[i, j].item())
        if score >= 0.72 and (entities[i][0], entities[j][0]) not in existing_pairs:
            hidden_links.append((score, entities[i][1], entities[j][1]))
hidden_links.sort(reverse=True)
top_hidden = "\n".join(f"- [{s:.3f}] {a} <--> {b}" for s, a, b in hidden_links[:20]) or "Скрытых дублей выше порога 0.72 не найдено."
print(f"[CUDA] Матрица {n}x{n} просчитана на {gpu_name}. Найдено скрытых латентных связей: {len(hidden_links)}")
graph_summary = "\n".join(f"[{eid}] {name} ({etype}) {code}" for eid, name, etype, code in entities)
rel_summary = "\n".join(f"{s} -> {t}: {lbl}" for s, t, lbl in relations)
prompt = f"""Ты - Главный Архивариус и OSINT-аудитор Алама. Выполни максимально глубокий перекрёстный аудит графа SABRINA OMNI-GRAPH 2027 на основе тензорного расчёта CUDA (RTX 3060).
Выдай структурированный отчёт без воды:
1. ТОП-5 скрытых рисков и бенефициарных цепочек (Жилянская 31, Жуляны, Одесский порт, ВП Новікова С.М.).
2. Разбор латентных CUDA-связей (почему эти узлы семантически близки и нужно ли их соединить).
3. Конкретный план юридических и технических действий.
Латентные CUDA-связи (косинусное сходство >= 0.72):
{top_hidden}
Узлы графа ({len(entities)}):
{graph_summary[:3500]}
Текущие рёбра ({len(relations)}):
{rel_summary[:3500]}"""
req_llm = urllib.request.Request(
    f"{OLLAMA}/api/generate",
    data=json.dumps({"model": "gemma4-gpu:latest", "prompt": prompt, "stream": False, "keep_alive": 0, "options": {"temperature": 0.15, "num_ctx": 8192}}, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)
verdict = json.loads(urllib.request.urlopen(req_llm, timeout=240).read().decode("utf-8")).get("response", "").strip()
out_file = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027" / "02_LEGAL_AND_OSINT" / "ALAMA_CUDA_DEEP_AUDIT_2027.md"
out_file.write_text(f"# ALAMA CUDA DEEP AUDIT 2027 ({gpu_name})\n\n## 1. Тензорный поиск скрытых связей (CUDA Matrix {n}x{n})\n{top_hidden}\n\n## 2. Глубокий вердикт Аламы\n{verdict}", encoding="utf-8")
print(f"[ALL GREEN] CUDA-аудит завершён за {round(time.time()-t0, 1)} сек! Отчёт: {out_file}")
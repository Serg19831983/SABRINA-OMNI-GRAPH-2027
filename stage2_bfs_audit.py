import collections, pathlib, sqlite3
DB = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db")
OUT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027" / "STAGE2_BFS_PATHS_2027.md"
with sqlite3.connect(str(DB)) as db:
    ents = {r[0]: r[1] for r in db.execute("SELECT id, name FROM entities")}
    rels = db.execute("SELECT source_id, target_id, label FROM relations").fetchall()
adj = collections.defaultdict(list)
for s, t, l in rels:
    if s in ents and t in ents:
        adj[s].append((t, l))
        adj[t].append((s, l))
def find_node(pat):
    for k, v in ents.items():
        if pat.lower() in v.lower():
            return k
    return None
def bfs(start, goal):
    if not start or not goal:
        return None
    q = collections.deque([[ (start, "START") ]])
    seen = {start}
    while q:
        path = q.popleft()
        curr = path[-1][0]
        if curr == goal:
            return path
        for nxt, lbl in adj[curr]:
            if nxt not in seen:
                seen.add(nxt)
                q.append(path + [(nxt, lbl)])
    return None
pairs = [
    ("Новіков Сергій Миколайович", "МАГІСТРАЛЬ"),
    ("Новіков Сергій Миколайович", "УКРБУДПОСТАЧСЕРВІС"),
    ("УКРБУДПОСТАЧСЕРВІС", "АЕРОПОРТ КИЇВ"),
    ("МЕГАПЕТ", "АЕРОПОРТ КИЇВ"),
    ("Жуляни", "АЕРОПОРТ КИЇВ"),
    ("61013224", "Новіков Сергій Миколайович")
]
lines = [f"# ЭТАП 2: СКВОЗНЫЕ ЦЕПОЧКИ И ПЕРЕСЕЧЕНИЯ BFS ({len(ents)} узлов / {len(rels)} связей)\n"]
for a_pat, b_pat in pairs:
    a, b = find_node(a_pat), find_node(b_pat)
    p = bfs(a, b)
    lines.append(f"## Маршрут: `{a_pat}` -> `{b_pat}`")
    if p:
        chain = " -> ".join(f"**{ents[nid]}** (`{lbl}`)" if lbl != "START" else f"**{ents[nid]}**" for nid, lbl in p)
        lines.append(f"- Длина: **{len(p)-1}** шагов | Цепочка: {chain}\n")
    else:
        lines.append("- Прямой связующий маршрут в текущих узлах пока не замкнут.\n")
OUT.write_text("\n".join(lines), encoding="utf-8-sig")
print(f"[STAGE-2 BFS OK] Маршруты рассчитаны -> {OUT}")
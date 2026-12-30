import datetime, html, pathlib, sqlite3
DB = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db")
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
DEADLINES = [
    ("Запит КМДА (Жуляни, Весняна 17)", "SENT 30.12.2026 | Дедлайн 5 р.дн.: 06.01.2027 | zem@kyivcity.gov.ua"),
    ("Запит ДПС (Жилянська, 31)", "SENT 30.12.2026 | Дедлайн 5 р.дн.: 06.01.2027 | kyiv.official@tax.gov.ua"),
    ("Заява Мін'юст ДВС (ЄРБ Новіков)", "SENT 30.12.2026 | Дедлайн 30 дн.: 29.01.2027 | callcentre@minjust.gov.ua"),
    ("Запит Мін'юст ЄДР (09.10.2024)", "SENT 30.12.2026 | Дедлайн 5 р.дн.: 06.01.2027 | callcentre@minjust.gov.ua"),
    ("Запит Мін'юст ЄДР №5 (Магістраль / Нова Оселя)", "SENT 30.12.2026 | Дедлайн 5 р.дн.: 06.01.2027 | callcentre@minjust.gov.ua"),
]
with sqlite3.connect(str(DB)) as db:
    e_cols = [r[1] for r in db.execute("PRAGMA table_info(entities)")]
    desc_col = next((c for c in ("description", "details", "info", "notes", "meta", "summary") if c in e_cols), None)
    for title, status_txt in DEADLINES:
        row = db.execute("SELECT id FROM entities WHERE name = ?", (title,)).fetchone()
        if row:
            if desc_col:
                db.execute(f"UPDATE entities SET {desc_col} = ? WHERE id = ?", (status_txt, row[0]))
        else:
            if desc_col:
                db.execute(f"INSERT INTO entities(name, entity_type, {desc_col}) VALUES(?,?,?)", (title, "doc", status_txt))
            else:
                db.execute("INSERT INTO entities(name, entity_type) VALUES(?,?)", (title, "doc"))
    db.commit()
    ents = db.execute(f"SELECT id, name, entity_type, COALESCE({desc_col}, '') FROM entities ORDER BY id").fetchall() if desc_col else [(r[0], r[1], r[2], "") for r in db.execute("SELECT id, name, entity_type FROM entities ORDER BY id").fetchall()]
    rels = db.execute("SELECT source_id, target_id, label, COALESCE(source_ref, '') FROM relations ORDER BY id").fetchall()
dl_lines = ["# КОНТРОЛЬ СТРОКІВ ВІДПОВІДЕЙ ДЕРЖОРГАНІВ (ОНОВЛЕНО 30.12.2026)\n"]
for title, status_txt in DEADLINES:
    dl_lines.append(f"- **{title}** -> `{status_txt}`")
(VAULT / "01_DEADLINE_CONTROL_2027.md").write_text("\n".join(dl_lines), encoding="utf-8-sig")
ent_map = {r[0]: r[1] for r in ents}
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
rows_e = "\n".join(f"<tr><td>{r[0]}</td><td><b>{html.escape(str(r[1]))}</b></td><td>{html.escape(str(r[2]))}</td><td>{html.escape(str(r[3]))}</td></tr>" for r in ents)
rows_r = "\n".join(f"<tr><td>{html.escape(ent_map.get(s, str(s)))}</td><td><code>{html.escape(str(l))}</code></td><td>{html.escape(ent_map.get(t, str(t)))}</td><td>{html.escape(str(ref))}</td></tr>" for s, t, l, ref in rels)
atlas_html = f"""<!DOCTYPE html><html lang="uk"><head><meta charset="UTF-8"><title>ALAMA APEX ATLAS 2027 ({len(ents)}/{len(rels)})</title>
<style>body{{background:#060913;color:#e2e8f0;font-family:'Segoe UI',sans-serif;padding:24px}}h1,h2{{color:#38bdf8}}.kpi{{display:flex;gap:16px;margin:16px 0}}.card{{background:#0f172a;border:1px solid #1e293b;border-radius:8px;padding:12px 20px}}.card b{{font-size:20px;color:#34d399;display:block}}input{{width:100%;max-width:520px;padding:10px;background:#0f172a;border:1px solid #38bdf8;color:#fff;border-radius:6px;margin-bottom:16px}}table{{width:100%;border-collapse:collapse;background:#0f172a;font-size:13px}}th,td{{border:1px solid #1e293b;padding:8px;text-align:left}}th{{background:#1e293b;color:#38bdf8;position:sticky;top:0}}code{{color:#fbbf24}}</style></head>
<body><h1>SABRINA OMNI-GRAPH 2027 // APEX ATLAS ({ts})</h1>
<div class="kpi"><div class="card"><span>Узлов в графе</span><b>{len(ents)}</b></div><div class="card"><span>Связей в графе</span><b>{len(rels)}</b></div><div class="card"><span>Статус 5 запросов</span><b>SENT 30.12.2026 (Контроль: 06.01 / 29.01.2027)</b></div></div>
<input id="q" placeholder="Фильтр по ФИО, ЄДРПОУ, кадастру, ВП, SENT..." oninput="const v=this.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(tr=>tr.style.display=tr.innerText.toLowerCase().includes(v)?'':'none')">
<h2>1. РЕЕСТР УЗЛОВ ({len(ents)})</h2><table><thead><tr><th>ID</th><th>Объект</th><th>Тип</th><th>Метаданные и Статус</th></tr></thead><tbody>{rows_e}</tbody></table>
<h2>2. РЕЕСТР СВЯЗЕЙ ({len(rels)})</h2><table><thead><tr><th>Источник</th><th>Связь</th><th>Цель</th><th>Референс</th></tr></thead><tbody>{rows_r}</tbody></table></body></html>"""
(VAULT / "ALAMA_INTERACTIVE_ATLAS_2027.html").write_text(atlas_html, encoding="utf-8-sig")
print(f"[SENT 30.12.2026 OK] Отметки отправки и дедлайны 06.01 / 29.01.2027 зафиксированы! Узлов: {len(ents)} / Связей: {len(rels)}")
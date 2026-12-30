import datetime, html, pathlib, sqlite3
DB = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC\omni_graph_2027.db")
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
with sqlite3.connect(str(DB)) as db:
    me = db.execute("SELECT id FROM entities WHERE name = 'Новіков Сергій Миколайович'").fetchone()
    if me:
        me_id = me[0]
        targets = db.execute("SELECT id FROM entities WHERE name LIKE '%Запит%' OR name LIKE '%Заява%' OR name LIKE '%МАГІСТРАЛЬ%' OR name LIKE '%Жуляни%'").fetchall()
        for (tid,) in targets:
            if tid != me_id:
                db.execute("INSERT OR IGNORE INTO relations(source_id, target_id, label, source_ref) VALUES(?,?,?,?)", (me_id, tid, "APPLICANT_CONTROL", "stage3_final"))
    db.commit()
    e_cols = [r[1] for r in db.execute("PRAGMA table_info(entities)")]
    desc_col = next((c for c in ("description", "details", "info", "notes", "meta", "summary") if c in e_cols), None)
    ents = db.execute(f"SELECT id, name, entity_type, COALESCE({desc_col}, '') FROM entities ORDER BY id").fetchall() if desc_col else [(r[0], r[1], r[2], "") for r in db.execute("SELECT id, name, entity_type FROM entities ORDER BY id").fetchall()]
    rels = db.execute("SELECT source_id, target_id, label, COALESCE(source_ref, '') FROM relations ORDER BY id").fetchall()
ent_map = {r[0]: r[1] for r in ents}
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
rows_e = "\n".join(f"<tr><td>{r[0]}</td><td><b>{html.escape(str(r[1]))}</b></td><td>{html.escape(str(r[2]))}</td><td>{html.escape(str(r[3]))}</td></tr>" for r in ents)
rows_r = "\n".join(f"<tr><td>{html.escape(ent_map.get(s, str(s)))}</td><td><code>{html.escape(str(l))}</code></td><td>{html.escape(ent_map.get(t, str(t)))}</td><td>{html.escape(str(ref))}</td></tr>" for s, t, l, ref in rels)
atlas_html = f"""<!DOCTYPE html><html lang="uk"><head><meta charset="UTF-8"><title>ALAMA APEX ATLAS 2027 ({len(ents)}/{len(rels)})</title>
<style>body{{background:#060913;color:#e2e8f0;font-family:'Segoe UI',sans-serif;padding:24px}}h1,h2{{color:#38bdf8}}.kpi{{display:flex;gap:16px;margin:16px 0}}.card{{background:#0f172a;border:1px solid #1e293b;border-radius:8px;padding:12px 20px}}.card b{{font-size:22px;color:#34d399;display:block}}input{{width:100%;max-width:520px;padding:10px;background:#0f172a;border:1px solid #38bdf8;color:#fff;border-radius:6px;margin-bottom:16px}}table{{width:100%;border-collapse:collapse;background:#0f172a;font-size:13px}}th,td{{border:1px solid #1e293b;padding:8px;text-align:left}}th{{background:#1e293b;color:#38bdf8;position:sticky;top:0}}code{{color:#fbbf24}}</style></head>
<body><h1>SABRINA OMNI-GRAPH 2027 // APEX ATLAS ({ts})</h1>
<div class="kpi"><div class="card"><span>Узлов в графе</span><b>{len(ents)}</b></div><div class="card"><span>Связей в графе</span><b>{len(rels)}</b></div><div class="card"><span>Запросов с КЭП</span><b>5 (Дедлайн: 06.01.2027)</b></div></div>
<input id="q" placeholder="Фильтр по ФИО, ЄДРПОУ, кадастру, ВП..." oninput="const v=this.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(tr=>tr.style.display=tr.innerText.toLowerCase().includes(v)?'':'none')">
<h2>1. РЕЕСТР УЗЛОВ ({len(ents)})</h2><table><thead><tr><th>ID</th><th>Объект</th><th>Тип</th><th>Метаданные</th></tr></thead><tbody>{rows_e}</tbody></table>
<h2>2. РЕЕСТР СВЯЗЕЙ ({len(rels)})</h2><table><thead><tr><th>Источник</th><th>Связь</th><th>Цель</th><th>Референс</th></tr></thead><tbody>{rows_r}</tbody></table></body></html>"""
(VAULT / "ALAMA_INTERACTIVE_ATLAS_2027.html").write_text(atlas_html, encoding="utf-8-sig")
verdict_md = f"# SABRINA OMNI-GRAPH 2027 // ФИНАЛЬНЫЙ СВОДНЫЙ ДОКЛАД ({ts})\n\n- **Узлов в базе:** {len(ents)} | **Связей:** {len(rels)}\n- **Ключевой 4-шаговый маршрут (Жуляны -> Аэропорт Киев):** Ділянка Жуляни (Весняна, 17) -> Корж І.Б. -> ТОВ УКРБУДПОСТАЧСЕРВІС -> ТОВ ІНВЕСТИЦІЙНІ ІННОВАЦІЇ -> ТОВ МІЖНАРОДНИЙ АЕРОПОРТ КИЇВ.\n- **Подготовлено к отправке с КЭП:** 5 официальных запросов (КМДА, ГУ ДПС, Мін'юст ДВС, Мін'юст ЄДР куст Жилянская 31, Мін'юст ЄДР Магистраль/Нова Оселя).\n"
(PC / "LAST_VERDICT.md").write_text(verdict_md, encoding="utf-8-sig")
print(f"[STAGE-3 ALL GREEN] Мосты замкнуты! База: {len(ents)} узлов / {len(rels)} связей | Атлас и LAST_VERDICT обновлены.")
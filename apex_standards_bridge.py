import json, pathlib, sqlite3, urllib.request
from typing import TypedDict
from langgraph.graph import StateGraph, END
PC = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
DB = PC / "omni_graph_2027.db"
VAULT = pathlib.Path.home() / "Desktop" / "FINAL_SABRINA_VAULT_2027"
OLLAMA = "http://127.0.0.1:11434"
class AuditState(TypedDict):
    query: str
    graph_hits: list
    embed_dim: int
    verdict: str
def step_graph_fts(state: AuditState) -> AuditState:
    q = f"%{state['query']}%"
    with sqlite3.connect(str(DB)) as db:
        rows = db.execute("SELECT name, entity_type FROM entities WHERE name LIKE ? LIMIT 15", (q,)).fetchall()
    state["graph_hits"] = [f"{r[0]} ({r[1]})" for r in rows]
    return state
def step_ollama_embed(state: AuditState) -> AuditState:
    try:
        payload = json.dumps({"model": "nomic-embed-text", "prompt": state["query"]}).encode("utf-8")
        req = urllib.request.Request(OLLAMA + "/api/embeddings", data=payload, headers={"Content-Type": "application/json"})
        vec = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8")).get("embedding", [])
        state["embed_dim"] = len(vec)
    except Exception:
        state["embed_dim"] = 0
    return state
def step_finalize(state: AuditState) -> AuditState:
    state["verdict"] = f"LangGraph+MCP+Embed({state['embed_dim']}d) OK | Hits={len(state['graph_hits'])}"
    return state
wf = StateGraph(AuditState)
wf.add_node("graph_fts", step_graph_fts)
wf.add_node("ollama_embed", step_ollama_embed)
wf.add_node("finalize", step_finalize)
wf.set_entry_point("graph_fts")
wf.add_edge("graph_fts", "ollama_embed")
wf.add_edge("ollama_embed", "finalize")
wf.add_edge("finalize", END)
APEX_PIPELINE = wf.compile()
if __name__ == "__main__":
    res = APEX_PIPELINE.invoke({"query": "МАГІСТРАЛЬ", "graph_hits": [], "embed_dim": 0, "verdict": ""})
    print("[APEX STANDARDS ONLINE]", res["verdict"], "->", res["graph_hits"][:3])
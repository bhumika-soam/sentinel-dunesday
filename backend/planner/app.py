import networkx as nx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

class Req(BaseModel):
    topology: dict                 # {nodes:[id], links:[[a,b]], services:[[from,to]]}
    suspects: list[str] = []       # highest risk first
    disputed_links: list[list[str]] = []
    cut_links: list[list[str]] = []

def paths(g, services):
    out = []
    for a, b in services:
        up = nx.has_path(g, a, b)
        out.append({"from": a, "to": b, "up": up, "path": nx.shortest_path(g, a, b) if up else []})
    return out

def recommend(r: Req):
    g = nx.Graph(r.topology["links"])
    g.add_nodes_from(r.topology["nodes"])
    g.remove_edges_from(r.cut_links)
    services, recs = r.topology["services"], []
    if r.suspects:
        n = r.suspects[0]
        links = list(g.edges(n))
        bad = [l for l in r.disputed_links if n in l and g.has_edge(*l)]
        for action, cut, stopped in [
            ("isolate", links, 1.0), ("block_commands", [], 0.8),
            ("cut_links", bad, len(bad) / max(len(links), 1)), ("monitor", [], 0.0)]:
            h = g.copy(); h.remove_edges_from(cut)
            p = paths(h, services)
            kept = sum(s["up"] for s in p) / max(len(p), 1)
            recs.append({"action": action, "node": n, "threat_stopped": round(stopped, 2),
                         "services_kept": round(kept, 2), "score": round(0.6*stopped + 0.4*kept, 2),
                         "lost": [f'{s["from"]}-{s["to"]}' for s in p if not s["up"]]})
        recs.sort(key=lambda x: -x["score"])
    return {"recommendations": recs, "services": paths(g, services)}

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.post("/plan")
def plan(r: Req):
    return recommend(r)

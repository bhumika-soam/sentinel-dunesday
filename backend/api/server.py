"""Engine server:  uvicorn api.server:app --app-dir backend --port 8000"""
import asyncio
import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from detect.model import AnomalyModel

from .engine import Engine
from .store import Store

TOPOLOGY = Path(__file__).parents[2] / "contracts" / "topology.json"
TICK_SECONDS = 1.0


class RunRequest(BaseModel):
    scenario: Literal["clean", "stealth", "loud", "framing", "collusion", "risky"]
    target: Literal["N1", "N2", "N3", "N4", "N5", "N6", "N7", "N8"] | None = None
    seed: int = 0


class Approval(BaseModel):
    action: Literal["isolate", "block_commands", "cut_links", "monitor"]
    node: Literal["N1", "N2", "N3", "N4", "N5", "N6", "N7", "N8"]


clients: set[WebSocket] = set()
state: dict = {}


async def ticker():
    while True:
        state["snapshot"] = state["engine"].tick()
        for ws in list(clients):
            try:
                await ws.send_json(state["snapshot"])
            except Exception:
                clients.discard(ws)
        await asyncio.sleep(TICK_SECONDS)


@asynccontextmanager
async def lifespan(app):
    state["engine"] = Engine(AnomalyModel(), Store())
    task = asyncio.create_task(ticker())
    yield
    task.cancel()


app = FastAPI(lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


@app.get("/topology")
async def topology():
    return json.loads(TOPOLOGY.read_text())


@app.post("/run")
async def run(req: RunRequest):
    try:
        state["engine"].run(req.scenario, req.target, req.seed)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}


@app.post("/approve")
async def approve(req: Approval):
    try:
        state["engine"].approve(req.action, req.node)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}


@app.post("/reset")
async def reset():
    state["engine"].run()
    return {"ok": True}


@app.websocket("/ws")
async def feed(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        clients.discard(ws)

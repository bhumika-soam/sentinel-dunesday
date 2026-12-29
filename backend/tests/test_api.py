import pytest
from fastapi.testclient import TestClient

from api import server
from api.engine import Engine
from detect.model import AnomalyModel


@pytest.fixture(scope="module")
def model():
    return AnomalyModel()


def play(engine, ticks=45):
    return [engine.tick() for _ in range(ticks)][-1]


def status(snap):
    return {n["id"]: n["status"] for n in snap["nodes"]}


@pytest.mark.parametrize("action,cut", [("isolate", 6), ("block_commands", 0)])
def test_approve_contains_and_stays_quiet(model, action, cut):
    engine = Engine(model)
    engine.run("stealth", "N5", seed=2)
    assert status(play(engine))["N5"] == "compromised"
    engine.approve(action, "N5")
    after = play(engine)
    assert status(after)["N5"] == "contained"
    assert sum(l["state"] == "cut" for l in after["links"]) == cut
    assert not [l for l in after["links"] if l["state"] == "disputed"]
    assert "compromised" not in status(after).values()


def test_risky_defaults_to_n6(model):
    engine = Engine(model)
    engine.run("risky", seed=2)
    assert status(play(engine))["N6"] == "compromised"


def test_collusion_second_node_still_found_after_first_is_isolated(model):
    engine = Engine(model)
    engine.run("collusion", "N5", seed=2)
    play(engine)
    engine.approve("isolate", "N5")
    assert status(play(engine))["N2"] == "compromised"


def test_http_and_websocket(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(server, "TICK_SECONDS", 0.01)
    with TestClient(server.app) as client:
        assert len(client.get("/topology").json()["links"]) == 13
        assert client.post("/run", json={"scenario": "stealth", "target": "N5", "seed": 2}).is_success
        assert client.post("/run", json={"scenario": "nope"}).status_code == 422
        assert client.post("/run", json={"scenario": "loud"}).status_code == 400
        with client.websocket_connect("/ws") as ws:
            assert len(ws.receive_json()["nodes"]) == 8
        assert client.post("/reset").is_success

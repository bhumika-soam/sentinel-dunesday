import json, pathlib
from app import Req, recommend
T = json.loads((pathlib.Path(__file__).parents[2] / "frontend/src/topology.json").read_text())

def best(n):
    return recommend(Req(topology=T, suspects=[n]))["recommendations"][0]

def test_n5_isolate():
    assert (best("N5")["action"], best("N5")["score"]) == ("isolate", 1.0)

def test_n6_block():
    assert (best("N6")["action"], best("N6")["score"]) == ("block_commands", 0.88)

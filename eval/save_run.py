"""Save a real run for replay:  python eval/save_run.py stealth N5"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from api.engine import Engine  # noqa: E402
from detect.model import AnomalyModel  # noqa: E402

scenario = sys.argv[1]
target = sys.argv[2] if len(sys.argv) > 2 else None
engine = Engine(AnomalyModel())
engine.run(scenario, target, seed=2)
out = Path(__file__).with_name(f"run_{scenario}_{target or 'none'}.json")
out.write_text(json.dumps([engine.tick() for _ in range(45)]))
print("saved", out)

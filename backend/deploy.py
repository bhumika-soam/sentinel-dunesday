"""One service for hosting: engine, planner and built dashboard."""
import sys
from pathlib import Path

from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend" / "planner"))

from api import server  # noqa: E402
from app import plan  # noqa: E402  (backend/planner/app.py)

server.Store = lambda: None  # no database when hosted, so memory and disk don't grow
app = server.app
app.add_api_route("/plan", plan, methods=["POST"])
app.mount("/", StaticFiles(directory=ROOT / "frontend" / "dist", html=True))  # keep last

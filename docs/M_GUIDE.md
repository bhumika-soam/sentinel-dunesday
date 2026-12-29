# M's guide: now to Day 3 evening

## Where files go
Unzip into the root of the `sentinel-dunesday` repository B creates. Folders already match.
- `backend/planner/` planner service and tests
- `frontend/` landing page and console (`#console`)
- `docs/M_GUIDE.md` this file
Also copy `frontend/src/samples.json` and `topology.json` into `contracts/`.

Install first: Python 3.11+, Node 20+, Git.

## Day 1
1. Confirm your registration and the dates with the organisers.
2. `git clone <repo url>`, `cd sentinel-dunesday`, `git checkout -b m/dashboard`, unzip here.
3. `cd frontend && npm install && npm run dev`, then open http://localhost:5173.
4. Send B the message below.
5. Read `topology.json` and `samples.json` until you can explain every field.
6. Commit and push.

## Day 2
1. `cd backend/planner`
2. `python -m venv .venv`; activate (Windows `.venv\Scripts\activate`, Mac/Linux `source .venv/bin/activate`)
3. `pip install -r requirements.txt`
4. `python -m pytest` (expect 2 passed)
5. `uvicorn app:app --port 8001` and leave it running.
6. In the console click compromised: isolate N5 should score 1. Approve twice; services should stay up.
7. Read `app.py` line by line. Change a weight, run tests, see what breaks, undo.
8. Write `docs/dashboard.md` in your words. Commit and push.

## Day 3
1. Read `Console.jsx`, then `Landing.jsx`.
2. Check a narrow phone width, keyboard Tab, and reduced motion.
3. Put the repo issues URL in `frontend/public/.well-known/security.txt`.
4. `npm run build` must pass. Commit, push, open a pull request.
5. Evening, with B: start B's engine on 8000, your planner on 8001 and the frontend. Click REPLAY to switch to LIVE.
6. Test stealth on N5 (contain), framing on N5 (nobody isolated), risky on N6 (block commands).

## Send B this
- Server on port 8000 with CORS allowed for http://localhost:5173
- GET /topology, POST /run {scenario,target,seed}, POST /approve {action,node}, POST /reset
- WebSocket /ws sends one snapshot per tick, shaped like contracts/samples.json
- scenario names: clean, stealth, loud, framing, collusion, risky
- Node ids and links must match contracts/topology.json

## Notes
- Threat stopped for cut_links = disputed links / all links of that node.
- The graph is drawn in SVG, so change "Cytoscape.js" to "SVG" on slide 5.
- Matrix rows are design targets. Set RESULTS in Landing.jsx only from B's measured numbers.

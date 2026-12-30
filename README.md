# Sentinel

**Live demo:** https://sentinel-dunesday.onrender.com/ (click REPLAY to switch to the live engine)

**Demo video (2 minutes):** https://drive.google.com/file/d/1M496aVaQYHXVCYogl4ChG2UT30aR85vS/view?usp=sharing

**When one machine in a network is lying about itself, Sentinel finds it by asking the machines it talked to, then recommends the safest way to cut it off.**

Team Pistashew · Dunesday, Track 1: Project Doomsday

> Sentinel is a simulation and hackathon prototype, not a production security tool.

## The problem

An attacker who takes over a node also controls that node's logs. The node keeps reporting that everything is fine, and cutting off the wrong node can take healthy services down with it.

## The idea

Every message has two ends. The sender records "I sent it" and the receiver records "I got it". An attacker on one node can rewrite its own half, but not the halves held by its neighbours.

**One clash is a dispute. Many witnesses make a verdict.**

## How it works

```mermaid
flowchart LR
  S[Simulator<br>8-node grid] -->|records| D[Witness engine<br>+ Isolation Forest]
  D -->|snapshot each second| UI[Dashboard]
  UI -->|suspects| P[Response planner]
  P -->|ranked actions| UI
  UI -->|operator approves| S
```

1. **Watch:** the simulator sends messages, and both ends record them. About 1% of records are lost, as in real logs.
2. **Cross-examine:** clashes are GHOST (claimed but never sent), HIDDEN (sent but not admitted) or ALTERED (details differ).
3. **Second opinion:** an Isolation Forest, trained only on clean traffic, spots unusual behaviour. For each node, over 10 ticks, it looks at messages sent, different neighbours contacted, share of commands, average message size and failed logins.
4. **Explain:** every verdict shows the records that clash.
5. **Plan:** responses are ranked by threat stopped and critical services kept.
6. **Act:** nothing happens until the operator approves.

The detector sees only records. It is never told which node was attacked.

### Verdict rule

- It looks at the last 30 ticks and waits 3 ticks before judging a message.
- A neighbour is a witness when the pair has at least 3 clashes, making up at least 10% of their messages. The share is the clashing messages divided by all messages between those two nodes, in both directions, over the judged window.
- `risk = 100 × (0.75 × min(1, witnesses / 3) + 0.25 × anomaly)`
- **Red:** 2 or more witnesses and risk of 55 or more. **Amber:** 1 witness. **Yellow:** no witnesses but unusual behaviour for 5 seconds in a row. **Grey:** healthy.

## Screenshots

![Stealth attack on N5](docs/stealth.png)

![Framing attempt](docs/framing.png)

![Risky cut on N6](docs/risky.png)

## Run it locally

You need Python 3.11+ and Node 20+. Run these from the project folder.

```bash
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# macOS / Linux:       source .venv/bin/activate
pip install -r backend/requirements.txt -r backend/planner/requirements.txt
```

Then use three terminals, with the virtual environment active in the first two.

```bash
# 1. Engine, from the project folder
uvicorn api.server:app --app-dir backend --port 8000

# 2. Planner
cd backend/planner
uvicorn app:app --port 8001

# 3. Dashboard
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173/>, go to console, click the **REPLAY** button to switch to the live engine, pick a scenario and target, and click **Run**.

## Scenarios

| Scenario | What happens | Expected result |
| --- | --- | --- |
| clean | Normal traffic | No red nodes |
| stealth (try N5) | The target hides real commands and logs fake ones | Target turns red |
| loud | The target floods the network, with honest logs | Target turns yellow |
| framing (N5) | N5 forges records about N2 | Amber link, nobody isolated |
| collusion (N5) | N5 and N2 lie together | Usually both found |
| risky (N6) | A hijack where isolating would cut off N8 | Block commands ranks first |

## Results

60 runs per scenario with random targets (including N8), on seeds 1000–1059. Reproduce with `python eval/run.py`.

Each run lasts 45 ticks and attacks start at tick 10. Attackers caught are counted at tick 45. Initial tuning used seeds below 1000. The model alone flags a node when its behaviour is more unusual than 98% of clean training windows, with no witness check and no waiting period.

The 5-tick wait for yellow was chosen after seeing results on seeds 1000–1059, so the loud result below is not from unseen data. A check of loud runs on fresh seeds 2000–2059 gave 28 of 60.

| Scenario | Method | Attackers caught | Runs with an honest node flagged at any time |
| --- | --- | --- | --- |
| Clean | Sentinel | n/a | 0 of 60 |
| Clean | Model alone | n/a | 59 of 60 |
| Stealth | Sentinel | 82% | 0 of 60 |
| Stealth | Model alone | 100% | 60 of 60 |
| Loud | Sentinel | 100% | 33 of 60 |
| Loud | Model alone | 100% | 59 of 60 |
| Framing | Sentinel | n/a | 2 of 60 |
| Framing | Model alone | n/a | 60 of 60 |
| Collusion | Sentinel | 78% | 18 of 60 |
| Collusion | Model alone | 94% | 60 of 60 |

"Flagged" means red for Sentinel (red or yellow in loud runs), and unusual for the model alone. The full table is in [eval/results.md](eval/results.md).

Where the model alone catches more attackers, it also accuses honest nodes far more often.

## Limits

- A node with one neighbour (N8) cannot be convicted by witnesses. All 11 missed stealth attacks were on N8.
- Liars who share most of their neighbours can be missed, or an innocent node can be accused.
- In loud attacks, an honest node still turns yellow at some point in many runs (33 of 60).
- The wait before yellow reduces false flags but also delays flagging a loud attacker.
- It assumes witnesses are independent. Neighbours that lie together can mislead it.
- It assumes each node's records reach Sentinel separately, so one node cannot edit another's.
- The traffic is simulated. A real network would need signed records and handling for clock differences.

## Tests

```bash
pytest                              # engine and server
cd backend/planner && pytest        # planner
```

## Project layout

| Folder | Contents |
| --- | --- |
| `backend/sim` | Network, traffic and attack scenarios |
| `backend/detect` | Clash finder, anomaly model and verdicts |
| `backend/api` | Server, WebSocket and SQLite log |
| `backend/planner` | Response planner |
| `frontend` | Landing page and operator console |
| `contracts` | Data shapes shared by both halves |
| `eval` | Measurements |

## Team

- **Bhumika Soam:** simulator, detection engine, server and evaluation
- **Mahi Garg:** response planner, dashboard and presentation

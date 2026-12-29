# Sentinel: planner and dashboard

## What this half does
It takes the detection engine's verdict, ranks possible responses and shows everything to the operator. It does not detect attacks itself.

## Parts
- `backend/planner/app.py`: planner service, port 8001, `POST /plan`
- `backend/planner/test_app.py`: tests for the N5 and N6 cases
- `frontend/src/Landing.jsx`: landing page
- `frontend/src/Console.jsx`: operator console at `#console`

## Run it
1. In `backend/planner`: `pip install -r requirements.txt`, then `uvicorn app:app --port 8001`
2. In `frontend`: `npm install`, then `npm run dev`

## Planner input and output
Input: `topology`, `suspects` (highest risk first), `disputed_links`, `cut_links`.
Output: `recommendations` (best first) and `services` (which critical paths are up now).

## Responses
| Action | Threat stopped | Links removed in the trial |
| --- | --- | --- |
| isolate | 1.0 | All of the suspect's links |
| block_commands | 0.8 | None |
| cut_links | disputed links / all links of the node | Disputed links |
| monitor | 0 | None |

`score = 0.6 × threat stopped + 0.4 × share of critical services still connected`

The 0.8 and the two weights are our design choices, not measured values.

## Examples
- N5 isolated: the ring keeps all services up, score 1.00.
- N6 isolated: N8 is cut off, 3 of 5 services remain, score 0.84. Blocking commands scores 0.88, so it ranks first.

## Console modes
- **Replay:** hand-written sample data. It is not live detection. Only the N5 isolation can be approved.
- **Live:** snapshots from the engine on port 8000. Approving sends the action and node to it.

## Limits
- Plans for one suspect at a time, the highest risk one.
- Treats all five critical services as equally important.
- Does not model traffic load on the new paths.

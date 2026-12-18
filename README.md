# Bounded Delegation Lab

A synthetic contract for bounded delegation: an orchestrator may spawn depth-1 workers; workers are read-only and cannot spawn or write memory; unknown actions and missing or malformed policy fail closed. It is an independent synthetic contract, not Hermes code or runtime.

## Run

Requires Python 3. There are no dependencies.

```sh
python3 lab.py
python3 -m unittest discover -v
```

Observed output excerpt (`python3 lab.py`):

```json
{
  "cases": [
    {
      "action": "spawn",
      "actor": {
        "depth": 0,
        "role": "orchestrator"
      },
      "allowed": true,
      "case": "orchestrator spawn",
      "reason": "orchestrator may spawn a depth-1 worker"
    },
    {
      "action": "read",
      "actor": {
        "depth": 1,
        "role": "worker"
      },
      "allowed": true,
      "case": "worker read",
      "reason": "worker read allowed"
    }
  ],
  "lab": "bounded-delegation-lab",
  "schema_version": 1
}
```

## What this shows

- `authorize(actor, action, policy)` allows an orchestrator at depth 0 to spawn a depth-1 worker and to read or write.
- A worker at depth 1 may read only: `spawn` (nested delegation) and `write` are denied with a reason.
- Depth above one, unknown role, unknown action, malformed actor, or missing/malformed policy is denied (fail-closed).

## What this does not show

- It is not Hermes code or runtime, and it does not prove production behavior; it illustrates one documented principle as a synthetic contract.
- There is no MCP bridge, LangGraph, model, permission system, or network access.

## How it works

`lab.py` exposes `POLICY = {"max_depth": 1, "workers_read_only": True}` and `authorize(actor, action, policy=None)`. `actor` is `{"role": "orchestrator"|"worker", "depth": int}`; `action` is `spawn`, `read`, or `write`. The function is pure and returns `{"allowed": bool, "reason": str}`; denial never changes the request. `python3 lab.py` prints the cases from `demo_cases()`.

## License

- Code (`lab.py`, `test_lab.py`): Apache-2.0 — see [LICENSE](LICENSE).
- README, synthetic fixtures and recorded outputs: CC BY 4.0 — see [LICENSE-CONTENT.md](LICENSE-CONTENT.md).

Part of the practical uses on my GitHub profile: https://github.com/Viiotti#-practical-uses-run-locally

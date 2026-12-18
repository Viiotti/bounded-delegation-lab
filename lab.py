"""Synthetic bounded-delegation contract: offline, stdlib only."""
import json

ACTIONS = ("spawn", "read", "write")
ROLES = ("orchestrator", "worker")
POLICY = {"max_depth": 1, "workers_read_only": True}


def _deny(reason):
    return {"allowed": False, "reason": reason}


def _allow(reason):
    return {"allowed": True, "reason": reason}


def authorize(actor, action, policy=None):
    """Return {"allowed": bool, "reason": str} for one actor/action request."""
    if not isinstance(policy, dict):
        return _deny("missing or malformed policy")
    max_depth = policy.get("max_depth")
    if not isinstance(max_depth, int) or isinstance(max_depth, bool) or max_depth != 1:
        return _deny("unsupported max_depth policy")
    if policy.get("workers_read_only") is not True:
        return _deny("unsupported workers_read_only policy")
    if not isinstance(actor, dict):
        return _deny("malformed actor")
    role = actor.get("role")
    depth = actor.get("depth")
    if role not in ROLES:
        return _deny("unknown role")
    if not isinstance(depth, int) or isinstance(depth, bool) or depth < 0:
        return _deny("malformed depth")
    if depth > max_depth:
        return _deny("depth limit exceeded")
    if action not in ACTIONS:
        return _deny("unknown action")
    if role == "worker":
        if depth != 1:
            return _deny("worker must be at depth 1")
        if action == "read":
            return _allow("worker read allowed")
        return _deny("worker is read-only: cannot spawn or write")
    if depth != 0:
        return _deny("orchestrator must be at depth 0")
    if action == "read":
        return _allow("orchestrator read allowed")
    if action == "write":
        return _allow("orchestrator write allowed")
    return _allow("orchestrator may spawn a depth-1 worker")


def demo_cases():
    return [
        ("orchestrator spawn", {"role": "orchestrator", "depth": 0}, "spawn", POLICY),
        ("worker read", {"role": "worker", "depth": 1}, "read", POLICY),
        ("worker spawn", {"role": "worker", "depth": 1}, "spawn", POLICY),
        ("worker write", {"role": "worker", "depth": 1}, "write", POLICY),
        ("depth above one", {"role": "worker", "depth": 2}, "read", POLICY),
        ("unknown action", {"role": "worker", "depth": 1}, "delete", POLICY),
        ("missing policy", {"role": "worker", "depth": 1}, "read", None),
    ]


def main():
    report = {
        "schema_version": 1,
        "lab": "bounded-delegation-lab",
        "cases": [
            {
                "case": name,
                "actor": actor,
                "action": action,
                **authorize(actor, action, policy),
            }
            for name, actor, action, policy in demo_cases()
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

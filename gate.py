"""Action policy gate for AI-generated automations.

An automation is a list of steps an AI wrote (e.g. "read CRM", "send email", "delete rows").
Before it runs, every step is classified by its side effects and checked against the policy
and the permissions of the user who triggered it. Reads run freely; writes need the user's
permission; destructive or external steps pause for a human approval."""
import json

READ, WRITE, EXTERNAL, DESTRUCTIVE = "read", "write", "external", "destructive"
RANK = {READ: 0, WRITE: 1, EXTERNAL: 2, DESTRUCTIVE: 3}
VERBS = {
    "get": READ, "list": READ, "search": READ, "read": READ,
    "create": WRITE, "update": WRITE, "append": WRITE,
    "send": EXTERNAL, "post": EXTERNAL, "pay": EXTERNAL, "share": EXTERNAL,
    "delete": DESTRUCTIVE, "drop": DESTRUCTIVE, "archive_all": DESTRUCTIVE, "revoke": DESTRUCTIVE,
}


def classify(step):
    verb = step["action"].split(".")[-1].split("_")[0]
    kind = VERBS.get(step["action"].split(".")[-1], VERBS.get(verb, DESTRUCTIVE))  # unknown = treat as worst
    if kind == WRITE and step.get("count", 1) > 50:
        kind = DESTRUCTIVE  # bulk writes are as risky as deletes
    return kind


def load_policy(path):
    with open(path) as f:
        return json.load(f)


def review(automation, user, policy):
    perms = policy["users"].get(user, {"systems": [], "max_kind": READ})
    out = []
    for i, step in enumerate(automation["steps"], 1):
        kind = classify(step)
        system = step["action"].split(".")[0]
        if system in policy.get("blocked_systems", []):
            verdict, why = "block", f"{system} is blocked for automations"
        elif system not in perms["systems"]:
            verdict, why = "block", f"{user} has no access to {system}"
        elif RANK[kind] > RANK[perms["max_kind"]]:
            verdict, why = "needs_approval", f"{kind} step above {user}'s limit ({perms['max_kind']})"
        elif kind in policy["always_approve"]:
            verdict, why = "needs_approval", f"policy asks a human for every {kind} step"
        else:
            verdict, why = "run", kind
        out.append({"step": i, "action": step["action"], "kind": kind, "verdict": verdict, "why": why})
    return out


def summary(results):
    if any(r["verdict"] == "block" for r in results):
        return "blocked"
    if any(r["verdict"] == "needs_approval" for r in results):
        return "paused for approval"
    return "approved"

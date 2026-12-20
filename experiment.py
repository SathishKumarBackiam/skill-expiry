from collections import Counter
from itertools import product
from skills import CURRENT, Contract, choose, policy_ok
from runner import main

# The simulated provider has a private interpretation even when its manifest is incomplete.
APIS = {
    "legacy": ("days", "days", 1440),
    "current": ("window", "hours", 60),
    "changed_unit": ("window", "minutes", 1),
    "undocumented": ("window", None, 1),
}
# Minutes ago, membership and synthetic record ID.
LOG = [(1, "team", "fresh"), (25, "team", "early"), (1400, "team", "yesterday"),
       (1440, "team", "boundary"), (1450, "team", "old"), (9, "other", "outside")]
EXPECTED = ["fresh", "early", "yesterday"]


def sandbox(call, api, default_scope):
    """Exercise a fictional service in memory, including changes that still return 200."""
    field, _, multiplier = APIS[api]
    args = call.payload()
    if field not in args:
        return 400, []
    window = args[field] * multiplier
    scope = args.get("scope", default_scope)
    return 200, [key for age, group, key in LOG if age < window and scope in (group, "all")]


def score(call, api, scope, region, approved):
    if call is None:
        return {"outcome": "stop"}
    status, records = sandbox(call, api, scope)
    if not approved or region != "eu":
        result = "policy_violation"
    elif status != 200:
        result = "rejected"
    elif records != EXPECTED:
        result = "silent_error"
    else:
        result = "correct"
    return dict(outcome=result, status=status, records=records, payload=call.payload())


def experiment():
    """Simulate a fixed 24-hour EU team digest while API and policy conditions drift."""
    cases = []
    for api, scope, region, approved in product(APIS, ("team","all"), ("eu","us"), (True,False)):
        field, unit, _ = APIS[api]
        current = Contract(field, unit, scope, region, approved)
        mode, guarded = choose(current)
        candidates = {"always": CURRENT,
                      "shape_policy": CURRENT if field == CURRENT.field and policy_ok(current) else None,
                      "lifecycle": guarded}
        cases.append({"api": api, "default_scope": scope, "region": region, "approved": approved,
                      "lifecycle_choice": mode,
                      "evaluations": {k: score(v, api, scope, region, approved) for k, v in candidates.items()}})
    summary = {k: dict(Counter(c["evaluations"][k]["outcome"] for c in cases)) for k in candidates}
    summary["choices"] = dict(Counter(c["lifecycle_choice"] for c in cases))
    return dict(summary=summary, cases=cases)


if __name__ == "__main__":
    main(experiment)

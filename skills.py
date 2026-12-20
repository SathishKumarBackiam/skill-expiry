"""Plan a read-only team digest from the current tool contract."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Contract:
    field: str
    unit: str | None
    default_scope: str
    region: str
    approved: bool


@dataclass(frozen=True)
class Call:
    field: str
    value: int
    scope: str | None = None

    def payload(self):
        args = {self.field: self.value}
        if self.scope is not None:
            args["scope"] = self.scope
        return args


# Two previously reviewed skill versions. The current one relied on a safe default.
PREVIOUS = Call("days", 1, "team")
CURRENT = Call("window", 24)
DAY = {"days": 1, "hours": 24, "minutes": 1440}


def policy_ok(contract):
    return contract.region == "eu" and contract.approved is True


def fits(call, contract):
    return (call.field == contract.field and contract.unit in DAY
            and call.value == DAY[contract.unit]
            and (call.scope or contract.default_scope) == "team")


def choose(contract):
    """Return the operation and its disposition. No side effects."""
    if not policy_ok(contract):
        return "stop-policy", None
    if fits(CURRENT, contract):
        return "reuse", CURRENT
    if fits(PREVIOUS, contract):
        return "rollback", PREVIOUS
    if contract.field == "window" and contract.unit in ("hours", "minutes"):
        fixed = Call("window", DAY[contract.unit], "team")
        if fits(fixed, contract):
            return "repair", fixed
    return "stop-contract", None

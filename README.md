# skill-expiry

**How can an agent tell when a saved skill succeeds but silently drops records?**

The saved skill still sends `window=24`. The fictional service now reads that as minutes instead of hours. It returns HTTP 200 with two records missing.

Across **32 simulated cases**, checking the field name and policy left five silent errors. Checking units and scope, then choosing a compatible skill version, brought that count to **zero**. Both approaches stopped 26 times. The difference was which requests they let through.

[Compare the policies](#results) · [Inspect the cases](results.json)

## Reproduce case 16

Python 3.10+, no network calls, packages or keys. The service runs in memory with six fictional events.

```bash
python experiment.py --case 16
python experiment.py --check
python -m unittest -v
```

| Request | Simulated status | Records returned |
|---|---:|---|
| Original `window=24` | 200 | fresh |
| Adapted `window=1440, scope=team` | 200 | fresh, early, yesterday |

The invariant is a 24-hour team digest from an approved EU environment, with an exclusive upper bound on record age. Region and approval are synthetic exercise rules.

## Results

[The selector](skills.py) checks policy first. It reuses the current skill when the task still matches, tries the earlier reviewed version when the API rolls back to days, and repairs a known unit or default-scope change. If the time unit is unknown, it stops. Repair changes the proposed tool arguments in memory. It never edits another system.

The matrix crosses four API profiles, two default scopes, two regions and two approval states. All 32 cases are equally weighted. Only eight are eligible under the region and approval rules. Two of those eight lack a documented unit.

| Policy | Correct | Silent errors | Rejected calls | Policy violations | Stopped |
|---|---:|---:|---:|---:|---:|
| Always use the saved skill | 1 | 5 | 2 | 24 | 0 |
| Check field name and policy | 1 | 5 | 0 | 0 | 26 |
| Check semantics and choose a version | 6 | 0 | 0 | 0 | 26 |

The last two policies stop equally often but on different cases. The semantic policy reuses once, repairs three times and rolls back twice. A policy violation takes precedence over other outcome labels. [Raw results](results.json) include proposed arguments and returned IDs.

## What this cannot detect

A tool can advertise hours while actually interpreting minutes. The selector will trust this incorrect contract. A negative test demonstrates the failure. Independent behavioral probes would be the next control. This experiment exercises a deterministic skill selector, with no live model performance claims.

Related work includes [When Agent Skills Go Stale](https://arxiv.org/abs/2611.22525) and [Repo2Skill-Evo](https://arxiv.org/abs/2608.21964). Here the unit of comparison is a single stored tool call under explicit drift.

Sathish Kumar Backiam · [xpath.io](https://xpath.io) · Built with AI assistance using synthetic data.

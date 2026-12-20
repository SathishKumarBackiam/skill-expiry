# skill-expiry
Detect when an AI agent’s saved skills become stale after API, policy, or environment changes, and test when to repair, roll back, or stop.

**The request succeeded. The report quietly skipped two records.** The saved skill still passes `window=24`. The fictional provider now interprets that value as minutes, and a response code alone cannot reveal the missing hours.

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

## Evaluate saved behavior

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

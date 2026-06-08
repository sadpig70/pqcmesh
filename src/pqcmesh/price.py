"""L19 Aggregation: cost the migration effort, then roll it up into a shared view.

Isolated per-device migration tasks become a single prioritized plan that owners and
accountable roles can be measured against.
"""

from __future__ import annotations

from collections import defaultdict

from .models import EFFORT_DAYS, MigrationPlan


def effort_for(path: str) -> float:
    """Indicative migration effort (person-days) for one asset on a given path."""
    return EFFORT_DAYS.get(path, EFFORT_DAYS["hybrid"])


def aggregate(plans: list[MigrationPlan]) -> dict:
    """Roll plans up by migration path, by owner, and by verdict."""
    total = 0.0
    effort_by_path: dict[str, float] = defaultdict(float)
    effort_by_owner: dict[str, float] = defaultdict(float)
    count_by_verdict: dict[str, int] = defaultdict(int)
    count_by_path: dict[str, int] = defaultdict(int)

    for plan in plans:
        total += plan.effort_days
        effort_by_path[plan.migration_path] += plan.effort_days
        effort_by_owner[plan.owner] += plan.effort_days
        count_by_verdict[plan.verdict] += 1
        count_by_path[plan.migration_path] += 1

    return {
        "total_effort_days": total,
        "effort_by_path": {k: effort_by_path[k] for k in sorted(effort_by_path)},
        "effort_by_owner": {k: effort_by_owner[k] for k in sorted(effort_by_owner)},
        "count_by_verdict": {k: count_by_verdict[k] for k in sorted(count_by_verdict)},
        "count_by_path": {k: count_by_path[k] for k in sorted(count_by_path)},
    }

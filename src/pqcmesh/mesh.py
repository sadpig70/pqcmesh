"""Mesh orchestrator: ingest -> normalize -> assess -> price -> aggregate -> audit.

This is the live compatibility mesh: one deterministic pass that turns a heterogeneous
device inventory into a prioritized, accountable, hash-chained PQC migration plan with
an evidence trail.
"""

from __future__ import annotations

from typing import Any

from .adapters import normalize_asset
from .assess import assess
from .audit import build_ledger, ledger_head, verify_ledger
from .models import (
    EFFORT_DAYS,
    ROLE_TABLE,
    EvidenceItem,
    MeshReport,
    MigrationPlan,
)
from .price import aggregate
from .validate import validate_batch

TOP_N = 10


def _evidence() -> list[EvidenceItem]:
    items = [
        EvidenceItem(f"role.{a.path}", 0.0, f"role={a.role}", a.mandate)
        for a in ROLE_TABLE.values()
    ]
    items += [
        EvidenceItem(f"effort.{path}", days, "person_days", "indicative migration effort")
        for path, days in EFFORT_DAYS.items()
    ]
    return items


def run_mesh(batch: dict[str, Any]) -> MeshReport:
    """Run the full compatibility-mesh pipeline over one inventory batch.

    Deterministic: given the same batch the report is byte-identical. Every asset
    carries a verdict, migration path, accountable role, and priority, and the ledger
    verifies intact for an untampered run.
    """
    batch_id = str(batch.get("batch_id", "pqcmesh-batch"))
    issues = validate_batch(batch)
    assets = batch.get("assets", []) if isinstance(batch, dict) else []

    plans: list[MigrationPlan] = []
    for index, raw in enumerate(assets):
        if not isinstance(raw, dict):
            continue
        source = str(raw.get("source") or batch.get("source") or "generic")
        record = normalize_asset(raw, source, index)
        plans.append(assess(record))

    rollups = aggregate(plans)
    # Deterministic priority ranking: priority desc, then asset_id for ties.
    top = sorted(plans, key=lambda p: (-p.priority, p.asset_id))[:TOP_N]
    ledger = build_ledger(plans, genesis=batch_id)
    head = ledger_head(ledger, genesis=batch_id)
    issues.extend(verify_ledger(ledger, genesis=batch_id))

    return MeshReport(
        batch_id=batch_id,
        asset_count=len(plans),
        total_effort_days=rollups["total_effort_days"],
        effort_by_path=rollups["effort_by_path"],
        effort_by_owner=rollups["effort_by_owner"],
        count_by_verdict=rollups["count_by_verdict"],
        count_by_path=rollups["count_by_path"],
        top_priorities=top,
        ledger_head=head,
        ledger=ledger,
        plans=plans,
        evidence=_evidence(),
        issues=issues,
    )


def render_markdown(report: MeshReport) -> str:
    """Human-readable PQC migration / audit report."""
    lines: list[str] = []
    lines.append(f"# PqcMesh PQC Migration & Audit Report — `{report.batch_id}`")
    lines.append("")
    lines.append(f"- Assets assessed: **{report.asset_count}**")
    lines.append(f"- Total indicative effort: **{report.total_effort_days:.1f} person-days**")
    lines.append(f"- Ledger head: `{report.ledger_head}`")
    lines.append("")
    lines.append("## Quantum verdict distribution")
    lines.append("")
    lines.append("| Verdict | Count |")
    lines.append("|---|---:|")
    for verdict in sorted(report.count_by_verdict):
        lines.append(f"| {verdict} | {report.count_by_verdict[verdict]} |")
    lines.append("")
    lines.append("## Migration effort by path")
    lines.append("")
    lines.append("| Path | Count | Effort (days) |")
    lines.append("|---|---:|---:|")
    for path in sorted(report.effort_by_path):
        lines.append(f"| {path} | {report.count_by_path.get(path, 0)} | {report.effort_by_path[path]:.1f} |")
    lines.append("")
    lines.append("## Top migration priorities")
    lines.append("")
    lines.append("| Asset | Algorithm | Verdict | HNDL | Path | Accountable | Priority |")
    lines.append("|---|---|---|---|---|---|---:|")
    for p in report.top_priorities:
        lines.append(
            f"| {p.asset_id} | {p.algorithm} | {p.verdict} | {p.hndl_risk} | "
            f"{p.migration_path} | {p.accountable_role} | {p.priority:.2f} |"
        )
    lines.append("")
    errors = [i for i in report.issues if i.severity == "error"]
    lines.append(f"## Integrity: {'TAMPERED' if errors else 'intact'}")
    lines.append("")
    if report.issues:
        for issue in report.issues:
            lines.append(f"- [{issue.severity}] `{issue.code}` {issue.message}")
    else:
        lines.append("- No validation issues; ledger verifies intact.")
    lines.append("")
    lines.append(
        "> Indicative migration plan and evidence trail from public NIST PQC reference "
        "data — not a cryptographic audit or compliance certification."
    )
    lines.append("")
    return "\n".join(lines)

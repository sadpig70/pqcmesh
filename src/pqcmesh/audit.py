"""L13 FrequencyShift: a continuous, append-only, hash-chained migration ledger.

A one-off migration report is not auditable across procurement cycles. PqcMesh folds
every assessed asset into a hash chain so the migration record compounds per scan and
any later tampering is detectable by recomputation.
"""

from __future__ import annotations

import hashlib
import json

from .models import LedgerEntry, MigrationPlan, ValidationIssue

GENESIS = "GENESIS"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _payload(index: int, asset_id: str, owner: str, verdict: str, path: str,
             role: str, priority: float, timestamp: str) -> str:
    return json.dumps(
        {
            "index": index,
            "asset_id": asset_id,
            "owner": owner,
            "verdict": verdict,
            "migration_path": path,
            "role": role,
            "priority": round(priority, 3),
            "timestamp": timestamp,
        },
        sort_keys=True,
        ensure_ascii=False,
    )


def build_ledger(plans: list[MigrationPlan], genesis: str = GENESIS) -> list[LedgerEntry]:
    """Fold migration plans into an append-only hash chain."""
    entries: list[LedgerEntry] = []
    prev_hash = _hash(genesis)
    for index, plan in enumerate(plans):
        payload = _payload(index, plan.asset_id, plan.owner, plan.verdict,
                           plan.migration_path, plan.accountable_role, plan.priority,
                           "")  # plans carry no timestamp; chain on assessment order
        entry_hash = _hash(prev_hash + payload)
        entries.append(
            LedgerEntry(
                index=index,
                asset_id=plan.asset_id,
                owner=plan.owner,
                verdict=plan.verdict,
                migration_path=plan.migration_path,
                role=plan.accountable_role,
                priority=plan.priority,
                timestamp="",
                prev_hash=prev_hash,
                entry_hash=entry_hash,
            )
        )
        prev_hash = entry_hash
    return entries


def ledger_head(entries: list[LedgerEntry], genesis: str = GENESIS) -> str:
    return entries[-1].entry_hash if entries else _hash(genesis)


def verify_ledger(entries: list[LedgerEntry], genesis: str = GENESIS) -> list[ValidationIssue]:
    """Recompute the whole chain. Empty result == intact; any issue == tampering."""
    issues: list[ValidationIssue] = []
    prev_hash = _hash(genesis)
    for i, entry in enumerate(entries):
        if entry.index != i:
            issues.append(ValidationIssue(
                "LEDGER_INDEX", "error",
                f"entry at position {i} has index {entry.index}", entry.asset_id))
        if entry.prev_hash != prev_hash:
            issues.append(ValidationIssue(
                "LEDGER_PREV", "error",
                f"entry {i} prev_hash does not chain to the previous entry", entry.asset_id))
        payload = _payload(entry.index, entry.asset_id, entry.owner, entry.verdict,
                           entry.migration_path, entry.role, entry.priority, entry.timestamp)
        expected = _hash(entry.prev_hash + payload)
        if entry.entry_hash != expected:
            issues.append(ValidationIssue(
                "LEDGER_HASH", "error",
                f"entry {i} hash mismatch — record was tampered", entry.asset_id))
        prev_hash = entry.entry_hash
    return issues


def entry_from_dict(data: dict) -> LedgerEntry:
    return LedgerEntry(
        index=int(data["index"]),
        asset_id=str(data["asset_id"]),
        owner=str(data["owner"]),
        verdict=str(data["verdict"]),
        migration_path=str(data["migration_path"]),
        role=str(data["role"]),
        priority=float(data["priority"]),
        timestamp=str(data.get("timestamp", "")),
        prev_hash=str(data["prev_hash"]),
        entry_hash=str(data["entry_hash"]),
    )

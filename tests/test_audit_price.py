"""Hash-chained ledger (L13) and aggregation (L19) tests."""

from __future__ import annotations

import dataclasses
import hashlib

from pqcmesh.audit import build_ledger, ledger_head, verify_ledger
from pqcmesh.price import aggregate, effort_for
from pqcmesh.models import MigrationPlan


def _plan(asset_id: str, owner: str, path: str, priority: float) -> MigrationPlan:
    return MigrationPlan(
        asset_id=asset_id, owner=owner, algorithm="rsa2048", verdict="quantum_broken",
        severity=3, hndl_risk="high", migration_path=path,
        accountable_role="procurement-owner", pqc_target="ml_kem_768",
        priority=priority, effort_days=effort_for(path),
    )


def _plans(n: int):
    paths = ["in_place_pqc", "hybrid", "replace_device", "isolate_compensate"]
    return [_plan(f"a{i}", f"own{i % 2}", paths[i % 4], float(i)) for i in range(n)]


def _genesis_hash(g: str) -> str:
    return hashlib.sha256(g.encode("utf-8")).hexdigest()


def test_effort_table():
    assert effort_for("in_place_pqc") == 1.0
    assert effort_for("replace_device") == 10.0
    assert effort_for("unknown-path") == 3.0  # falls back to hybrid


def test_aggregate_rollups():
    plans = [_plan("a", "x", "replace_device", 9), _plan("b", "y", "hybrid", 3), _plan("c", "x", "hybrid", 2)]
    out = aggregate(plans)
    assert out["total_effort_days"] == 16.0  # 10 + 3 + 3
    assert out["effort_by_owner"]["x"] == 13.0
    assert out["count_by_path"] == {"hybrid": 2, "replace_device": 1}
    assert list(out["effort_by_owner"]) == ["x", "y"]  # sorted keys


def test_chain_links_to_genesis():
    entries = build_ledger(_plans(3), genesis="batch-x")
    assert entries[0].prev_hash == _genesis_hash("batch-x")
    for i in range(1, len(entries)):
        assert entries[i].prev_hash == entries[i - 1].entry_hash


def test_untampered_intact():
    entries = build_ledger(_plans(5), genesis="b")
    assert verify_ledger(entries, genesis="b") == []


def test_tampered_path_detected():
    entries = build_ledger(_plans(5), genesis="b")
    entries[2] = dataclasses.replace(entries[2], migration_path="isolate_compensate")
    issues = verify_ledger(entries, genesis="b")
    assert any(i.code == "LEDGER_HASH" for i in issues)


def test_reorder_detected():
    entries = build_ledger(_plans(4), genesis="b")
    entries[1], entries[2] = entries[2], entries[1]
    assert verify_ledger(entries, genesis="b")


def test_wrong_genesis_detected():
    entries = build_ledger(_plans(2), genesis="b")
    assert any(i.code == "LEDGER_PREV" for i in verify_ledger(entries, genesis="other"))


def test_empty_ledger():
    assert ledger_head([], genesis="b") == _genesis_hash("b")
    assert verify_ledger([], genesis="b") == []

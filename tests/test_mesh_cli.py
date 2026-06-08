"""End-to-end mesh orchestration and CLI tests."""

from __future__ import annotations

import json

from pqcmesh.audit import entry_from_dict, verify_ledger
from pqcmesh.cli import main, sample_batch
from pqcmesh.mesh import render_markdown, run_mesh


def test_run_mesh_assesses_every_asset():
    report = run_mesh(sample_batch())
    assert report.asset_count == 7
    assert all(p.accountable_role for p in report.plans)
    assert all(p.verdict for p in report.plans)


def test_run_mesh_deterministic():
    assert run_mesh(sample_batch()).to_dict() == run_mesh(sample_batch()).to_dict()


def test_top_priorities_sorted_desc():
    report = run_mesh(sample_batch())
    pr = [p.priority for p in report.top_priorities]
    assert pr == sorted(pr, reverse=True)
    # the long-lived stuck RSA/ECC devices should top the list
    assert report.top_priorities[0].verdict == "quantum_broken"


def test_sample_has_no_false_algorithm_warning():
    # sbom nested component must not trigger ASSET_ALGORITHM
    report = run_mesh(sample_batch())
    assert not any(i.code == "ASSET_ALGORITHM" for i in report.issues)


def test_ledger_intact_on_clean_run():
    report = run_mesh(sample_batch())
    assert verify_ledger(report.ledger, genesis=report.batch_id) == []
    assert not any(i.severity == "error" for i in report.issues)


def test_empty_batch_warns_not_errors():
    report = run_mesh({"batch_id": "empty", "assets": []})
    assert report.asset_count == 0
    assert any(i.code == "ASSETS_EMPTY" for i in report.issues)
    assert not any(i.severity == "error" for i in report.issues)


def test_missing_assets_is_error():
    report = run_mesh({"batch_id": "bad"})
    assert any(i.severity == "error" for i in report.issues)


def test_render_markdown():
    md = render_markdown(run_mesh(sample_batch()))
    assert "PQC Migration & Audit Report" in md
    assert "Top migration priorities" in md
    assert "intact" in md


def test_to_dict_json_serializable():
    json.dumps(run_mesh(sample_batch()).to_dict())


def test_cli_run_then_verify(tmp_path, capsys):
    batch = tmp_path / "b.json"
    batch.write_text(json.dumps(sample_batch()), encoding="utf-8")
    report = tmp_path / "r.json"
    assert main(["run", "-i", str(batch), "-o", str(report), "--full"]) == 0
    assert main(["verify-ledger", "-i", str(report)]) == 0
    assert "intact" in capsys.readouterr().out


def test_cli_verify_detects_tamper(tmp_path):
    data = run_mesh(sample_batch()).to_dict()
    data["ledger"][1]["migration_path"] = "in_place_pqc"
    path = tmp_path / "t.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    assert main(["verify-ledger", "-i", str(path)]) == 1


def test_cli_sample_roundtrip(tmp_path):
    out = tmp_path / "s.json"
    assert main(["sample", "-o", str(out)]) == 0
    loaded = json.loads(out.read_text(encoding="utf-8"))
    report = run_mesh(loaded)
    rebuilt = [entry_from_dict(e.to_dict()) for e in report.ledger]
    assert rebuilt == report.ledger

"""Quantum-verdict and migration-assessment (L6 gap) tests."""

from __future__ import annotations

from pqcmesh.assess import (
    assess,
    hndl_risk,
    quantum_verdict,
    recommend_path,
)
from pqcmesh.models import CryptoAssetRecord


def _rec(**kw) -> CryptoAssetRecord:
    base = dict(
        asset_id="a", owner="o", device_class="generic", algorithm="rsa2048",
        purpose="key_exchange", device_lifetime_years=20.0, data_lifetime_years=15.0,
        crypto_agile=False, firmware_updatable=False, timestamp="", source="generic",
    )
    base.update(kw)
    return CryptoAssetRecord(**base)


def test_verdicts_match_nist_reference():
    assert quantum_verdict("rsa2048")[0] == "quantum_broken"
    assert quantum_verdict("ecdsa_p256")[0] == "quantum_broken"
    assert quantum_verdict("aes128")[0] == "quantum_weakened"
    assert quantum_verdict("aes256")[0] == "quantum_safe"
    assert quantum_verdict("sha256")[0] == "quantum_safe"
    assert quantum_verdict("ml_kem_768")[0] == "pqc_ready"
    assert quantum_verdict("md5")[0] == "classically_broken"


def test_unknown_algorithm_is_conservatively_broken():
    verdict, severity = quantum_verdict("totally-unknown")
    assert verdict == "quantum_broken"
    assert severity == 3


def test_hndl_high_for_long_lived_confidentiality():
    rec = _rec(algorithm="rsa2048", purpose="confidentiality", data_lifetime_years=15)
    assert hndl_risk(rec, "quantum_broken") == "high"


def test_hndl_low_for_signatures():
    rec = _rec(algorithm="ecdsa_p256", purpose="signature", data_lifetime_years=15)
    assert hndl_risk(rec, "quantum_broken") == "low"


def test_hndl_none_when_safe():
    rec = _rec(algorithm="aes256", purpose="confidentiality")
    assert hndl_risk(rec, "quantum_safe") == "none"


def test_path_replace_for_stuck_long_lived_device():
    rec = _rec(crypto_agile=False, firmware_updatable=False, device_lifetime_years=20)
    assert recommend_path(rec, "quantum_broken") == "replace_device"


def test_path_isolate_for_stuck_short_lived_device():
    rec = _rec(crypto_agile=False, firmware_updatable=False, device_lifetime_years=2)
    assert recommend_path(rec, "quantum_broken") == "isolate_compensate"


def test_path_in_place_for_agile_short_data():
    rec = _rec(crypto_agile=True, data_lifetime_years=2)
    assert recommend_path(rec, "quantum_broken") == "in_place_pqc"


def test_path_hybrid_for_agile_long_data():
    rec = _rec(crypto_agile=True, data_lifetime_years=20)
    assert recommend_path(rec, "quantum_broken") == "hybrid"


def test_assess_full_plan_fields():
    plan = assess(_rec(algorithm="rsa2048", purpose="key_exchange"))
    assert plan.verdict == "quantum_broken"
    assert plan.migration_path == "replace_device"
    assert plan.accountable_role == "procurement-owner"
    assert plan.pqc_target.startswith("ml_kem")
    assert plan.priority > 0
    assert plan.effort_days == 10.0


def test_pqc_ready_asset_has_zero_priority():
    plan = assess(_rec(algorithm="ml_kem_768", purpose="key_exchange"))
    assert plan.verdict == "pqc_ready"
    assert plan.priority == 0.0
    assert plan.hndl_risk == "none"

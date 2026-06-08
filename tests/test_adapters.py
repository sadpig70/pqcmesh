"""Adapter normalization (L11 domain transplant) tests."""

from __future__ import annotations

from pqcmesh.adapters import ADAPTERS, normalize_asset


def test_unknown_source_falls_back_to_generic():
    rec = normalize_asset({"algorithm": "rsa2048"}, "no_such_source", 0)
    assert rec.algorithm == "rsa2048"
    assert rec.source == "no_such_source"


def test_generic_defaults_and_id():
    rec = normalize_asset({"algorithm": "aes256"}, "cmdb_like", 7)
    assert rec.asset_id == "cmdb_like-0007"
    assert rec.owner == "unknown-owner"
    assert rec.device_class == "generic"


def test_algorithm_aliases_normalize():
    assert normalize_asset({"algorithm": "RSA"}, "generic", 0).algorithm == "rsa2048"
    assert normalize_asset({"algorithm": "Kyber"}, "generic", 0).algorithm == "ml_kem_768"
    assert normalize_asset({"algorithm": "dilithium"}, "generic", 0).algorithm == "ml_dsa_65"
    assert normalize_asset({"algorithm": "ECDSA"}, "generic", 0).algorithm == "ecdsa_p256"


def test_cryptoscan_combines_primitive_and_keysize():
    rec = normalize_asset({"primitive": "aes", "keysize": 128}, "cryptoscan_like", 0)
    assert rec.algorithm == "aes128"


def test_sbom_reads_nested_component():
    rec = normalize_asset({"component": {"algorithm": "ecdh_p256"}}, "sbom_like", 0)
    assert rec.algorithm == "ecdh_p256"


def test_purpose_inferred_from_family():
    assert normalize_asset({"algorithm": "sha256"}, "generic", 0).purpose == "integrity"
    assert normalize_asset({"algorithm": "aes256"}, "generic", 0).purpose == "confidentiality"
    assert normalize_asset({"algorithm": "rsa2048"}, "generic", 0).purpose == "signature"
    assert normalize_asset({"algorithm": "ml_kem_768"}, "generic", 0).purpose == "key_exchange"


def test_booleans_coerced():
    rec = normalize_asset({"algorithm": "rsa2048", "crypto_agile": "yes", "firmware_updatable": "0"}, "generic", 0)
    assert rec.crypto_agile is True
    assert rec.firmware_updatable is False


def test_deterministic():
    e = {"asset_id": "x", "algorithm": "rsa2048", "owner": "t"}
    assert normalize_asset(e, "cmdb_like", 0) == normalize_asset(e, "cmdb_like", 0)


def test_all_adapters_registered():
    assert set(ADAPTERS) >= {"generic", "cmdb_like", "sbom_like", "cryptoscan_like"}

"""L11 DomainTransplant: heterogeneous inventory events -> canonical crypto assets.

Each inventory source (CMDB, SBOM, crypto scanner) describes a device's cryptography
in its own shape. An adapter maps one raw record into the canonical
``CryptoAssetRecord``. Adapters are pure and deterministic; an unknown source falls
back to the generic adapter and never raises.
"""

from __future__ import annotations

from typing import Any, Callable

from .models import ALGORITHM_TABLE, CryptoAssetRecord

_PURPOSES = ("confidentiality", "integrity", "key_exchange", "signature")


def _norm_algorithm(value: Any) -> str:
    text = str(value or "").strip().lower().replace("-", "").replace(" ", "")
    aliases = {
        "rsa": "rsa2048", "rsa1024": "rsa1024", "rsa2048": "rsa2048", "rsa4096": "rsa4096",
        "ecdsa": "ecdsa_p256", "ecdsap256": "ecdsa_p256", "p256": "ecdsa_p256",
        "ecdh": "ecdh_p256", "ecdhp256": "ecdh_p256", "ecc": "ecc_p384", "eccp384": "ecc_p384",
        "dh": "dh2048", "dh2048": "dh2048", "dsa": "dsa2048", "dsa2048": "dsa2048",
        "aes": "aes256", "aes128": "aes128", "aes256": "aes256", "3des": "3des", "tripledes": "3des",
        "sha1": "sha1", "sha256": "sha256", "sha384": "sha384", "sha512": "sha512",
        "sha3": "sha3_256", "sha3256": "sha3_256", "md5": "md5", "des": "des",
        "mlkem": "ml_kem_768", "mlkem768": "ml_kem_768", "mlkem512": "ml_kem_512", "kyber": "ml_kem_768",
        "mldsa": "ml_dsa_65", "mldsa65": "ml_dsa_65", "dilithium": "ml_dsa_65",
        "slhdsa": "slh_dsa_128s", "sphincs": "slh_dsa_128s",
    }
    if text in ALGORITHM_TABLE:
        return text
    return aliases.get(text, text or "unknown")


def _norm_purpose(value: Any, algorithm: str) -> str:
    text = str(value or "").strip().lower()
    synonyms = {
        "enc": "confidentiality", "encryption": "confidentiality", "confidentiality": "confidentiality",
        "kex": "key_exchange", "keyexchange": "key_exchange", "key_exchange": "key_exchange", "kem": "key_exchange",
        "sig": "signature", "signing": "signature", "signature": "signature", "auth": "signature",
        "hash": "integrity", "integrity": "integrity", "mac": "integrity",
    }
    if text in synonyms:
        return synonyms[text]
    if text in _PURPOSES:
        return text
    # Infer from the algorithm family when purpose is absent.
    prof = ALGORITHM_TABLE.get(algorithm)
    if prof:
        if prof.family in ("sha", "legacy") and algorithm in ("md5", "sha1", "sha256", "sha384", "sha512", "sha3_256"):
            return "integrity"
        if prof.family in ("aes", "tdes"):
            return "confidentiality"
        if prof.family in ("rsa", "ecc", "dh", "pqc_sig"):
            return "signature"
        if prof.family in ("pqc_kem",):
            return "key_exchange"
    return "confidentiality"


def _f(value: Any, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _b(value: Any, default: bool) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    return str(value).strip().lower() in ("1", "true", "yes", "y")


def _from_generic(event: dict[str, Any], index: int, source: str) -> CryptoAssetRecord:
    algorithm = _norm_algorithm(
        event.get("algorithm") or event.get("alg") or event.get("cipher") or event.get("crypto")
    )
    return CryptoAssetRecord(
        asset_id=str(event.get("asset_id") or event.get("id") or f"{source}-{index:04d}"),
        owner=str(event.get("owner") or event.get("team") or event.get("operator") or "unknown-owner"),
        device_class=str(event.get("device_class") or event.get("class") or event.get("type") or "generic").lower(),
        algorithm=algorithm,
        purpose=_norm_purpose(event.get("purpose") or event.get("usage"), algorithm),
        device_lifetime_years=_f(event.get("device_lifetime_years") or event.get("lifetime"), 10.0),
        data_lifetime_years=_f(event.get("data_lifetime_years") or event.get("data_lifetime"), 5.0),
        crypto_agile=_b(event.get("crypto_agile"), False),
        firmware_updatable=_b(event.get("firmware_updatable") or event.get("updatable"), False),
        timestamp=str(event.get("timestamp") or event.get("ts") or ""),
        source=source,
        metadata=dict(event.get("metadata", {})),
    )


def _from_sbom(event: dict[str, Any], index: int, source: str) -> CryptoAssetRecord:
    # SBOM-like: crypto material nested under a "component"/"crypto" block.
    comp = event.get("component") or event.get("crypto") or {}
    merged = {**event, **(comp if isinstance(comp, dict) else {})}
    merged.setdefault("algorithm", (comp.get("algorithm") if isinstance(comp, dict) else None))
    return _from_generic(merged, index, source)


def _from_cryptoscan(event: dict[str, Any], index: int, source: str) -> CryptoAssetRecord:
    # Scanner-like: reports "primitive" + "keysize"; combine into an algorithm token.
    primitive = str(event.get("primitive") or event.get("algorithm") or "").lower()
    keysize = event.get("keysize") or event.get("bits")
    token = f"{primitive}{keysize}" if keysize else primitive
    merged = {**event, "algorithm": token or event.get("algorithm")}
    return _from_generic(merged, index, source)


ADAPTERS: dict[str, Callable[[dict, int, str], CryptoAssetRecord]] = {
    "generic": _from_generic,
    "cmdb_like": _from_generic,
    "sbom_like": _from_sbom,
    "cryptoscan_like": _from_cryptoscan,
}


def normalize_asset(event: dict[str, Any], source: str, index: int = 0) -> CryptoAssetRecord:
    """Map one raw inventory event into a canonical crypto-asset record.

    Unknown sources use the generic adapter. Deterministic: the same event and
    source always produce the same record.
    """
    adapter = ADAPTERS.get(source, ADAPTERS["generic"])
    return adapter(event, index, source)

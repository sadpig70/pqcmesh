"""Per-asset PQC migration assessment — the L6 gap PqcMesh fills.

Every canonical crypto asset gets a quantum-vulnerability verdict, an HNDL
(harvest-now-decrypt-later) risk, a recommended migration path, an accountable role,
a PQC target, and a priority. All deterministic and traceable to the published
reference tables.
"""

from __future__ import annotations

from .models import (
    ALGORITHM_TABLE,
    PQC_REPLACEMENT,
    QUANTUM_HORIZON_YEARS,
    ROLE_TABLE,
    SYMMETRIC_UPGRADE,
    UNASSIGNED_ROLE,
    UNKNOWN_ALGORITHM,
    CryptoAssetRecord,
    MigrationPlan,
)
from .price import effort_for

_HNDL_WEIGHT = {"none": 0.0, "low": 0.5, "medium": 1.0, "high": 2.0}


def quantum_verdict(algorithm: str) -> tuple[str, int]:
    """Return (verdict, severity) for an algorithm. Unknown -> broken (conservative)."""
    prof = ALGORITHM_TABLE.get(algorithm, UNKNOWN_ALGORITHM)
    return prof.verdict, prof.severity


def hndl_risk(rec: CryptoAssetRecord, verdict: str) -> str:
    """Harvest-now-decrypt-later risk.

    Only confidentiality / key_exchange data can be harvested now and decrypted once
    quantum breaks the algorithm. Signatures and integrity hashes are not retroactively
    forgeable by harvesting, so they carry no HNDL risk.
    """
    if verdict in ("quantum_safe", "pqc_ready"):
        return "none"
    if rec.purpose in ("signature", "integrity"):
        return "low" if verdict in ("quantum_broken", "classically_broken") else "none"
    # confidentiality / key_exchange: does the protected data outlive the quantum horizon?
    if rec.data_lifetime_years >= QUANTUM_HORIZON_YEARS:
        return "high"
    if rec.data_lifetime_years >= QUANTUM_HORIZON_YEARS / 2:
        return "medium"
    return "low"


def recommend_path(rec: CryptoAssetRecord, verdict: str) -> str:
    """Recommend a migration path from agility, updatability, and remaining lifetime."""
    if verdict in ("quantum_safe", "pqc_ready"):
        return "in_place_pqc"  # already fine; no action beyond config confirmation
    if rec.crypto_agile:
        # Agile assets can adopt PQC directly; use hybrid first if data is long-lived.
        return "hybrid" if rec.data_lifetime_years >= QUANTUM_HORIZON_YEARS else "in_place_pqc"
    if rec.firmware_updatable:
        # Not agile but patchable: a hybrid firmware update, unless the device is near EOL.
        return "hybrid" if rec.device_lifetime_years >= 3 else "replace_device"
    # Not agile, not updatable.
    if rec.device_lifetime_years >= QUANTUM_HORIZON_YEARS:
        return "replace_device"   # long-lived and stuck -> plan a refresh
    return "isolate_compensate"   # short remaining life -> contain with controls


def assign_role(path: str) -> str:
    mapping = ROLE_TABLE.get(path)
    return mapping.role if mapping is not None else UNASSIGNED_ROLE


def pqc_target(rec: CryptoAssetRecord, verdict: str) -> str:
    """Named NIST PQC replacement (or upgrade) for this asset."""
    if verdict == "pqc_ready":
        return "already PQC"
    if verdict == "quantum_safe":
        return "no change required"
    if verdict == "quantum_weakened":
        return SYMMETRIC_UPGRADE
    return PQC_REPLACEMENT.get(rec.purpose, PQC_REPLACEMENT["confidentiality"])


def priority(rec: CryptoAssetRecord, severity: int, hndl: str) -> float:
    """Urgency score: severity x HNDL weight x time the exposure persists.

    Higher = migrate sooner. Capped by the quantum horizon (no credit for exposure
    beyond the point the threat is assumed to exist).
    """
    exposure_years = min(max(rec.device_lifetime_years, rec.data_lifetime_years), QUANTUM_HORIZON_YEARS)
    return float(severity) * (_HNDL_WEIGHT[hndl] + 0.5) * exposure_years


def assess(rec: CryptoAssetRecord) -> MigrationPlan:
    """Full deterministic assessment for one canonical crypto asset."""
    verdict, severity = quantum_verdict(rec.algorithm)
    hndl = hndl_risk(rec, verdict)
    path = recommend_path(rec, verdict)
    return MigrationPlan(
        asset_id=rec.asset_id,
        owner=rec.owner,
        algorithm=rec.algorithm,
        verdict=verdict,
        severity=severity,
        hndl_risk=hndl,
        migration_path=path,
        accountable_role=assign_role(path),
        pqc_target=pqc_target(rec, verdict),
        priority=priority(rec, severity, hndl),
        effort_days=effort_for(path),
    )

"""PqcMesh data models and reference tables.

The algorithm verdicts, PQC replacements, role mappings, and effort coefficients are
*reference values published as evidence*, drawn from public NIST PQC standards
(FIPS 203/204/205, 2024) and indicative planning figures — not a cryptographic audit
or a legal assignment of liability. Every transformation is deterministic so any
output is reproducible.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

# Indicative number of years until a cryptographically-relevant quantum computer is
# assumed to threaten quantum-broken algorithms. A planning horizon, not a forecast.
QUANTUM_HORIZON_YEARS: float = 10.0

Verdict = Literal[
    "quantum_broken", "quantum_weakened", "quantum_safe", "pqc_ready", "classically_broken"
]
MigrationPath = Literal["in_place_pqc", "hybrid", "replace_device", "isolate_compensate"]


# --- Reference: algorithm -> quantum verdict + severity ------------------------

@dataclass(frozen=True)
class AlgorithmProfile:
    """Indicative quantum-resilience profile for one cryptographic algorithm."""

    key: str
    family: str          # rsa | ecc | dh | aes | sha | tdes | pqc_kem | pqc_sig | legacy
    verdict: str
    severity: int        # 0 none .. 3 critical
    note: str


# severity: 3 critical (broken), 2 high (weakened), 0 safe / pqc_ready.
ALGORITHM_TABLE: dict[str, AlgorithmProfile] = {
    "rsa1024": AlgorithmProfile("rsa1024", "rsa", "quantum_broken", 3, "Shor-broken; also weak classically"),
    "rsa2048": AlgorithmProfile("rsa2048", "rsa", "quantum_broken", 3, "Shor-broken"),
    "rsa4096": AlgorithmProfile("rsa4096", "rsa", "quantum_broken", 3, "Shor-broken"),
    "ecdsa_p256": AlgorithmProfile("ecdsa_p256", "ecc", "quantum_broken", 3, "Shor-broken (ECC)"),
    "ecdh_p256": AlgorithmProfile("ecdh_p256", "ecc", "quantum_broken", 3, "Shor-broken (ECC)"),
    "ecc_p384": AlgorithmProfile("ecc_p384", "ecc", "quantum_broken", 3, "Shor-broken (ECC)"),
    "dh2048": AlgorithmProfile("dh2048", "dh", "quantum_broken", 3, "Shor-broken (finite-field DH)"),
    "dsa2048": AlgorithmProfile("dsa2048", "dh", "quantum_broken", 3, "Shor-broken (DSA)"),
    "aes128": AlgorithmProfile("aes128", "aes", "quantum_weakened", 2, "Grover halves strength; move to AES-256"),
    "3des": AlgorithmProfile("3des", "tdes", "quantum_weakened", 2, "weak; Grover worsens; retire"),
    "aes256": AlgorithmProfile("aes256", "aes", "quantum_safe", 0, "Grover-resistant at 256-bit"),
    "sha256": AlgorithmProfile("sha256", "sha", "quantum_safe", 0, "quantum-safe hash"),
    "sha384": AlgorithmProfile("sha384", "sha", "quantum_safe", 0, "quantum-safe hash"),
    "sha512": AlgorithmProfile("sha512", "sha", "quantum_safe", 0, "quantum-safe hash"),
    "sha3_256": AlgorithmProfile("sha3_256", "sha", "quantum_safe", 0, "quantum-safe hash"),
    "md5": AlgorithmProfile("md5", "legacy", "classically_broken", 3, "broken regardless of quantum"),
    "sha1": AlgorithmProfile("sha1", "legacy", "classically_broken", 3, "broken regardless of quantum"),
    "des": AlgorithmProfile("des", "legacy", "classically_broken", 3, "broken regardless of quantum"),
    "ml_kem_512": AlgorithmProfile("ml_kem_512", "pqc_kem", "pqc_ready", 0, "FIPS 203 ML-KEM"),
    "ml_kem_768": AlgorithmProfile("ml_kem_768", "pqc_kem", "pqc_ready", 0, "FIPS 203 ML-KEM"),
    "ml_dsa_65": AlgorithmProfile("ml_dsa_65", "pqc_sig", "pqc_ready", 0, "FIPS 204 ML-DSA"),
    "slh_dsa_128s": AlgorithmProfile("slh_dsa_128s", "pqc_sig", "pqc_ready", 0, "FIPS 205 SLH-DSA"),
}

# Conservative default for an unrecognized algorithm: assume the worst.
UNKNOWN_ALGORITHM = AlgorithmProfile("unknown", "unknown", "quantum_broken", 3, "unrecognized; assume vulnerable")


# --- Reference: vulnerable family -> NIST PQC replacement ----------------------

# Keyed by purpose for asymmetric families; symmetric just upgrades key size.
PQC_REPLACEMENT: dict[str, str] = {
    "key_exchange": "ml_kem_768 (FIPS 203)",
    "confidentiality": "ml_kem_768 (FIPS 203) + AES-256 data layer",
    "signature": "ml_dsa_65 (FIPS 204)",
    "integrity": "sha384 / sha3_256 (no quantum break; verify usage)",
}
SYMMETRIC_UPGRADE = "aes256 (increase key size; Grover-resistant)"


# --- Reference: migration path -> accountable role ----------------------------

@dataclass(frozen=True)
class RoleAssignment:
    path: str
    role: str
    mandate: str


ROLE_TABLE: dict[str, RoleAssignment] = {
    "in_place_pqc": RoleAssignment("in_place_pqc", "crypto-steward", "owns crypto-agile config and PQC rollout"),
    "hybrid": RoleAssignment("hybrid", "crypto-steward", "owns hybrid classical+PQC transition"),
    "replace_device": RoleAssignment("replace_device", "procurement-owner", "owns device refresh budget and schedule"),
    "isolate_compensate": RoleAssignment("isolate_compensate", "field-ops-commander", "owns network isolation and compensating controls"),
}
UNASSIGNED_ROLE = "unassigned-operator"


# --- Reference: indicative migration effort per path --------------------------

# Indicative person-days per asset for planning rollups, not a quote.
EFFORT_DAYS: dict[str, float] = {
    "in_place_pqc": 1.0,
    "hybrid": 3.0,
    "replace_device": 10.0,
    "isolate_compensate": 2.0,
}


# --- Canonical record ---------------------------------------------------------

@dataclass(frozen=True)
class CryptoAssetRecord:
    asset_id: str
    owner: str
    device_class: str
    algorithm: str
    purpose: str             # confidentiality | integrity | key_exchange | signature
    device_lifetime_years: float
    data_lifetime_years: float
    crypto_agile: bool
    firmware_updatable: bool
    timestamp: str
    source: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "asset_id": self.asset_id,
            "owner": self.owner,
            "device_class": self.device_class,
            "algorithm": self.algorithm,
            "purpose": self.purpose,
            "device_lifetime_years": self.device_lifetime_years,
            "data_lifetime_years": self.data_lifetime_years,
            "crypto_agile": self.crypto_agile,
            "firmware_updatable": self.firmware_updatable,
            "timestamp": self.timestamp,
            "source": self.source,
            "metadata": dict(self.metadata),
        }


# --- Assessment + output models -----------------------------------------------

@dataclass(frozen=True)
class MigrationPlan:
    """The per-asset migration assessment — the L6 gap this fills."""

    asset_id: str
    owner: str
    algorithm: str
    verdict: str
    severity: int
    hndl_risk: str           # none | low | medium | high
    migration_path: str
    accountable_role: str
    pqc_target: str
    priority: float
    effort_days: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "asset_id": self.asset_id,
            "owner": self.owner,
            "algorithm": self.algorithm,
            "verdict": self.verdict,
            "severity": self.severity,
            "hndl_risk": self.hndl_risk,
            "migration_path": self.migration_path,
            "accountable_role": self.accountable_role,
            "pqc_target": self.pqc_target,
            "priority": round(self.priority, 3),
            "effort_days": self.effort_days,
        }


@dataclass(frozen=True)
class EvidenceItem:
    key: str
    value: float
    unit: str
    source: str

    def to_dict(self) -> dict[str, Any]:
        return {"key": self.key, "value": self.value, "unit": self.unit, "source": self.source}


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    severity: str
    message: str
    asset_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {"code": self.code, "severity": self.severity, "message": self.message, "asset_id": self.asset_id}


@dataclass(frozen=True)
class LedgerEntry:
    index: int
    asset_id: str
    owner: str
    verdict: str
    migration_path: str
    role: str
    priority: float
    timestamp: str
    prev_hash: str
    entry_hash: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "asset_id": self.asset_id,
            "owner": self.owner,
            "verdict": self.verdict,
            "migration_path": self.migration_path,
            "role": self.role,
            "priority": round(self.priority, 3),
            "timestamp": self.timestamp,
            "prev_hash": self.prev_hash,
            "entry_hash": self.entry_hash,
        }


@dataclass(frozen=True)
class MeshReport:
    batch_id: str
    asset_count: int
    total_effort_days: float
    effort_by_path: dict[str, float]
    effort_by_owner: dict[str, float]
    count_by_verdict: dict[str, int]
    count_by_path: dict[str, int]
    top_priorities: list[MigrationPlan]
    ledger_head: str
    ledger: list[LedgerEntry]
    plans: list[MigrationPlan]
    evidence: list[EvidenceItem]
    issues: list[ValidationIssue]

    def summary_dict(self) -> dict[str, Any]:
        return {
            "batch_id": self.batch_id,
            "asset_count": self.asset_count,
            "total_effort_days": round(self.total_effort_days, 2),
            "effort_by_path": {k: round(v, 2) for k, v in self.effort_by_path.items()},
            "effort_by_owner": {k: round(v, 2) for k, v in self.effort_by_owner.items()},
            "count_by_verdict": dict(self.count_by_verdict),
            "count_by_path": dict(self.count_by_path),
            "top_priorities": [p.to_dict() for p in self.top_priorities],
            "ledger_head": self.ledger_head,
            "issues": [i.to_dict() for i in self.issues],
        }

    def to_dict(self) -> dict[str, Any]:
        out = self.summary_dict()
        out["plans"] = [p.to_dict() for p in self.plans]
        out["ledger"] = [e.to_dict() for e in self.ledger]
        out["evidence"] = [e.to_dict() for e in self.evidence]
        return out

# DESIGN — PqcMesh

> Post-Quantum Cryptography migration compatibility mesh — narrow beachhead adapter.
> Source idea: `IDEA-002` (CIX-20260608-002 → EVX-20260609-001).
> Lens stack `L20_MultiStack` = `L11_DomainTransplant` + `L19_Aggregation` + `L13_FrequencyShift`.

## Problem (insight INS-L6-002, L6_Gap)

PQC readiness is entering procurement, but the cataloged trend does **not expose a
migration path for long-lived embedded and field devices**. These devices (OT
controllers, medical, automotive, satellites, meters) live 10–30 years, often lack
crypto-agility, and ship quantum-vulnerable RSA/ECC. Each inventory source (CMDB,
SBOM, crypto scan) reports them differently, so nobody owns a per-device migration
path, its urgency, or its evidence.

## Mechanism (lens → product)

| Lens | Move | In PqcMesh |
|---|---|---|
| L11 DomainTransplant | bring a compatibility/interconnection mesh into PQC migration | **adapters** normalize heterogeneous inventory events → one canonical crypto-asset record |
| L19 Aggregation | turn isolated assets into a shared, prioritized market | **price + rollup** aggregate migration effort and urgency per owner / per path |
| L13 FrequencyShift | make the exchange continuous, not one-off | **append-only hash-chained migration evidence ledger** that compounds per scan |

The gap is filled by **deterministic per-asset migration assessment**: every crypto
asset gets a quantum-vulnerability verdict, an HNDL (harvest-now-decrypt-later) risk,
a recommended migration path, an accountable role, and a priority — traceable to
published NIST PQC reference data.

It produces an auditable migration plan and evidence trail, **not** a cryptographic
audit, penetration test, or compliance certification.

## Scope (R1 mitigation — start narrow, publish adapter boundaries)

Beachhead = single batch ingest of device/crypto-asset inventory from a few source
shapes → canonical records → vulnerability + HNDL + migration path + accountable
role + priority → hash-chained evidence ledger + audit export. No live network,
no actual key replacement, no scanning. Stdlib only, deterministic, reproducible.

## Reference data (published as evidence, from NIST PQC standards 2024)

- Quantum-broken (Shor): RSA, DH, DSA, ECDSA, ECDH, ECC → migrate.
- Quantum-weakened (Grover): AES-128, 3DES → increase key size.
- Quantum-safe today: AES-256, SHA-256/384/512, SHA3.
- Classically broken: MD5, SHA-1, DES → migrate regardless.
- PQC replacements: KEM/key-exchange → `ML-KEM` (FIPS 203); signatures → `ML-DSA`
  (FIPS 204) / `SLH-DSA` (FIPS 205). Assets already on these are `pqc_ready`.

## Gantree

```
PqcMesh // PQC migration compatibility mesh — beachhead (in-progress) @v:0.1
    Models // canonical schema + NIST reference tables (designing)
        CryptoAssetRecord // normalized per-device crypto asset (designing)
        ALGORITHM_TABLE // algorithm -> quantum verdict + severity (reference) (designing)
        PQC_REPLACEMENT // vulnerable family -> NIST PQC target (reference) (designing)
        ROLE_TABLE // migration path -> accountable role (reference) (designing)
        MigrationPlan / LedgerEntry / MeshReport // outputs (designing)
    Adapters // L11 domain transplant: inventory event -> canonical (designing)
        normalize_asset // map one raw record via a source adapter (designing)
        ADAPTERS // registry: cmdb_like, sbom_like, cryptoscan_like, generic (designing)
    Assess // L6 gap: per-asset migration assessment (designing)
        quantum_verdict // algorithm -> broken/weakened/safe/pqc_ready (designing)
        hndl_risk // data+device lifetime vs quantum horizon (designing)
        recommend_path // crypto_agility/updatability/lifetime -> path (designing)
        assign_role // path -> accountable role (designing)
        priority // severity x hndl x remaining lifetime (designing)
    Price // L19 aggregation: migration effort + rollups (designing)
        effort_for // indicative effort per path (designing)
        aggregate // rollups per owner / per path / per verdict (designing)
    Audit // L13 frequency shift: continuous evidence (designing)
        build_ledger / ledger_head / verify_ledger // hash chain (designing)
    Validate // input validation (designing)
    Mesh // orchestrator: ingest -> normalize -> assess -> price -> audit (designing)
        run_mesh / render_markdown (designing)
    CLI // sample / run / verify-ledger (designing)
    Tests // pytest: adapters, assess, price, audit tamper, mesh, cli (designing)
    Docs // README, PROJECT_REPORT, pyproject, LICENSE, examples, CI (designing)
```

## PPR — core nodes

```python
Verdict = Literal["quantum_broken", "quantum_weakened", "quantum_safe", "pqc_ready", "classically_broken"]
MigrationPath = Literal["in_place_pqc", "hybrid", "replace_device", "isolate_compensate"]

@dataclass(frozen=True)
class CryptoAssetRecord:
    asset_id: str
    owner: str               # team / operator accountable for the device fleet
    device_class: str        # ot, medical, automotive, satellite, meter, generic
    algorithm: str           # rsa2048, ecdsa_p256, aes128, ml_kem_768, ...
    purpose: str             # confidentiality | integrity | key_exchange | signature
    device_lifetime_years: float
    data_lifetime_years: float
    crypto_agile: bool       # can swap algorithm without hardware change
    firmware_updatable: bool
    timestamp: str           # carried verbatim
    source: str
    metadata: dict

# --- L6 gap: assessment -----------------------------------------------------
def quantum_verdict(algorithm: str) -> tuple[str, int]:
    """Algorithm -> (verdict, severity 0..3) from ALGORITHM_TABLE; unknown -> broken (conservative)."""

def hndl_risk(rec, verdict) -> str:
    """harvest-now-decrypt-later: high if confidentiality data outlives the quantum
    horizon and the asset is quantum_broken/weakened; signatures carry low HNDL."""
    # criteria: integrity/signature purpose never 'high' HNDL; pqc_ready -> 'none'

def recommend_path(rec, verdict) -> str:
    """crypto_agile -> in_place_pqc/hybrid; not agile but updatable -> hybrid/replace;
    not updatable + long lifetime -> replace_device; cannot replace -> isolate_compensate."""

def priority(rec, verdict, hndl) -> float:
    """severity * hndl_weight * min(remaining_lifetime, QUANTUM_HORIZON). Higher = sooner."""

# --- orchestrator -----------------------------------------------------------
def run_mesh(batch: dict) -> MeshReport:
    raw → validate → normalize_asset* → assess* → effort/price* → aggregate → build_ledger → MeshReport
    # acceptance_criteria:
    #   - deterministic: same batch -> byte-identical report (given same timestamps)
    #   - every asset carries verdict + path + accountable role + priority
    #   - ledger verifies intact for an untampered run
    #   - report.summary_dict() is JSON-serializable
```

## Acceptance criteria (project)

- `pqcmesh sample -o examples/inventory_sample.json` writes a valid batch.
- `pqcmesh run -i examples/inventory_sample.json` emits a JSON report with per-path /
  per-owner migration rollups, a prioritized asset list, and a ledger head; exit 0.
- `pqcmesh verify-ledger -i <report>` reports `intact` for untampered, non-zero exit on tamper.
- `pytest -q` green, incl. a ledger-tamper test and quantum-verdict correctness tests.
- Stdlib only (`dependencies = []`); deterministic given input timestamps.

## Non-goals

No live scanning, no real key replacement, no network/DB. Reference data are
indicative planning coefficients from public NIST PQC standards, not a crypto audit
or compliance certification.

# PqcMesh

![PqcMesh infographic](assets/PqcMesh_infographic.svg)

**A Post-Quantum Cryptography migration compatibility mesh — beachhead adapter.**

PQC readiness is entering procurement, but nothing exposes a **migration path for
long-lived embedded and field devices** — OT controllers, meters, medical, automotive,
satellites — that live 10–30 years, often lack crypto-agility, and ship quantum-vulnerable
RSA/ECC. Each inventory source (CMDB, SBOM, crypto scanner) describes them differently,
so nobody owns a per-device migration path, its urgency, or its evidence.

PqcMesh takes a heterogeneous device inventory and deterministically:

1. **normalizes** it into one canonical crypto-asset record — *L11 domain transplant* (adapters),
2. **assesses** each asset — quantum verdict, HNDL risk, migration path, accountable role,
   NIST PQC target, priority — *the L6 gap* (assessment),
3. **prices** the migration effort and rolls it up into a shared plan — *L19 aggregation*, and
4. **folds** it into an append-only, hash-chained **migration evidence ledger** — *L13 frequency shift*.

Reference data come from public **NIST PQC standards** (FIPS 203 ML-KEM, FIPS 204 ML-DSA,
FIPS 205 SLH-DSA). It produces an auditable migration plan and evidence trail — **not** a
cryptographic audit or compliance certification.

## Install

```bash
pip install -e .
```

No third-party dependencies (Python ≥ 3.10, standard library only).

## Quick start

```bash
# 1. write a sample mixed-source inventory
pqcmesh sample -o examples/inventory_sample.json

# 2. run the mesh -> JSON report (verdicts, rollups, prioritized list, ledger head)
pqcmesh run -i examples/inventory_sample.json

# 3. a full report (plans + full ledger) or a markdown report
pqcmesh run -i examples/inventory_sample.json --full -o report.json
pqcmesh run -i examples/inventory_sample.json --markdown -o report.md

# 4. verify the migration evidence ledger has not been tampered with
pqcmesh verify-ledger -i report.json
```

Example summary for the bundled sample (7 assets, 3 sources):

```json
{
  "asset_count": 7,
  "total_effort_days": 30.0,
  "count_by_verdict": {
    "quantum_broken": 3, "quantum_weakened": 2, "quantum_safe": 1, "pqc_ready": 1
  },
  "ledger_head": "7bdb6624…"
}
```

See [`examples/migration_report.md`](examples/migration_report.md) for the rendered report.

## What it decides per asset

| Step | Output | Reference |
|---|---|---|
| Quantum verdict | `quantum_broken` (RSA/ECC/DH), `quantum_weakened` (AES-128/3DES), `quantum_safe` (AES-256/SHA-2/3), `pqc_ready` (ML-KEM/ML-DSA/SLH-DSA), `classically_broken` (MD5/SHA-1/DES) | `ALGORITHM_TABLE` |
| HNDL risk | harvest-now-decrypt-later: high only when harvestable (confidentiality/key-exchange) data outlives the quantum horizon; signatures/integrity carry low/none | `assess.hndl_risk` |
| Migration path | `in_place_pqc` · `hybrid` · `replace_device` · `isolate_compensate`, from crypto-agility, firmware updatability, and remaining lifetime | `assess.recommend_path` |
| Accountable role | `crypto-steward` · `procurement-owner` · `field-ops-commander` | `ROLE_TABLE` |
| PQC target | `ML-KEM` (key exchange), `ML-DSA` (signatures), AES-256 upgrade (symmetric) | `PQC_REPLACEMENT` |
| Priority | severity × HNDL weight × exposure years (capped at the quantum horizon) | `assess.priority` |

## Evidence ledger

Every assessed asset is folded into a hash chain:

```
entry[0].prev_hash = sha256(batch_id)
entry[i].entry_hash = sha256(prev_hash + canonical_payload)
entry[i].prev_hash = entry[i-1].entry_hash
```

`verify-ledger` recomputes the whole chain; any flipped field, reordering, or wrong
genesis is reported as a tamper error with a non-zero exit code — so a migration record
stays trustworthy across procurement cycles.

## Reference coefficients are evidence, not a crypto audit

`ALGORITHM_TABLE`, `PQC_REPLACEMENT`, `ROLE_TABLE`, `EFFORT_DAYS`, and
`QUANTUM_HORIZON_YEARS` are *published planning coefficients* derived from public NIST
PQC standards, surfaced in every report's `evidence` block. They are indicative defaults
for planning, not a cryptographic assessment or a legal assignment of liability.

## Provenance

Generated from IdeaFirst `IDEA-002` — *Quantum Security Autonomous Compatibility Mesh*.
Round chain: `TCX-20260608-001 → IDX-20260608-001 → CIX-20260608-002 → EVX-20260609-001`.
Lens stack `L20_MultiStack` = `L11_DomainTransplant` + `L19_Aggregation` + `L13_FrequencyShift`.

## License

MIT — see [LICENSE](LICENSE).

# VERIFY — PqcMesh

3-perspective cross-verification of the PqcMesh beachhead (PGF verify step).

## 1. Acceptance criteria (from DESIGN PPR)

| # | Criterion | Result |
|---|---|---|
| AC1 | `pqcmesh sample -o ...` writes a valid batch | ✅ 7-asset mixed-source inventory |
| AC2 | `pqcmesh run -i ...` emits JSON with per-path/per-owner rollups + prioritized list + ledger head, exit 0 | ✅ exit 0 |
| AC3a | `verify-ledger` reports `intact` for untampered | ✅ "intact — 7 ledger entries verify" |
| AC3b | `verify-ledger` non-zero exit on tamper | ✅ exit 1, `LEDGER_HASH` error |
| AC4 | `pytest -q` green incl. tamper + verdict tests | ✅ 40 passed |
| AC5 | stdlib only, deterministic | ✅ argparse/hashlib/json/sys/collections/dataclasses/pathlib/typing; run twice → identical |

## 2. Code quality

- Single responsibility per module; reference data (ALGORITHM_TABLE, PQC_REPLACEMENT,
  ROLE_TABLE, EFFORT_DAYS, QUANTUM_HORIZON_YEARS) labelled as published evidence.
- Verdicts trace to public NIST PQC standards (FIPS 203 ML-KEM / 204 ML-DSA / 205 SLH-DSA);
  conservative default (unknown → quantum_broken/severity 3).
- Frozen dataclasses + `to_dict`/`summary_dict`; deterministic key ordering and a
  stable priority sort (`-priority, asset_id`).
- HNDL logic correctly distinguishes harvestable confidentiality/key-exchange from
  non-harvestable signature/integrity.

## 3. Architecture (DESIGN Gantree ↔ implementation)

| DESIGN node | Module | Lens |
|---|---|---|
| Models | `models.py` | schema + NIST reference evidence |
| Adapters | `adapters.py` | L11 DomainTransplant |
| Assess | `assess.py` | L6 gap (verdict/HNDL/path/role/priority) |
| Price | `price.py` | L19 Aggregation |
| Audit | `audit.py` | L13 FrequencyShift (hash chain) |
| Validate / Mesh / CLI | `validate.py` / `mesh.py` / `cli.py` | orchestration |

Pipeline matches DESIGN: `ingest → validate → normalize → assess → price → aggregate → build_ledger → MeshReport`.

## Verdict

**passed** — all acceptance criteria met, 40/40 tests green, structure matches DESIGN.
`review_iterations = 0`, no unresolved issues. One spurious validator warning on
SBOM-nested algorithms was found and fixed during verify (now reads `component.algorithm`).

## Scope honesty (non-goals held)

Indicative migration plan and evidence trail from public reference data only — no live
scanning, no real key replacement, no cryptographic audit or compliance certification.

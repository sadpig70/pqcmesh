# PROJECT REPORT — PqcMesh

## 1. Origin

| Field | Value |
|---|---|
| Source idea | `IDEA-002` — Quantum Security Autonomous Compatibility Mesh (L6_Gap) |
| Source insight | `INS-L6-002` |
| Round chain | `SDX v1.0-union → TCX-20260608-001 → IDX-20260608-001 → CIX-20260608-002 → EVX-20260609-001` |
| EVX disposition | consensus winner == innovation winner (14/14 votes, mean 8.314) |
| Lens stack | `L20_MultiStack` = `L11_DomainTransplant` + `L19_Aggregation` + `L13_FrequencyShift` |

## 2. The gap addressed

PQC readiness is entering procurement, but the trend evidence exposes no migration path
for long-lived embedded and field devices. These assets live 10–30 years, often lack
crypto-agility, and are reported differently by every inventory source. PqcMesh fills the
gap with a deterministic, auditable assessment that names — per device — the quantum
verdict, the harvest-now-decrypt-later risk, the migration path, the accountable role,
the NIST PQC target, and the priority.

## 3. Mechanism → implementation

| Lens move | Implementation |
|---|---|
| L11 — transplant a compatibility mesh into PQC migration | `adapters.py`: cmdb/sbom/cryptoscan/generic → one `CryptoAssetRecord` |
| L6 gap — expose the per-device migration path | `assess.py` + reference tables: verdict, HNDL, path, role, PQC target, priority |
| L19 — aggregate isolated assets into a shared plan | `price.py`: effort per path + rollups by path / owner / verdict |
| L13 — make it continuous, not one-off | `audit.py`: append-only sha256 hash chain + `verify_ledger` tamper detection |

Pipeline (`mesh.py`): `ingest → validate → normalize → assess → price → aggregate → build_ledger → MeshReport`.

## 4. Reference data (public NIST PQC standards, 2024)

- Quantum-broken (Shor): RSA, DH, DSA, ECDSA, ECDH, ECC.
- Quantum-weakened (Grover): AES-128, 3DES.
- Quantum-safe: AES-256, SHA-256/384/512, SHA3.
- Classically broken: MD5, SHA-1, DES.
- PQC targets: ML-KEM (FIPS 203), ML-DSA (FIPS 204), SLH-DSA (FIPS 205).

## 5. Deliverables

```
pqcmesh/
  src/pqcmesh/   models, adapters, assess, price, audit, validate, mesh, cli, __main__
  tests/         4 files, 40 tests (adapters, assess/verdicts, audit+price, mesh+cli)
  examples/      inventory_sample.json, migration_report.json, migration_report.md
  .pgf/          DESIGN, VERIFY, status JSON
  pyproject.toml, README.md (+ infographic), LICENSE, .github/workflows/ci.yml
```

## 6. Verification

| Perspective | Result |
|---|---|
| Acceptance criteria (AC1–AC5) | ✅ all met |
| Tests (`pytest -q`) | ✅ 40 passed |
| Determinism | ✅ same batch → byte-identical `--full` report |
| Ledger tamper detection | ✅ flipped field → `LEDGER_HASH` error, exit 1 |
| Dependencies | ✅ standard library only |

Detail: [`.pgf/VERIFY-PqcMesh.md`](.pgf/VERIFY-PqcMesh.md).

## 7. Risk mitigations (from EVX)

- **R1 (scope creep)** → one narrow beachhead with published adapter boundaries
  (`ADAPTERS` registry), batch ingest only.
- **R2 (regulated buyers need proof)** → hash-chained evidence ledger + audit export +
  markdown report are the first product surface; no compliance claims.
- **R3 (incumbents copy the interface)** → defensible asset is the normalization +
  verdict/HNDL/path reference data, extensible per source and per algorithm.

## 8. Non-goals

No live scanning, no real key replacement, no network/DB. Reference data are indicative
planning coefficients from public NIST standards, not a cryptographic audit or compliance
certification.

## 9. Next steps

- More source adapters (CycloneDX CBOM, TLS scan exports, certificate inventories).
- Operator-supplied algorithm policy and effort coefficients to replace indicative defaults.
- Stream mode: append to an existing ledger across successive scans (true L13 continuity).
- Per-device-class quantum horizons (e.g. shorter for high-value data).

# PqcMesh PQC Migration & Audit Report — `pqc-demo-001`

- Assets assessed: **7**
- Total indicative effort: **30.0 person-days**
- Ledger head: `7bdb662409f98ba828f624c1625926cfeef463b7143b76cefb83c210b109b45e`

## Quantum verdict distribution

| Verdict | Count |
|---|---:|
| pqc_ready | 1 |
| quantum_broken | 3 |
| quantum_safe | 1 |
| quantum_weakened | 2 |

## Migration effort by path

| Path | Count | Effort (days) |
|---|---:|---:|
| hybrid | 2 | 6.0 |
| in_place_pqc | 2 | 2.0 |
| isolate_compensate | 1 | 2.0 |
| replace_device | 2 | 20.0 |

## Top migration priorities

| Asset | Algorithm | Verdict | HNDL | Path | Accountable | Priority |
|---|---|---|---|---|---|---:|
| ot-plc-01 | rsa2048 | quantum_broken | high | replace_device | procurement-owner | 75.00 |
| sat-link-02 | ecdh_p256 | quantum_broken | high | replace_device | procurement-owner | 75.00 |
| gateway-tls | aes128 | quantum_weakened | high | hybrid | crypto-steward | 50.00 |
| meter-9000 | ecdsa_p256 | quantum_broken | low | hybrid | crypto-steward | 30.00 |
| legacy-vpn | 3des | quantum_weakened | low | isolate_compensate | field-ops-commander | 6.00 |
| hsm-pqc-01 | ml_kem_768 | pqc_ready | none | in_place_pqc | crypto-steward | 0.00 |
| vpn-core | aes256 | quantum_safe | none | in_place_pqc | crypto-steward | 0.00 |

## Integrity: intact

- No validation issues; ledger verifies intact.

> Indicative migration plan and evidence trail from public NIST PQC reference data — not a cryptographic audit or compliance certification.


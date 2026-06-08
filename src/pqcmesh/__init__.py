"""PqcMesh: a Post-Quantum Cryptography migration compatibility mesh (beachhead).

PqcMesh is the narrow beachhead node of the Quantum Security Autonomous Compatibility
Mesh (IDEA-002). PQC readiness is entering procurement, but no one exposes a migration
path for long-lived embedded and field devices. PqcMesh takes heterogeneous device /
crypto-asset inventory and deterministically:

  1. normalizes it into one canonical crypto-asset record (L11 domain transplant),
  2. assesses each asset — quantum verdict, HNDL risk, migration path, accountable
     role, NIST PQC target, priority (the L6 gap),
  3. prices the migration effort and rolls it up into a shared plan (L19 aggregation), and
  4. folds it into an append-only hash-chained migration evidence ledger (L13 frequency shift).

Reference data come from public NIST PQC standards (FIPS 203/204/205). It produces an
auditable migration plan and evidence trail, not a cryptographic audit or compliance
certification.
"""

from __future__ import annotations

__version__ = "0.1.0"

__all__ = ["__version__"]

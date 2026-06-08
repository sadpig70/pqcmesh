"""PqcMesh command line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .audit import entry_from_dict, verify_ledger
from .mesh import render_markdown, run_mesh
from .validate import has_errors


def sample_batch() -> dict:
    """A small mixed-source inventory covering the verdict and path spectrum."""
    return {
        "batch_id": "pqc-demo-001",
        "assets": [
            {"asset_id": "ot-plc-01", "source": "cmdb_like", "owner": "plant-east",
             "device_class": "ot", "algorithm": "rsa2048", "purpose": "key_exchange",
             "device_lifetime_years": 20, "data_lifetime_years": 15,
             "crypto_agile": False, "firmware_updatable": False, "timestamp": "2026-06-09T09:00:00Z"},
            {"asset_id": "meter-9000", "source": "cmdb_like", "owner": "metering",
             "device_class": "meter", "algorithm": "ecdsa_p256", "purpose": "signature",
             "device_lifetime_years": 15, "data_lifetime_years": 2,
             "crypto_agile": False, "firmware_updatable": True, "timestamp": "2026-06-09T09:00:01Z"},
            {"asset_id": "gateway-tls", "source": "cryptoscan_like", "owner": "netops",
             "device_class": "gateway", "primitive": "aes", "keysize": 128, "purpose": "confidentiality",
             "device_lifetime_years": 6, "data_lifetime_years": 12,
             "crypto_agile": True, "firmware_updatable": True, "timestamp": "2026-06-09T09:00:02Z"},
            {"asset_id": "sat-link-02", "source": "sbom_like", "owner": "space-ops",
             "device_class": "satellite", "component": {"algorithm": "ecdh_p256"},
             "purpose": "key_exchange", "device_lifetime_years": 25, "data_lifetime_years": 25,
             "crypto_agile": False, "firmware_updatable": False, "timestamp": "2026-06-09T09:00:03Z"},
            {"asset_id": "vpn-core", "source": "cryptoscan_like", "owner": "netops",
             "device_class": "gateway", "primitive": "aes", "keysize": 256, "purpose": "confidentiality",
             "device_lifetime_years": 6, "data_lifetime_years": 6,
             "crypto_agile": True, "firmware_updatable": True, "timestamp": "2026-06-09T09:00:04Z"},
            {"asset_id": "hsm-pqc-01", "source": "cmdb_like", "owner": "security",
             "device_class": "hsm", "algorithm": "ml_kem_768", "purpose": "key_exchange",
             "device_lifetime_years": 8, "data_lifetime_years": 8,
             "crypto_agile": True, "firmware_updatable": True, "timestamp": "2026-06-09T09:00:05Z"},
            {"asset_id": "legacy-vpn", "source": "cmdb_like", "owner": "netops",
             "device_class": "gateway", "algorithm": "3des", "purpose": "confidentiality",
             "device_lifetime_years": 2, "data_lifetime_years": 3,
             "crypto_agile": False, "firmware_updatable": False, "timestamp": "2026-06-09T09:00:06Z"},
        ],
        "metadata": {"schema_version": "pqcmesh.batch.v0.1"},
    }


def cmd_sample(args: argparse.Namespace) -> int:
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sample_batch(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {path}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    batch = json.loads(Path(args.input).read_text(encoding="utf-8"))
    report = run_mesh(batch)
    if args.markdown:
        output = render_markdown(report)
    else:
        payload = report.to_dict() if args.full else report.summary_dict()
        output = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(output + "\n", encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        print(output)
    return 1 if has_errors(report.issues) else 0


def cmd_verify_ledger(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    entries = [entry_from_dict(e) for e in data.get("ledger", [])]
    genesis = data.get("batch_id", "GENESIS")
    issues = verify_ledger(entries, genesis=genesis)
    if issues:
        print(f"TAMPERED — {len(issues)} issue(s):")
        for issue in issues:
            print(f"  [{issue.severity}] {issue.code} {issue.message}")
        return 1
    print(f"intact — {len(entries)} ledger entries verify against head")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pqcmesh",
        description="Post-Quantum Cryptography migration compatibility mesh (beachhead).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_sample = sub.add_parser("sample", help="write a sample inventory batch")
    p_sample.add_argument("-o", "--output", default="examples/inventory_sample.json")
    p_sample.set_defaults(func=cmd_sample)

    p_run = sub.add_parser("run", help="run the mesh over an inventory batch")
    p_run.add_argument("-i", "--input", required=True)
    p_run.add_argument("-o", "--output", default=None, help="write report (default: stdout)")
    p_run.add_argument("--full", action="store_true", help="include plans + full ledger")
    p_run.add_argument("--markdown", action="store_true", help="render a markdown report")
    p_run.set_defaults(func=cmd_run)

    p_verify = sub.add_parser("verify-ledger", help="verify a report's ledger integrity")
    p_verify.add_argument("-i", "--input", required=True, help="a --full JSON report")
    p_verify.set_defaults(func=cmd_verify_ledger)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

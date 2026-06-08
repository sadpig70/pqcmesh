"""Input validation for an inventory batch before it enters the mesh."""

from __future__ import annotations

from typing import Any

from .models import ALGORITHM_TABLE, ValidationIssue


def validate_batch(batch: dict[str, Any]) -> list[ValidationIssue]:
    """Check the shape of a raw inventory batch. Errors block; warnings annotate."""
    issues: list[ValidationIssue] = []

    if not isinstance(batch, dict):
        return [ValidationIssue("BATCH_TYPE", "error", "batch must be a JSON object")]

    assets = batch.get("assets")
    if not isinstance(assets, list):
        issues.append(ValidationIssue("ASSETS_MISSING", "error", "batch.assets must be a list"))
        return issues
    if not assets:
        issues.append(ValidationIssue("ASSETS_EMPTY", "warning", "batch.assets is empty"))

    for i, asset in enumerate(assets):
        if not isinstance(asset, dict):
            issues.append(ValidationIssue("ASSET_TYPE", "error", f"assets[{i}] must be an object"))
            continue
        component = asset.get("component") or asset.get("crypto") or {}
        nested_alg = component.get("algorithm") if isinstance(component, dict) else None
        if not (asset.get("algorithm") or asset.get("alg") or asset.get("primitive") or nested_alg):
            issues.append(ValidationIssue(
                "ASSET_ALGORITHM", "warning",
                f"assets[{i}] has no algorithm — treated as unknown (assumed vulnerable)"))
        if not (asset.get("owner") or asset.get("team") or asset.get("operator")):
            issues.append(ValidationIssue(
                "ASSET_OWNER", "warning",
                f"assets[{i}] has no owner — defaults to unknown-owner"))

    return issues


def has_errors(issues: list[ValidationIssue]) -> bool:
    return any(i.severity == "error" for i in issues)


def known_algorithms() -> list[str]:
    """Sorted list of algorithm tokens the reference table recognizes."""
    return sorted(ALGORITHM_TABLE)

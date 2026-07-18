"""Frozen JSON contract loading and validation."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator, FormatChecker

from converge_core.errors import ContractError
from converge_core.ids import require_unique

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts" / "v1"


def load_json_object(path: Path) -> dict[str, Any]:
    """Load one UTF-8 JSON object."""
    try:
        value: object = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ContractError(f"{path}: cannot load JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ContractError(f"{path}: expected a JSON object")
    return cast(dict[str, Any], value)


def _validator(schema_name: str) -> Draft202012Validator:
    schema = load_json_object(CONTRACTS / schema_name)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate_schema(instance: Mapping[str, object], schema_name: str, label: str) -> None:
    """Validate an object against one frozen v1 schema."""
    errors = sorted(
        _validator(schema_name).iter_errors(dict(instance)),
        key=lambda error: [str(part) for part in error.absolute_path],
    )
    if errors:
        details = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ContractError(f"{label}: schema validation failed: {details}")


def validate_priority_locks(priority_locks: Sequence[Mapping[str, object]]) -> None:
    """Validate contract-shaped priority locks using the RunBundle definition."""
    schema = load_json_object(CONTRACTS / "run-bundle.schema.json")
    definitions = cast(dict[str, Any], schema["$defs"])
    lock_schema = cast(dict[str, Any], definitions["priorityLock"])
    lock_schema = {**lock_schema, "$defs": definitions}
    validator = Draft202012Validator(lock_schema, format_checker=FormatChecker())
    for index, lock in enumerate(priority_locks):
        errors = sorted(
            validator.iter_errors(dict(lock)),
            key=lambda error: [str(part) for part in error.absolute_path],
        )
        if errors:
            details = "; ".join(error.message for error in errors)
            raise ContractError(f"priority_locks/{index}: {details}")


def canonical_json_bytes(value: Mapping[str, object]) -> bytes:
    """Encode canonical approval JSON."""
    try:
        return json.dumps(
            dict(value),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ContractError(f"value is not canonical JSON: {exc}") from exc


def json_clone(value: Mapping[str, object]) -> dict[str, Any]:
    """Deep-copy a JSON object without preserving caller-owned aliases."""
    try:
        encoded = json.dumps(dict(value), ensure_ascii=False, allow_nan=False)
        cloned: object = json.loads(encoded)
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ContractError(f"value is not JSON-compatible: {exc}") from exc
    return cast(dict[str, Any], cloned)


def validate_run_bundle_references(bundle: Mapping[str, object]) -> None:
    """Enforce key cross-reference invariants beyond JSON Schema."""
    validate_schema(bundle, "run-bundle.schema.json", "RunBundle")
    data = cast(dict[str, Any], dict(bundle))
    term_ids = require_unique((str(term["term_id"]) for term in data["proposal"]["terms"]), "terms")
    agent_ids = require_unique((str(agent["agent_id"]) for agent in data["agents"]), "agents")
    finding_ids = require_unique(
        (str(finding["finding_id"]) for finding in data["findings"]), "findings"
    )
    package_ids = require_unique(
        (str(package["package_id"]) for package in data["packages"]), "packages"
    )
    require_unique((str(item["approval_id"]) for item in data["approvals"]), "approvals")

    for finding in data["findings"]:
        if finding["agent_id"] not in agent_ids or finding["term_id"] not in term_ids:
            raise ContractError(f"dangling finding reference: {finding['finding_id']}")
        if finding["verdict"] == "unknown" and finding["evidence"]:
            raise ContractError(f"unknown finding has evidence: {finding['finding_id']}")
        if finding["verdict"] != "unknown" and not finding["evidence"]:
            raise ContractError(f"non-unknown finding lacks evidence: {finding['finding_id']}")
    for agent in data["agents"]:
        if not set(agent["assigned_term_ids"]) <= term_ids:
            raise ContractError(f"agent has unknown assigned term: {agent['agent_id']}")
        if not set(agent["finding_ids"]) <= finding_ids:
            raise ContractError(f"agent has unknown finding: {agent['agent_id']}")
    for package in data["packages"]:
        for resolution in package["term_resolutions"]:
            if resolution["term_id"] not in term_ids:
                raise ContractError(f"package references unknown term: {package['package_id']}")
            if not set(resolution["source_finding_ids"]) <= finding_ids:
                raise ContractError(f"package references unknown finding: {package['package_id']}")
    selected = data["selected_package_id"]
    if selected is not None and selected not in package_ids:
        raise ContractError("selected_package_id does not reference a package")

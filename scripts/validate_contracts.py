"""Validate frozen schemas, benchmark integrity, and golden RunBundle semantics."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts" / "v1"
BENCHMARK = ROOT / "benchmark" / "acme-v1"


class ContractValidationError(RuntimeError):
    """Raised when a frozen contract or benchmark invariant is invalid."""


def load_json(path: Path) -> dict[str, Any]:
    """Load a JSON object from a UTF-8 file."""
    value: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ContractValidationError(f"{path}: expected a JSON object")
    return value


def validate_schema(instance: Mapping[str, Any], schema_path: Path, label: str) -> None:
    """Validate an instance with the repository's JSON Schema dialect."""
    schema = load_json(schema_path)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.absolute_path))
    if errors:
        details = "\n".join(
            f"  - {label}:{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ContractValidationError(f"Schema validation failed:\n{details}")


def sha256_bytes(content: bytes) -> str:
    """Return a lowercase SHA-256 digest."""
    return hashlib.sha256(content).hexdigest()


def normalize_text(value: str) -> str:
    """Collapse presentation whitespace before matching a quoted Markdown/JSON excerpt."""
    return " ".join(value.split())


def canonical_package_digest(contract_version: str, package: Mapping[str, Any]) -> str:
    """Compute the approval digest for the exact frozen package fields."""
    keys = (
        "package_id",
        "term_resolutions",
        "required_approval_roles",
        "economics",
        "obligation_previews",
    )
    payload = {"contract_version": contract_version, **{key: package[key] for key in keys}}
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return sha256_bytes(encoded)


def require_unique(values: Iterable[str], label: str) -> set[str]:
    """Return values as a set and reject duplicates."""
    items = list(values)
    result = set(items)
    if len(items) != len(result):
        raise ContractValidationError(f"{label}: duplicate IDs are not allowed")
    return result


def validate_registry() -> tuple[dict[str, Any], dict[str, str]]:
    """Validate artifact paths and digests and return searchable artifact text."""
    registry = load_json(BENCHMARK / "artifact-registry.json")
    artifacts = registry.get("artifacts")
    if not isinstance(artifacts, list):
        raise ContractValidationError("artifact-registry.json: artifacts must be an array")

    artifact_ids = require_unique(
        (str(item["artifact_id"]) for item in artifacts), "artifact registry"
    )
    texts: dict[str, str] = {}
    for item in artifacts:
        artifact_id = str(item["artifact_id"])
        path = (BENCHMARK / str(item["path"])).resolve()
        if BENCHMARK.resolve() not in path.parents:
            raise ContractValidationError(f"{artifact_id}: artifact path escapes benchmark")
        if not path.is_file():
            raise ContractValidationError(f"{artifact_id}: missing artifact {path}")
        content = path.read_bytes()
        actual_digest = sha256_bytes(content)
        if actual_digest != item["sha256"]:
            raise ContractValidationError(
                f"{artifact_id}: digest mismatch, expected {item['sha256']}, got {actual_digest}"
            )
        texts[artifact_id] = content.decode("utf-8")

    scopes = registry.get("agent_scopes")
    if not isinstance(scopes, dict):
        raise ContractValidationError("artifact-registry.json: agent_scopes must be an object")
    for agent_id, allowed in scopes.items():
        if not isinstance(allowed, list) or not set(map(str, allowed)) <= artifact_ids:
            raise ContractValidationError(f"{agent_id}: invalid artifact allowlist")
    return registry, texts


def validate_run_bundle(
    bundle: Mapping[str, Any],
    label: str,
    registry: Mapping[str, Any],
    artifact_texts: Mapping[str, str],
) -> None:
    """Validate semantic references, evidence, digests, approvals, and derived metrics."""
    validate_schema(bundle, CONTRACTS / "run-bundle.schema.json", label)

    term_ids = require_unique(
        (str(term["term_id"]) for term in bundle["proposal"]["terms"]), f"{label} terms"
    )
    agent_ids = require_unique(
        (str(agent["agent_id"]) for agent in bundle["agents"]), f"{label} agents"
    )
    finding_ids = require_unique(
        (str(finding["finding_id"]) for finding in bundle["findings"]), f"{label} findings"
    )
    package_ids = require_unique(
        (str(package["package_id"]) for package in bundle["packages"]), f"{label} packages"
    )
    approval_ids = require_unique(
        (str(approval["approval_id"]) for approval in bundle["approvals"]),
        f"{label} approvals",
    )

    scope_map = {
        str(agent_id): set(map(str, allowed))
        for agent_id, allowed in registry["agent_scopes"].items()
    }
    registry_digests = {
        str(item["artifact_id"]): str(item["sha256"]) for item in registry["artifacts"]
    }

    for finding in bundle["findings"]:
        agent_id = str(finding["agent_id"])
        term_id = str(finding["term_id"])
        if agent_id not in agent_ids or term_id not in term_ids:
            raise ContractValidationError(
                f"{label}: dangling finding reference {finding['finding_id']}"
            )
        evidence = finding["evidence"]
        if finding["verdict"] == "unknown":
            if evidence or not finding["searched_artifact_ids"] or not finding["missing_evidence"]:
                raise ContractValidationError(f"{label}: malformed unknown {finding['finding_id']}")
        elif not evidence:
            raise ContractValidationError(f"{label}: non-unknown finding lacks evidence")
        for source in evidence:
            artifact_id = str(source["artifact_id"])
            if artifact_id not in scope_map.get(agent_id, set()):
                raise ContractValidationError(
                    f"{label}: {agent_id} cited out-of-scope artifact {artifact_id}"
                )
            if source["artifact_digest"] != registry_digests[artifact_id]:
                raise ContractValidationError(
                    f"{label}: evidence digest mismatch for {artifact_id}"
                )
            if normalize_text(str(source["excerpt"])) not in normalize_text(
                artifact_texts[artifact_id]
            ):
                raise ContractValidationError(
                    f"{label}: evidence excerpt not found in {artifact_id}"
                )

    for agent in bundle["agents"]:
        if not set(map(str, agent["assigned_term_ids"])) <= term_ids:
            raise ContractValidationError(f"{label}: agent has unknown assigned term")
        if not set(map(str, agent["finding_ids"])) <= finding_ids:
            raise ContractValidationError(f"{label}: agent has unknown finding")

    packages_by_id: dict[str, Mapping[str, Any]] = {}
    for package in bundle["packages"]:
        package_id = str(package["package_id"])
        packages_by_id[package_id] = package
        expected_digest = canonical_package_digest(str(bundle["contract_version"]), package)
        if package["package_digest"] != expected_digest:
            raise ContractValidationError(f"{label}: invalid package digest for {package_id}")
        for resolution in package["term_resolutions"]:
            if resolution["term_id"] not in term_ids:
                raise ContractValidationError(f"{label}: package references an unknown term")
            if not set(map(str, resolution["source_finding_ids"])) <= finding_ids:
                raise ContractValidationError(f"{label}: package references an unknown finding")

    selected = bundle["selected_package_id"]
    if selected is not None and selected not in package_ids:
        raise ContractValidationError(f"{label}: selected package does not exist")

    for approval in bundle["approvals"]:
        package_id = str(approval["package_id"])
        if package_id not in packages_by_id:
            raise ContractValidationError(f"{label}: approval references an unknown package")
        if approval["package_digest"] != packages_by_id[package_id]["package_digest"]:
            raise ContractValidationError(f"{label}: approval digest does not match package")

    manifest = bundle["manifest"]
    if manifest is not None:
        package_id = str(manifest["package_id"])
        if package_id != selected or package_id not in packages_by_id:
            raise ContractValidationError(f"{label}: manifest package is not the selected package")
        if manifest["package_digest"] != packages_by_id[package_id]["package_digest"]:
            raise ContractValidationError(f"{label}: manifest digest does not match package")
        roles_approved = {
            str(approval["role"])
            for approval in bundle["approvals"]
            if approval["decision"] == "approved" and approval["package_id"] == package_id
        }
        required_roles = set(map(str, packages_by_id[package_id]["required_approval_roles"]))
        if not required_roles <= roles_approved:
            raise ContractValidationError(f"{label}: manifest compiled without every required role")
        for obligation in manifest["obligations"]:
            if obligation["package_id"] != package_id:
                raise ContractValidationError(f"{label}: obligation package mismatch")
            if not set(map(str, obligation["source_term_ids"])) <= term_ids:
                raise ContractValidationError(f"{label}: obligation references unknown term")
            if not set(map(str, obligation["source_finding_ids"])) <= finding_ids:
                raise ContractValidationError(f"{label}: obligation references unknown finding")

    expected_metrics = {
        "terms_total": len(term_ids),
        "findings_total": len(finding_ids),
        "evidence_backed_findings": sum(bool(item["evidence"]) for item in bundle["findings"]),
        "blocking_findings": sum(item["verdict"] == "block" for item in bundle["findings"]),
        "conditional_findings": sum(
            item["verdict"] == "conditional" for item in bundle["findings"]
        ),
        "packages_eligible": sum(bool(item["eligible"]) for item in bundle["packages"]),
        "obligations_total": len(manifest["obligations"]) if manifest else 0,
        "obligations_with_complete_metadata": len(manifest["obligations"]) if manifest else 0,
        "checks_total": len(bundle["verification"]["checks"]),
        "checks_passed": sum(item["status"] == "pass" for item in bundle["verification"]["checks"]),
        "regressions_detected": int(bool(bundle["verification"]["regression_detected"])),
    }
    for key, expected in expected_metrics.items():
        if bundle["metrics"][key] != expected:
            raise ContractValidationError(
                f"{label}: metric {key} is {bundle['metrics'][key]}, expected {expected}"
            )

    if approval_ids and manifest is None:
        raise ContractValidationError(f"{label}: approvals exist without a compiled manifest")


def validate_all() -> None:
    """Validate every frozen input, schema, example, and semantic invariant."""
    for schema_path in sorted(CONTRACTS.glob("*.schema.json")):
        Draft202012Validator.check_schema(load_json(schema_path))

    request = load_json(BENCHMARK / "request.json")
    validate_schema(request, CONTRACTS / "decision-request.schema.json", "request.json")
    registry, artifact_texts = validate_registry()

    examples = sorted((CONTRACTS / "examples").glob("*.json"))
    if {path.name for path in examples} != {"acme-analyzed.json", "acme-verified.json"}:
        raise ContractValidationError("golden examples are missing or unexpected")
    for path in examples:
        validate_run_bundle(load_json(path), path.name, registry, artifact_texts)

    ground_truth = load_json(BENCHMARK / "ground-truth.json")
    analyzed = load_json(CONTRACTS / "examples" / "acme-analyzed.json")
    expected_packages = set(map(str, ground_truth["expected_package_ids"]))
    actual_packages = {str(item["package_id"]) for item in analyzed["packages"]}
    if expected_packages != actual_packages:
        raise ContractValidationError("analyzed golden packages do not match ground truth")
    if set(map(str, analyzed["conflict_core"]["term_ids"])) != set(
        map(str, ground_truth["required_minimal_conflict"])
    ):
        raise ContractValidationError("analyzed conflict core does not match ground truth")


def main() -> int:
    """CLI entry point."""
    validate_all()
    print("Validated contracts/v1, Acme benchmark integrity, and golden RunBundles.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

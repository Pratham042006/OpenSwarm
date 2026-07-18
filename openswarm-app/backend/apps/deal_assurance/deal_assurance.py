"""HTTP adapter for the deterministic deal-assurance service boundary."""

from __future__ import annotations

import copy
import json
import re
import shutil
import sys
from collections.abc import Callable, Mapping, Sequence
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal, TypeVar, cast

from fastapi import HTTPException, status
from jsonschema import Draft202012Validator, FormatChecker
from pydantic import BaseModel, ConfigDict
from swarm_debug import debug

from backend.config.Apps import SubApp

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]
CONTRACTS_ROOT = REPOSITORY_ROOT / "contracts" / "v1"
BENCHMARK_ROOT = REPOSITORY_ROOT / "benchmark" / "acme-v1"
RUNS_ROOT = REPOSITORY_ROOT / "runs"
BUNDLE_FILENAME = "bundle.json"
FINAL_ARTIFACT_FILENAME = "final-artifact.json"
DEMO_RUN_ID = "run_acme_demo"
ID_PATTERN = re.compile(r"^[a-z][a-z0-9_-]{2,63}$")

T = TypeVar("T")
ServiceFunctions = tuple[
    Callable[[Mapping[str, object], Sequence[Mapping[str, object]], Path], dict[str, object]],
    Callable[[Mapping[str, object], Sequence[Mapping[str, object]]], dict[str, object]],
    Callable[[Mapping[str, object], Sequence[Mapping[str, object]], Path], dict[str, object]],
    Callable[[Mapping[str, object], Path], dict[str, object]],
]


class AnalyzeBody(BaseModel):
    """Validated transport shape for an analysis request."""

    model_config = ConfigDict(extra="forbid")

    request: dict[str, Any]
    agent_findings: list[dict[str, Any]]


class FrontierBody(BaseModel):
    """Validated transport shape for frontier recomputation."""

    model_config = ConfigDict(extra="forbid")

    bundle: dict[str, Any]
    priority_locks: list[dict[str, Any]]


class ApproveBody(BaseModel):
    """Validated transport shape for human package approval."""

    model_config = ConfigDict(extra="forbid")

    bundle: dict[str, Any]
    package_id: str
    approvals: list[dict[str, Any]]


class VerifyBody(BaseModel):
    """Validated transport shape for final-artifact verification."""

    model_config = ConfigDict(extra="forbid")

    bundle: dict[str, Any]
    artifact_mode: Literal["regression", "corrected"]


class ResetBody(BaseModel):
    """Reset accepts an empty JSON object only."""

    model_config = ConfigDict(extra="forbid")


@asynccontextmanager
async def deal_assurance_lifespan():
    """Log adapter lifecycle without owning Truth Engine state."""
    debug("deal_assurance_lifespan START")
    yield
    debug("deal_assurance_lifespan END")


deal_assurance = SubApp("deal-assurance", deal_assurance_lifespan)


@lru_cache(maxsize=4)
def _validator(schema_name: str) -> Draft202012Validator:
    schema_path = CONTRACTS_ROOT / schema_name
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def _validation_message(error: Any) -> str:
    location = "/".join(map(str, error.absolute_path)) or "<root>"
    return f"{location}: {error.message}"


def _validate_contract(value: Mapping[str, object], schema_name: str, label: str) -> None:
    errors = sorted(
        _validator(schema_name).iter_errors(value),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        detail = "; ".join(_validation_message(error) for error in errors[:5])
        raise HTTPException(
            status_code=422,
            detail=f"Invalid {label}: {detail}",
        )


def _validate_service_bundle(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Truth Engine returned a non-object RunBundle.",
        )
    errors = sorted(
        _validator("run-bundle.schema.json").iter_errors(value),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        detail = "; ".join(_validation_message(error) for error in errors[:5])
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Truth Engine returned an invalid RunBundle: {detail}",
        )
    return cast(dict[str, object], value)


def _validate_id(value: object, label: str) -> str:
    if not isinstance(value, str) or ID_PATTERN.fullmatch(value) is None:
        raise HTTPException(
            status_code=422,
            detail=f"{label} must match {ID_PATTERN.pattern}",
        )
    return value


def _run_directory(run_id: str, *, create: bool) -> Path:
    safe_run_id = _validate_id(run_id, "run_id")
    root = RUNS_ROOT.resolve()
    candidate = (root / safe_run_id).resolve()
    if candidate.parent != root:
        raise HTTPException(
            status_code=422,
            detail="run_id resolves outside the runs directory.",
        )
    if create:
        candidate.mkdir(parents=True, exist_ok=True)
    return candidate


def _bundle_run_id(bundle: Mapping[str, object]) -> str:
    return _validate_id(bundle.get("run_id"), "bundle.run_id")


def _validate_bundle_input(bundle: Mapping[str, object]) -> None:
    _validate_contract(bundle, "run-bundle.schema.json", "RunBundle")


def _validate_priority_locks(priority_locks: Sequence[Mapping[str, object]]) -> None:
    for index, lock in enumerate(priority_locks):
        if set(lock) != {"term_id", "mode", "required_value"}:
            raise HTTPException(
                status_code=422,
                detail=(
                    f"priority_locks[{index}] must contain only term_id, mode, and required_value."
                ),
            )
        _validate_id(lock.get("term_id"), f"priority_locks[{index}].term_id")
        if lock.get("mode") not in {"hard", "prefer"}:
            raise HTTPException(
                status_code=422,
                detail=f"priority_locks[{index}].mode must be hard or prefer.",
            )


def _analysis_run_id(agent_findings: Sequence[Mapping[str, object]]) -> str:
    if not agent_findings:
        raise HTTPException(
            status_code=422,
            detail="agent_findings must contain at least one AgentFindingEnvelope.",
        )
    run_ids = {
        _validate_id(envelope.get("run_id"), f"agent_findings[{index}].run_id")
        for index, envelope in enumerate(agent_findings)
    }
    if len(run_ids) != 1:
        raise HTTPException(
            status_code=422,
            detail="Every AgentFindingEnvelope must use the same run_id.",
        )
    return next(iter(run_ids))


def _service_functions() -> ServiceFunctions:
    repository_path = str(REPOSITORY_ROOT)
    if repository_path not in sys.path:
        sys.path.insert(0, repository_path)
    try:
        from converge_core.service import (
            analyze,
            approve_and_compile,
            recompute_frontier,
            verify,
        )
    except ImportError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Truth Engine service is not installed in this App runtime.",
        ) from error
    return analyze, recompute_frontier, approve_and_compile, verify


def _invoke_service(operation: Callable[[], T]) -> T:
    try:
        return operation()
    except HTTPException:
        raise
    except FileNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error
    except RuntimeError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    except Exception as error:
        debug("Truth Engine adapter failure: %s", error)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Truth Engine operation failed.",
        ) from error


def _persist_bundle(bundle: object, *, expected_run_id: str) -> dict[str, object]:
    validated = _validate_service_bundle(bundle)
    actual_run_id = _bundle_run_id(validated)
    if actual_run_id != expected_run_id:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Truth Engine returned a RunBundle for a different run_id.",
        )
    run_directory = _run_directory(actual_run_id, create=True)
    destination = run_directory / BUNDLE_FILENAME
    temporary = run_directory / f".{BUNDLE_FILENAME}.tmp"
    temporary.write_text(
        json.dumps(validated, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(destination)
    return validated


def _selected_bundle(bundle: Mapping[str, object], package_id: str) -> dict[str, object]:
    selected = copy.deepcopy(dict(bundle))
    selected["selected_package_id"] = package_id
    return selected


def _validate_approval_request(payload: ApproveBody) -> None:
    run_id = _bundle_run_id(payload.bundle)
    package_id = _validate_id(payload.package_id, "package_id")
    packages = payload.bundle.get("packages")
    if not isinstance(packages, list) or package_id not in {
        package.get("package_id") for package in packages if isinstance(package, dict)
    }:
        raise HTTPException(
            status_code=422,
            detail="package_id is not present in bundle.packages.",
        )
    if not payload.approvals:
        raise HTTPException(
            status_code=422,
            detail="approvals must contain at least one PackageApproval.",
        )
    for index, approval in enumerate(payload.approvals):
        _validate_contract(approval, "approval.schema.json", f"approvals[{index}]")
        if approval.get("run_id") != run_id or approval.get("package_id") != package_id:
            raise HTTPException(
                status_code=422,
                detail=f"approvals[{index}] must match the bundle run and selected package.",
            )


def _write_final_artifact(run_directory: Path, mode: str) -> Path:
    source = BENCHMARK_ROOT / "regression" / "proposal-template.json"
    destination = run_directory / FINAL_ARTIFACT_FILENAME
    if mode == "regression":
        shutil.copyfile(source, destination)
        return destination

    artifact = json.loads(source.read_text(encoding="utf-8"))
    artifact["version"] = int(artifact["version"]) + 1
    artifact["sections"][1]["text"] = (
        "September access is a capped beta pilot with disclosed United States telemetry. "
        "Dedicated production with a 99.99% uptime service level and EU-only processing "
        "begins October 1, 2026."
    )
    destination.write_text(
        json.dumps(artifact, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return destination


def _canonical_demo_input() -> tuple[dict[str, object], list[dict[str, object]]]:
    request = json.loads((BENCHMARK_ROOT / "request.json").read_text(encoding="utf-8"))
    analyzed = json.loads(
        (CONTRACTS_ROOT / "examples" / "acme-analyzed.json").read_text(encoding="utf-8")
    )
    findings_by_agent: dict[str, list[dict[str, object]]] = {}
    for finding in analyzed["findings"]:
        findings_by_agent.setdefault(finding["agent_id"], []).append(finding)

    envelopes: list[dict[str, object]] = []
    for agent in analyzed["agents"]:
        agent_id = agent["agent_id"]
        envelopes.append(
            {
                "contract_version": analyzed["contract_version"],
                "run_id": DEMO_RUN_ID,
                "agent": {
                    "agent_id": agent_id,
                    "domain": agent["domain"],
                    "status": agent["status"],
                    "assigned_term_ids": agent["assigned_term_ids"],
                },
                "findings": findings_by_agent[agent_id],
            }
        )
    return request, envelopes


@deal_assurance.router.post("/analyze")
def analyze_route(payload: AnalyzeBody) -> dict[str, object]:
    _validate_contract(payload.request, "decision-request.schema.json", "DecisionRequest")
    for index, envelope in enumerate(payload.agent_findings):
        _validate_contract(
            envelope,
            "agent-finding.schema.json",
            f"agent_findings[{index}]",
        )
    run_id = _analysis_run_id(payload.agent_findings)
    run_directory = _run_directory(run_id, create=True)
    analyze, _, _, _ = _service_functions()
    result = _invoke_service(
        lambda: analyze(payload.request, payload.agent_findings, run_directory)
    )
    return _persist_bundle(result, expected_run_id=run_id)


@deal_assurance.router.post("/frontier")
def frontier_route(payload: FrontierBody) -> dict[str, object]:
    _validate_bundle_input(payload.bundle)
    _validate_priority_locks(payload.priority_locks)
    _run_directory(_bundle_run_id(payload.bundle), create=True)
    _, recompute_frontier, _, _ = _service_functions()
    result = _invoke_service(lambda: recompute_frontier(payload.bundle, payload.priority_locks))
    return _persist_bundle(result, expected_run_id=_bundle_run_id(payload.bundle))


@deal_assurance.router.post("/approve")
def approve_route(payload: ApproveBody) -> dict[str, object]:
    _validate_bundle_input(payload.bundle)
    _validate_approval_request(payload)
    run_directory = _run_directory(_bundle_run_id(payload.bundle), create=True)
    selected = _selected_bundle(payload.bundle, payload.package_id)
    _, _, approve_and_compile, _ = _service_functions()
    result = _invoke_service(
        lambda: approve_and_compile(selected, payload.approvals, run_directory)
    )
    return _persist_bundle(result, expected_run_id=_bundle_run_id(payload.bundle))


@deal_assurance.router.post("/verify")
def verify_route(payload: VerifyBody) -> dict[str, object]:
    _validate_bundle_input(payload.bundle)
    run_directory = _run_directory(_bundle_run_id(payload.bundle), create=True)
    final_artifact_path = _write_final_artifact(run_directory, payload.artifact_mode)
    _, _, _, verify = _service_functions()
    result = _invoke_service(lambda: verify(payload.bundle, final_artifact_path))
    return _persist_bundle(result, expected_run_id=_bundle_run_id(payload.bundle))


@deal_assurance.router.post("/reset")
def reset_route(_payload: ResetBody) -> dict[str, object]:
    run_directory = _run_directory(DEMO_RUN_ID, create=False)
    if run_directory.is_dir():
        shutil.rmtree(run_directory)
    run_directory.mkdir(parents=True)

    request, envelopes = _canonical_demo_input()
    for index, envelope in enumerate(envelopes):
        _validate_contract(
            envelope,
            "agent-finding.schema.json",
            f"canonical agent_findings[{index}]",
        )
    analyze, _, _, _ = _service_functions()
    result = _invoke_service(lambda: analyze(request, envelopes, run_directory))
    return _persist_bundle(result, expected_run_id=DEMO_RUN_ID)


@deal_assurance.router.get("/runs/{run_id}")
def get_run_route(run_id: str) -> dict[str, object]:
    run_directory = _run_directory(run_id, create=False)
    snapshot = run_directory / BUNDLE_FILENAME
    if not snapshot.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found.")
    try:
        value = json.loads(snapshot.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Persisted run snapshot is unreadable.",
        ) from error
    return _validate_service_bundle(value)

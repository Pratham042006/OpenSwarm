"""Run-scoped artifact copying, digest checks, and evidence validation."""

from __future__ import annotations

import hashlib
import shutil
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from converge_core.contracts import ROOT, load_json_object
from converge_core.errors import ArtifactError, EvidenceIntegrityError, ScopeError
from converge_core.ids import require_unique

CANONICAL_BENCHMARK = ROOT / "benchmark" / "acme-v1"


def sha256_bytes(content: bytes) -> str:
    """Return a lowercase SHA-256 digest."""
    return hashlib.sha256(content).hexdigest()


def normalize_text(value: str) -> str:
    """Collapse presentation whitespace for exact excerpt matching."""
    return " ".join(value.split())


@dataclass(frozen=True)
class Artifact:
    """One verified artifact registry record."""

    artifact_id: str
    path: Path
    digest: str
    text: str


@dataclass(frozen=True)
class ArtifactRegistry:
    """Verified artifacts and per-agent allowlists for a run."""

    root: Path
    artifacts: Mapping[str, Artifact]
    scopes: Mapping[str, frozenset[str]]


def _safe_artifact_path(root: Path, relative: str, artifact_id: str) -> Path:
    path = (root / relative).resolve()
    if root.resolve() not in path.parents:
        raise ArtifactError(f"{artifact_id}: registry path escapes benchmark root")
    if not path.is_file():
        raise ArtifactError(f"{artifact_id}: missing artifact {path}")
    return path


def load_registry(root: Path) -> ArtifactRegistry:
    """Load and verify every artifact and scope in a run-scoped benchmark copy."""
    registry = load_json_object(root / "artifact-registry.json")
    raw_artifacts = registry.get("artifacts")
    raw_scopes = registry.get("agent_scopes")
    if not isinstance(raw_artifacts, list) or not isinstance(raw_scopes, dict):
        raise ArtifactError("artifact registry has invalid artifacts or agent_scopes")
    require_unique(
        (str(item["artifact_id"]) for item in raw_artifacts if isinstance(item, dict)),
        "artifact registry",
    )
    artifacts: dict[str, Artifact] = {}
    for raw in raw_artifacts:
        if not isinstance(raw, dict):
            raise ArtifactError("artifact registry entry must be an object")
        item = cast(dict[str, Any], raw)
        artifact_id = str(item["artifact_id"])
        path = _safe_artifact_path(root, str(item["path"]), artifact_id)
        content = path.read_bytes()
        actual = sha256_bytes(content)
        expected = str(item["sha256"])
        if actual != expected:
            raise ArtifactError(
                f"{artifact_id}: digest mismatch, expected {expected}, got {actual}"
            )
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ArtifactError(f"{artifact_id}: artifact is not UTF-8") from exc
        artifacts[artifact_id] = Artifact(artifact_id, path, actual, text)

    scopes: dict[str, frozenset[str]] = {}
    for agent_id, allowed in raw_scopes.items():
        if not isinstance(allowed, list):
            raise ArtifactError(f"{agent_id}: artifact allowlist must be an array")
        allowed_ids = frozenset(str(value) for value in allowed)
        if not allowed_ids <= artifacts.keys():
            raise ArtifactError(f"{agent_id}: artifact allowlist has unknown IDs")
        scopes[str(agent_id)] = allowed_ids
    return ArtifactRegistry(root.resolve(), artifacts, scopes)


def prepare_run_workspace(run_directory: Path) -> ArtifactRegistry:
    """Copy immutable Acme inputs into one safe, idempotent run directory."""
    target = run_directory.resolve()
    protected = (CANONICAL_BENCHMARK.resolve(), (ROOT / "contracts").resolve())
    for path in protected:
        if target == path or path in target.parents:
            raise ArtifactError(f"run directory cannot be inside protected path {path}")
    try:
        target.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ArtifactError(f"cannot create run directory {target}: {exc}") from exc
    copied_root = target / "input" / "acme-v1"
    if not copied_root.exists():
        copied_root.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(CANONICAL_BENCHMARK, copied_root)
    elif not copied_root.is_dir():
        raise ArtifactError(f"run input path is not a directory: {copied_root}")
    return load_registry(copied_root)


def validate_evidence(
    agent_id: str, evidence: Mapping[str, object], registry: ArtifactRegistry
) -> None:
    """Enforce scope, digest equality, and normalized exact excerpt occurrence."""
    artifact_id = evidence.get("artifact_id")
    digest = evidence.get("artifact_digest")
    excerpt = evidence.get("excerpt")
    if not isinstance(artifact_id, str) or artifact_id not in registry.artifacts:
        raise EvidenceIntegrityError(f"{agent_id}: unknown evidence artifact {artifact_id!r}")
    if artifact_id not in registry.scopes.get(agent_id, frozenset()):
        raise ScopeError(f"{agent_id}: out-of-scope artifact {artifact_id}")
    artifact = registry.artifacts[artifact_id]
    if digest != artifact.digest:
        raise EvidenceIntegrityError(f"{artifact_id}: evidence digest mismatch")
    if not isinstance(excerpt, str) or normalize_text(excerpt) not in normalize_text(artifact.text):
        raise EvidenceIntegrityError(f"{artifact_id}: evidence excerpt not found")

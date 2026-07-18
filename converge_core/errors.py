"""Typed failures raised at the deterministic engine boundary."""

from __future__ import annotations


class TruthEngineError(RuntimeError):
    """Base class for deterministic deal-assurance failures."""


class ContractError(TruthEngineError):
    """A public payload does not satisfy its frozen contract."""


class ArtifactError(TruthEngineError):
    """A canonical or run-scoped artifact is missing or unsafe."""


class EvidenceIntegrityError(TruthEngineError):
    """Evidence does not match the referenced artifact bytes."""


class ScopeError(TruthEngineError):
    """An agent cited evidence outside its artifact allowlist."""


class ApprovalError(TruthEngineError):
    """The selected package lacks an exact, complete approval set."""


class VerificationError(TruthEngineError):
    """A final artifact cannot be verified against an approved manifest."""

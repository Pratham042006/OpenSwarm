"""Stable identifier helpers and reference checks."""

from __future__ import annotations

import re
from collections.abc import Iterable

from converge_core.errors import ContractError

ID_PATTERN = re.compile(r"^[a-z][a-z0-9_-]{2,63}$")


def require_id(value: object, label: str) -> str:
    """Return a contract identifier or raise a useful contract error."""
    if not isinstance(value, str) or ID_PATTERN.fullmatch(value) is None:
        raise ContractError(f"{label}: invalid identifier {value!r}")
    return value


def require_unique(values: Iterable[str], label: str) -> set[str]:
    """Return an ID set while rejecting duplicates."""
    items = list(values)
    result = set(items)
    if len(items) != len(result):
        raise ContractError(f"{label}: duplicate IDs are not allowed")
    return result


def run_id_from_request(request_id: str) -> str:
    """Derive a stable fallback run ID from a DecisionRequest ID."""
    candidate = request_id.replace("request_", "run_", 1)
    return require_id(candidate, "derived run_id")

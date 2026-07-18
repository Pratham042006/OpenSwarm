"""Integration-owner tests for the FastAPI/Truth Engine seam."""

from __future__ import annotations

import copy
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from types import ModuleType
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
APP_ROOT = ROOT / "openswarm-app"
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

try:
    import swarm_debug  # noqa: F401
except ModuleNotFoundError:
    swarm_debug_stub = ModuleType("swarm_debug")
    swarm_debug_stub.debug = lambda *_args, **_kwargs: None  # type: ignore[attr-defined]
    sys.modules["swarm_debug"] = swarm_debug_stub

from backend.apps.deal_assurance import deal_assurance as adapter  # noqa: E402


def _load_json(relative: str) -> dict[str, Any]:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def _bundle(relative: str, run_id: str) -> dict[str, object]:
    value = _load_json(relative)
    value["run_id"] = run_id
    return value


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(
        adapter.deal_assurance.router,
        prefix=adapter.deal_assurance.prefix,
    )
    return TestClient(app)


def test_canonical_demo_flow_persists_each_bundle_and_resets_only_demo_run(
    tmp_path: Path,
    monkeypatch: Any,
) -> None:
    runs_root = tmp_path / "runs"
    preserved = runs_root / "run_keep_001"
    preserved.mkdir(parents=True)
    (preserved / "keep.txt").write_text("keep", encoding="utf-8")
    monkeypatch.setattr(adapter, "RUNS_ROOT", runs_root)

    calls: list[str] = []
    artifact_paths: list[Path] = []

    def analyze(
        request: Mapping[str, object],
        agent_findings: Sequence[Mapping[str, object]],
        run_directory: Path,
    ) -> dict[str, object]:
        calls.append("analyze")
        assert request == _load_json("benchmark/acme-v1/request.json")
        assert run_directory == runs_root / adapter.DEMO_RUN_ID
        assert [envelope["agent"]["domain"] for envelope in agent_findings] == [
            "product",
            "reliability_security",
            "commercial_legal",
            "delivery_finance",
        ]
        assert all(envelope["run_id"] == adapter.DEMO_RUN_ID for envelope in agent_findings)
        return _bundle("contracts/v1/examples/acme-analyzed.json", adapter.DEMO_RUN_ID)

    def recompute_frontier(
        bundle: Mapping[str, object],
        priority_locks: Sequence[Mapping[str, object]],
    ) -> dict[str, object]:
        calls.append("frontier")
        result = copy.deepcopy(dict(bundle))
        result["priority_locks"] = list(priority_locks)
        return result

    def approve_and_compile(
        bundle: Mapping[str, object],
        approvals: Sequence[Mapping[str, object]],
        run_directory: Path,
    ) -> dict[str, object]:
        calls.append("approve")
        assert bundle["selected_package_id"] == "pkg_accelerated"
        assert approvals[0]["package_id"] == "pkg_accelerated"
        assert run_directory == runs_root / adapter.DEMO_RUN_ID
        return _bundle("contracts/v1/examples/acme-verified.json", adapter.DEMO_RUN_ID)

    def verify(bundle: Mapping[str, object], final_artifact_path: Path) -> dict[str, object]:
        calls.append("verify")
        artifact_paths.append(final_artifact_path)
        artifact = final_artifact_path.read_text(encoding="utf-8")
        assert "99.99% uptime beginning September 1, 2026" in artifact
        return copy.deepcopy(dict(bundle))

    monkeypatch.setattr(
        adapter,
        "_service_functions",
        lambda: (analyze, recompute_frontier, approve_and_compile, verify),
    )
    client = _client()

    reset_response = client.post("/api/deal-assurance/reset", json={})
    assert reset_response.status_code == 200
    analyzed = reset_response.json()
    assert analyzed["run_id"] == adapter.DEMO_RUN_ID
    assert preserved.is_dir()

    snapshot = runs_root / adapter.DEMO_RUN_ID / adapter.BUNDLE_FILENAME
    assert json.loads(snapshot.read_text(encoding="utf-8")) == analyzed
    assert client.get(f"/api/deal-assurance/runs/{adapter.DEMO_RUN_ID}").json() == analyzed

    locks = [{"term_id": "term_sla", "mode": "hard", "required_value": 9999}]
    frontier_response = client.post(
        "/api/deal-assurance/frontier",
        json={"bundle": analyzed, "priority_locks": locks},
    )
    assert frontier_response.status_code == 200
    frontier = frontier_response.json()
    assert frontier["priority_locks"] == locks

    accelerated = next(
        package for package in frontier["packages"] if package["package_id"] == "pkg_accelerated"
    )
    approval = {
        "contract_version": "1.0",
        "approval_id": "approval_demo_deal_desk",
        "run_id": adapter.DEMO_RUN_ID,
        "package_id": "pkg_accelerated",
        "package_digest": accelerated["package_digest"],
        "role": "Deal Desk",
        "actor": "Demo Deal Desk",
        "decision": "approved",
        "decided_at": "2026-07-21T10:00:00+05:30",
        "note": "Integration seam test.",
    }
    approval_two = {
        **approval,
        "approval_id": "approval_demo_reliability",
        "role": "Reliability",
        "actor": "Demo Reliability",
    }
    approve_response = client.post(
        "/api/deal-assurance/approve",
        json={
            "bundle": frontier,
            "package_id": "pkg_accelerated",
            "approvals": [approval, approval_two],
        },
    )
    assert approve_response.status_code == 200
    approved = approve_response.json()
    assert approved["selected_package_id"] == "pkg_accelerated"

    verify_response = client.post(
        "/api/deal-assurance/verify",
        json={"bundle": approved, "artifact_mode": "regression"},
    )
    assert verify_response.status_code == 200
    assert verify_response.json()["verification"]["regression_detected"] is True
    assert artifact_paths == [runs_root / adapter.DEMO_RUN_ID / adapter.FINAL_ARTIFACT_FILENAME]
    assert calls == ["analyze", "frontier", "approve", "verify"]


def test_invalid_run_id_is_rejected_before_service_or_filesystem_access(
    tmp_path: Path,
    monkeypatch: Any,
) -> None:
    monkeypatch.setattr(adapter, "RUNS_ROOT", tmp_path / "runs")
    response = _client().get("/api/deal-assurance/runs/INVALID")
    assert response.status_code == 422
    assert not (tmp_path / "runs").exists()


def test_reset_rejects_transport_fields(tmp_path: Path, monkeypatch: Any) -> None:
    monkeypatch.setattr(adapter, "RUNS_ROOT", tmp_path / "runs")
    response = _client().post("/api/deal-assurance/reset", json={"run_id": "run_other"})
    assert response.status_code == 422

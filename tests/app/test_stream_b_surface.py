"""Static acceptance checks for the Stream B App boundary."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FEATURE = ROOT / "openswarm-app/frontend/src/features/deal-assurance"


def test_fixture_first_surface_and_backend_routes_exist() -> None:
    fixtures = (FEATURE / "fixtures.ts").read_text(encoding="utf-8")
    assert "./fixtures/acme-analyzed.json" in fixtures
    assert "./fixtures/acme-verified.json" in fixtures

    api = (FEATURE / "api.ts").read_text(encoding="utf-8")
    for route in ("/analyze", "/frontier", "/approve", "/verify", "/reset", "/runs/"):
        assert route in api


def test_packaged_fixtures_match_canonical_contract_examples() -> None:
    for name in ("acme-analyzed.json", "acme-verified.json"):
        canonical = json.loads((ROOT / "contracts/v1/examples" / name).read_text(encoding="utf-8"))
        packaged = json.loads((FEATURE / "fixtures" / name).read_text(encoding="utf-8"))
        assert packaged == canonical


def test_agent_bridge_exposes_only_safe_controls() -> None:
    bridge = (FEATURE / "bridge.ts").read_text(encoding="utf-8")
    safe_block = bridge.split("export const AGENT_SAFE_CONTROLS = [", 1)[1].split("];", 1)[0]
    for control in (
        "resetDemo",
        "ingestRoleFinding",
        "ingestRunBundle",
        "ingestVerification",
    ):
        assert f"name: '{control}'" in safe_block
    for forbidden in (
        "approvePackage",
        "rejectPackage",
        "executeCommitment",
        "sendProposal",
        "updateCRM",
    ):
        assert forbidden not in safe_block


def test_four_distinct_specialist_prompts_exist() -> None:
    for name in (
        "product.md",
        "reliability-security.md",
        "commercial-legal.md",
        "delivery-finance.md",
    ):
        prompt = (ROOT / "agents" / name).read_text(encoding="utf-8")
        assert "Agent ID:" in prompt
        assert "Allowed evidence only" in prompt
        assert "Return exactly one JSON object" in prompt

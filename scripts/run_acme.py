"""Run the deterministic Acme path with explicitly labeled golden specialist fixtures."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from converge_core.contracts import ROOT, json_clone, load_json_object
from converge_core.service import (
    analyze,
    approve_and_compile,
    golden_agent_envelopes,
    verify,
)


def _approvals(bundle: dict[str, Any]) -> list[dict[str, object]]:
    package = next(
        package for package in bundle["packages"] if package["package_id"] == "pkg_accelerated"
    )
    return [
        {
            "contract_version": "1.0",
            "approval_id": "approval_deal_desk",
            "run_id": bundle["run_id"],
            "package_id": package["package_id"],
            "package_digest": package["package_digest"],
            "role": "Deal Desk",
            "actor": "Local Demo Deal Desk",
            "decision": "approved",
            "decided_at": "2026-07-21T10:00:00+05:30",
            "note": "Golden-fixture local demo approval.",
        },
        {
            "contract_version": "1.0",
            "approval_id": "approval_reliability",
            "run_id": bundle["run_id"],
            "package_id": package["package_id"],
            "package_digest": package["package_digest"],
            "role": "Reliability",
            "actor": "Local Demo Reliability",
            "decision": "approved",
            "decided_at": "2026-07-21T10:01:00+05:30",
            "note": "Golden-fixture local demo approval.",
        },
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run-directory",
        type=Path,
        default=ROOT / "runs" / "run_acme_001",
    )
    parser.add_argument(
        "--verify-regression",
        action="store_true",
        help="Approve the accelerated package and verify the planted final-artifact regression.",
    )
    args = parser.parse_args()
    request = load_json_object(ROOT / "benchmark" / "acme-v1" / "request.json")
    analyzed = analyze(request, golden_agent_envelopes(), args.run_directory)
    output: dict[str, object] = analyzed
    if args.verify_regression:
        selected = json_clone(analyzed)
        selected["selected_package_id"] = "pkg_accelerated"
        compiled = approve_and_compile(selected, _approvals(selected), args.run_directory)
        output = verify(
            compiled,
            ROOT / "benchmark" / "acme-v1" / "regression" / "proposal-template.json",
        )
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

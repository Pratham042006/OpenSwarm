"""Repository foundation checks."""

from pathlib import Path

from converge_core import __version__


def test_package_version() -> None:
    assert __version__ == "0.1.0"


def test_required_foundation_paths_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    for relative in (
        "contracts/v1",
        "benchmark/acme-v1",
        "docs/PRODUCT_SPEC.md",
        "docs/TWO_STREAM_BUILD.md",
        "prompts/STREAM_A_TRUTH_ENGINE.md",
        "prompts/STREAM_B_OPENSWARM_EXPERIENCE.md",
    ):
        assert (root / relative).exists(), relative

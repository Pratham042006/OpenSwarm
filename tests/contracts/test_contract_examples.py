"""Contract baseline tests."""

from scripts.validate_contracts import canonical_package_digest, load_json, validate_all


def test_frozen_contracts_and_examples_are_valid() -> None:
    validate_all()


def test_package_digest_changes_when_a_term_changes() -> None:
    bundle = load_json(
        __import__("pathlib").Path(__file__).resolve().parents[2]
        / "contracts"
        / "v1"
        / "examples"
        / "acme-analyzed.json"
    )
    package = dict(bundle["packages"][0])
    original = canonical_package_digest(bundle["contract_version"], package)
    changed_resolutions = [dict(item) for item in package["term_resolutions"]]
    changed_resolutions[0]["committed_value"] = "changed"
    package["term_resolutions"] = changed_resolutions
    assert canonical_package_digest(bundle["contract_version"], package) != original

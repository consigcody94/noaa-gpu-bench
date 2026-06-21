"""Tests for the results data and the scorecard renderer.

These guard the two things that matter for a benchmark repo: the published
numbers stay internally consistent, and the renderer can turn them into the
Markdown that ships in the README.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import scorecard  # noqa: E402


def test_results_validate_clean():
    kernels = scorecard.load_kernels()
    problems = scorecard.validate(kernels)
    assert problems == [], f"results failed validation: {problems}"


def test_every_kernel_has_unique_id():
    ids = [k["id"] for k in scorecard.load_kernels()]
    assert len(ids) == len(set(ids))


def test_environment_records_blackwell():
    env = scorecard.load("environment.json")
    assert env["compute_capability"].startswith("12.0")
    assert "5070" in env["gpu"]


def test_realdata_targets_reference_real_kernels():
    kernel_ids = {k["id"] for k in scorecard.load_kernels()}
    kernel_ids.add("owp_six_kernels")  # synthetic group id used in realdata
    for t in scorecard.load("realdata.json")["targets"]:
        assert t["kernel"] in kernel_ids, f"realdata target references unknown kernel {t['kernel']}"
        assert t["provenance"], f"{t['kernel']} missing provenance"


def test_render_produces_all_sections():
    kernels = scorecard.load_kernels()
    md = scorecard.render(kernels)
    assert "## Scorecard" in md
    for title in (
        "Published-table kernels",
        "Pending kernels",
        "Exploratory kernels",
        "Documented-failure kernels",
    ):
        assert title in md, f"missing section: {title}"


def test_render_counts_match_kernel_total():
    kernels = scorecard.load_kernels()
    md = scorecard.render(kernels)
    assert f"**{len(kernels)} kernels**" in md


def test_comparable_flag_requires_baseline():
    # The validator must reject a kernel that claims comparability without a 3060 baseline.
    bogus = [{
        "id": "x", "name": "x", "category": "published", "domain": "d", "upstream": "u",
        "status": "PASS", "speedup_5070": "2x", "max_rel_err": "0",
        "comparable": True, "speedup_3060": None,
    }]
    assert any("comparable" in p for p in scorecard.validate(bogus))

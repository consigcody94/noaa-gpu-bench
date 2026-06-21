#!/usr/bin/env python3
"""Render and validate the noaa-gpu-bench results scorecard.

The verified benchmark results live as structured JSON under ``results/``.
This script is the single source that turns that data into the Markdown
scorecard embedded in the README, and validates the data's integrity.

Dependency-free (Python 3.8+ stdlib only). Usage::

    python scripts/scorecard.py            # print the full Markdown scorecard
    python scripts/scorecard.py --validate # validate results/*.json, exit non-zero on error
    python scripts/scorecard.py --section published

Keeping the table data-driven means a new benchmark run is a JSON edit, not a
hand-retyped table, and the validator keeps the published numbers honest.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"

VALID_STATUS = {"PASS", "NEEDS_REVIEW", "REGRESSION", "DOCUMENTED_FAILURE"}
VALID_CATEGORY = {"published", "pending", "exploratory", "documented_failure"}
STATUS_ICON = {
    "PASS": "PASS",
    "NEEDS_REVIEW": "NEEDS REVIEW",
    "REGRESSION": "REGRESSION",
    "DOCUMENTED_FAILURE": "DOCUMENTED FAIL",
}
SECTION_TITLES = {
    "published": "Published-table kernels",
    "pending": "Pending kernels (upstream issues not yet filed)",
    "exploratory": "Exploratory kernels (beyond the original table)",
    "documented_failure": "Documented-failure kernels (expected negative results)",
}
REQUIRED_FIELDS = {"id", "name", "category", "domain", "upstream", "status", "speedup_5070", "max_rel_err"}


def load(name: str) -> dict:
    path = RESULTS_DIR / name
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def load_kernels() -> list:
    return load("kernels.json")["kernels"]


def validate(kernels: list) -> list:
    """Return a list of human-readable problems (empty == valid)."""
    problems = []
    seen = set()
    for k in kernels:
        kid = k.get("id", "<missing id>")
        missing = REQUIRED_FIELDS - k.keys()
        if missing:
            problems.append(f"{kid}: missing fields {sorted(missing)}")
        if kid in seen:
            problems.append(f"{kid}: duplicate id")
        seen.add(kid)
        if k.get("status") not in VALID_STATUS:
            problems.append(f"{kid}: invalid status {k.get('status')!r}")
        if k.get("category") not in VALID_CATEGORY:
            problems.append(f"{kid}: invalid category {k.get('category')!r}")
        # A kernel flagged not-comparable must not silently imply a CPU speedup match.
        if k.get("comparable") is True and not k.get("speedup_3060"):
            problems.append(f"{kid}: comparable=true but no speedup_3060 baseline recorded")
    return problems


def _row(k: dict) -> str:
    upstream = k["upstream"]
    if k.get("issue"):
        upstream = f"{upstream} #{k['issue']}"
    return "| {name} | {upstream} | {s3060} | {s5070} | {err} | {status} |".format(
        name=k["name"],
        upstream=upstream,
        s3060=k.get("speedup_3060") or "--",
        s5070=k["speedup_5070"],
        err=k["max_rel_err"],
        status=STATUS_ICON[k["status"]],
    )


def render_section(kernels: list, category: str) -> str:
    rows = [k for k in kernels if k["category"] == category]
    if not rows:
        return ""
    out = [f"### {SECTION_TITLES[category]}", ""]
    out.append("| Kernel | Upstream | RTX 3060 (orig) | RTX 5070 (sm_120) | Max rel err | Status |")
    out.append("|---|---|---|---|---|---|")
    out.extend(_row(k) for k in rows)
    out.append("")
    return "\n".join(out)


def render(kernels: list) -> str:
    env = load("environment.json")
    counts = {}
    for k in kernels:
        counts[k["status"]] = counts.get(k["status"], 0) + 1
    out = [
        "## Scorecard",
        "",
        f"**{len(kernels)} kernels** re-verified on {env['gpu']} "
        f"({env['architecture']}, {env['compute_capability']}, CUDA {env['cuda_toolkit']}) "
        f"on {env['run_date']}.",
        "",
        "Status: "
        + ", ".join(f"{STATUS_ICON[s]} {n}" for s, n in sorted(counts.items())),
        "",
        "> Speedup-vs-CPU is **not** apples-to-apples with the original RTX 3060 table "
        "(different CPU host; some CPU timings sit at the timer-resolution floor). "
        "GPU-side timings and **all error statistics are directly comparable**.",
        "",
    ]
    for category in ("published", "pending", "exploratory", "documented_failure"):
        section = render_section(kernels, category)
        if section:
            out.append(section)
    return "\n".join(out).rstrip() + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--validate", action="store_true", help="validate results and exit")
    ap.add_argument("--section", choices=sorted(VALID_CATEGORY), help="render a single section")
    args = ap.parse_args(argv)

    kernels = load_kernels()
    problems = validate(kernels)
    if args.validate:
        if problems:
            print("INVALID:", file=sys.stderr)
            for p in problems:
                print("  -", p, file=sys.stderr)
            return 1
        print(f"OK: {len(kernels)} kernels valid")
        return 0
    if problems:
        print("WARNING: results failed validation; render may be misleading:", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
    if args.section:
        print(render_section(kernels, args.section))
    else:
        print(render(kernels))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

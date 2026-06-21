# Roadmap

`noaa-gpu-bench` starts as a **results database** and grows toward a runnable benchmark suite.

## v0.1 (this release) — verified results, consolidated
- [x] Structured results for 25 kernel results (22 buildable binaries) re-verified on RTX 5070 / Blackwell (sm_120, CUDA 13.3)
- [x] Real-public-dataset validation table (DMI Arctic, MOSAiC, Argo, COARE/ATOMIC, IGRA2, NWM)
- [x] Stdlib scorecard renderer + validator (`scripts/scorecard.py`)
- [x] Data-integrity tests
- [x] Honest provenance and caveats (speedup-vs-CPU comparability, fast-math NEEDS-REVIEW, the one possible t-route regression)

## v0.2 — installable + automated
- [ ] `pip install noaa-gpu-bench` with a `noaa-gpu-bench` console script and bundled result data
- [ ] CI job that runs the validator + renders the README scorecard on every push
- [ ] Regenerate the README scorecard from JSON automatically (no hand edits)

## v0.3 — vendored kernels + `make bench`
- [ ] Vendor the highest-impact kernels (WW3 DIA, rte-rrtmgp prefix scan, RRTMGP Tucker compression, CICE EVP, GSI ensemble) behind a uniform CMake build targeting sm_70..sm_120
- [ ] `make bench` runs each kernel on a bundled small real-data slice and emits a JSON scorecard that diffs against the recorded results
- [ ] Optional self-hosted RTX 5070 runner for live re-benchmarking; CI compiles every kernel across arches

## v0.4 — breadth
- [ ] Multi-GPU matrix (sm_86 / sm_89 / sm_90 / sm_120) where hardware is available
- [ ] Resolve every `NEEDS_REVIEW` to PASS or a filed upstream issue, with the fast-math vs non-fast-math variants documented per kernel

## Provenance
The kernel sources currently live in their per-physics repositories (e.g.
[`ww3-dia-gpu`](https://github.com/consigcody94/ww3-dia-gpu),
[`parallel-prefix-rt`](https://github.com/consigcody94/parallel-prefix-rt),
[`tensor-compressed-kdist`](https://github.com/consigcody94/tensor-compressed-kdist),
[`noaa-gpu-kernels`](https://github.com/consigcody94/noaa-gpu-kernels)). This repo consolidates
the **verified results and provenance**; vendoring the kernel sources is the v0.3 milestone.

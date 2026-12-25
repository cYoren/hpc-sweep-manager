<!-- Status: current. Last verified: 2026-12-25 against main.
Owner: README.md (entry point only). Source of truth: the code files
and pyproject.toml named below. Supersedes: none, first README. -->

# HPC Sweep Manager (nestflow)

A small Python tool for running parameter sweeps on a SLURM cluster:
define a sweep from a job template and a parameter grid, submit the runs,
track their status, and collect a metric from each run output. It has a
CLI and a FastAPI dashboard over the same sweep records.

This README is a pointer, not a copy. Facts live with their owners:

- Package, version, dependencies and console script: `pyproject.toml`
- CLI commands and options: `nestflow/cli.py` (or the CLI help output)
- Dashboard routes: `nestflow/server.py`
- Sweep and run records: `nestflow/db.py`
- SLURM template rendering, submission and status mapping:
  `nestflow/slurm.py`
- Fake cluster commands for local testing: `mock_slurm/`
- Expected behaviour: `tests/`
- Docs index and write rules: `AGENTS.md`

# AGENTS.md

Docs index and write rules for this repo. The README is the public entry
point; this file is the owner index agents check before editing docs.
This repo had no Markdown at all before 2026-12-25, so code and
`pyproject.toml` are the only sources of truth and the docs below are
pointers into them, not copies of them.

## Docs index

| Doc | Status | Owns |
|---|---|---|
| `README.md` | current | Public entry point: what nestflow is, install and quickstart, and where each fact lives. Quickstart commands must match `nestflow/cli.py`; it copies no routes or versions. |
| `AGENTS.md` | current | This index and the write rules below. |
| `pyproject.toml` | current | Package name, version, Python requirement, dependencies and the `nestflow` console script. The only owner of those facts; docs never restate them. |
| `nestflow/cli.py` | code | CLI commands and options. The command list lives here only; run the CLI help instead of trusting a copied list. |
| `nestflow/server.py` | code | FastAPI dashboard routes. The route list lives here only. |
| `nestflow/db.py` | code | Sweep and run records and the database location default. |
| `nestflow/slurm.py` | code | sbatch template rendering, submission and sacct status mapping. Template placeholder syntax lives here only. |
| `nestflow/templates/`, `nestflow/static/` | runtime, exempt | Dashboard templates and assets loaded at runtime, not docs. No status headers. |
| `mock_slurm/` | code | Fake `sbatch` and `sacct` for local testing without a cluster. Test doubles, not a description of real SLURM behaviour. |
| `tests/` | code | Expected behaviour evidence. A doc claim that contradicts a test is unverified until checked. |
| `nestflow.egg-info/` | generated, exempt | Packaging metadata generated from `pyproject.toml`. Never hand-edit or cite it over `pyproject.toml`. |
| `__pycache__/` (all levels) | generated, exempt | Committed bytecode caches, not docs and not source. Never edit, cite or header them. Removing them from git is a code change, split out of docs cleanup. |

## Docs write rules

- Precedence: code and live systems first, then the current runbook or
  specification, then decisions, then plans, audits, handoffs and status
  reports. A doc with no status header, date or index entry is unverified:
  check it against code or the live system before citing it.
- One canonical owner per fact. Other copies are pointers, never restated
  values. Never copy a count, version, route, command, port or date into a
  second doc; link to its owner instead.
- A new doc needs, in the same PR: an index entry above, a status header
  (current, superseded, archived or historical, plus last verified, owner,
  and a supersedes or expiry line), and a named canonical owner.
- Snapshot types (audit, plan, handoff, status report) are born historical:
  date them, and archive them under `docs/archive/` with a banner and a
  pointer stub at the old path when they stop being current. Never delete
  the only copy of anything.
- Entry points (README, AGENTS.md, indexes) point at the index and the
  current-state doc, never at a dated snapshot or month plan.
- Generated files are stamped with their generator and never hand-edited;
  fix the generator and regenerate. Runtime and agent-loaded prompts are
  not docs and get no status headers.
- Fix or flag a wrong doc in the PR that found it. No new top-level doc
  when an existing canonical doc owns the topic. No secrets or credential
  values in docs, only credential names.

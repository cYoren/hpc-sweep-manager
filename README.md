<!-- Status: current. Last verified: 2026-12-25 against main.
Owner: README.md (entry point only). Source of truth: the code files
and pyproject.toml named below. Supersedes: none, first README. -->

# HPC Sweep Manager (nestflow): SLURM parameter sweeps from a job template and a YAML grid

A small open source Python tool for running parameter sweeps (hyperparameter
search, grid search, simulation sweeps) on an HPC cluster that uses SLURM.
Define a sweep from a job template and a parameter grid, submit every
combination as an sbatch job, track job status with sacct, and collect a
metric from each run output into a CSV. It has a command line interface and
a FastAPI web dashboard over the same sweep records, so researchers can run
a sweep from the terminal and watch it in the browser.

## Install

Requires Python 3.11 or later (see `pyproject.toml`).

```
git clone https://github.com/cYoren/hpc-sweep-manager
cd hpc-sweep-manager
pip install .
```

This installs the `nestflow` command.

## Quickstart

Write a SLURM job template with `{{parameter}}` placeholders, and a YAML
file with the values to try for each parameter. Every combination of values
becomes one run.

`job.sh`:

```bash
#!/bin/bash
#SBATCH --job-name=sweep
python train.py --lr {{learning_rate}} --n {{n_neurons}}
```

`params.yaml`:

```yaml
learning_rate: [0.01, 0.1]
n_neurons: [100, 200]
```

Then create the sweep, submit the jobs, check status, and export results:

```
nestflow init --template job.sh --params params.yaml --metric firing_rate --name my-sweep
nestflow run --sweep 1
nestflow status --sweep 1
nestflow results --sweep 1 --out results.csv
```

`--metric` names the metric key extracted from each run output. `run`
accepts `--max-concurrent` to cap how many jobs are submitted at once.
Fake `sbatch` and `sacct` commands for local testing without a cluster are
in `mock_slurm/`, and the expected behaviour is covered by `tests/`.

## Where the facts live

This README is the entry point, not a copy of the code. Details live with
their owners:

- Package, version, dependencies and console script: `pyproject.toml`
- CLI commands and options: `nestflow/cli.py` (or the CLI help output)
- Dashboard routes: `nestflow/server.py`
- Sweep and run records: `nestflow/db.py`
- SLURM template rendering, submission and status mapping:
  `nestflow/slurm.py`
- Fake cluster commands for local testing: `mock_slurm/`
- Expected behaviour: `tests/`
- Docs index and write rules: `AGENTS.md`

## Licence and attribution

Apache License 2.0 (see [LICENSE](LICENSE) and [NOTICE](NOTICE)).
Copyright 2026 Gustavo Marcelino (medhub). Keep the copyright and NOTICE
attribution in redistributions, as the licence requires.

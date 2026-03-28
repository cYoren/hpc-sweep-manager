import csv
import itertools
import json
import sys
from pathlib import Path

import typer
import yaml

from nestflow.db import (
    init_db, create_sweep, create_runs, get_sweep, get_runs, get_all_sweeps, update_run,
)
from nestflow.slurm import render_sbatch, submit_job, poll_job_status

app = typer.Typer(name="nestflow", no_args_is_help=True)


def _cartesian_product(param_grid: dict) -> list[dict]:
    keys = list(param_grid.keys())
    values = list(param_grid.values())
    return [dict(zip(keys, combo)) for combo in itertools.product(*values)]


@app.command()
def init(
    template: Path = typer.Option(..., "--template", help="SLURM job template (.sh)"),
    params: Path = typer.Option(..., "--params", help="Parameter grid YAML file"),
    metric: str = typer.Option(..., "--metric", help="Metric key to extract from job output"),
    name: str = typer.Option("sweep", "--name", help="Sweep name"),
):
    if not template.exists():
        typer.echo(f"Template not found: {template}", err=True)
        raise typer.Exit(1)
    if not params.exists():
        typer.echo(f"Params file not found: {params}", err=True)
        raise typer.Exit(1)

    param_grid = yaml.safe_load(params.read_text())
    combos = _cartesian_product(param_grid)

    engine = init_db()
    sweep = create_sweep(engine, name, param_grid, metric, str(template))
    runs = create_runs(engine, sweep.id, combos)

    typer.echo(f"Created sweep {sweep.id} with {len(runs)} runs")


@app.command()
def run(
    sweep_id: int = typer.Option(..., "--sweep"),
    max_concurrent: int = typer.Option(0, "--max-concurrent"),
    sbatch_cmd: str = typer.Option("sbatch", "--sbatch-cmd", hidden=True),
):
    engine = init_db()
    sweep = get_sweep(engine, sweep_id)
    if not sweep:
        typer.echo(f"Sweep {sweep_id} not found", err=True)
        raise typer.Exit(1)

    pending_runs = get_runs(engine, sweep_id, status="pending")
    running_runs = get_runs(engine, sweep_id, status="running")

    if max_concurrent > 0:
        available_slots = max_concurrent - len(running_runs)
        pending_runs = pending_runs[:max(0, available_slots)]

    submitted = 0
    for r in pending_runs:
        script = render_sbatch(sweep.slurm_template_path, r.params_dict)
        job_id = submit_job(script, sbatch_cmd=sbatch_cmd)
        stdout_path = f"slurm-{job_id}.out"
        update_run(engine, r.id, job_id=job_id, status="running", stdout_path=stdout_path)
        submitted += 1

    typer.echo(f"Submitted {submitted} jobs for sweep {sweep_id}")


@app.command()
def status(
    sweep_id: int = typer.Option(..., "--sweep"),
    sacct_cmd: str = typer.Option("sacct", "--sacct-cmd", hidden=True),
):
    engine = init_db()
    sweep = get_sweep(engine, sweep_id)
    if not sweep:
        typer.echo(f"Sweep {sweep_id} not found", err=True)
        raise typer.Exit(1)

    runs = get_runs(engine, sweep_id)
    job_ids = [r.job_id for r in runs if r.job_id]

    if job_ids:
        statuses = poll_job_status(job_ids, sacct_cmd=sacct_cmd)
        for r in runs:
            if r.job_id and r.job_id in statuses:
                new_status = statuses[r.job_id]
                if new_status != r.status:
                    update_run(engine, r.id, status=new_status)
                    r.status = new_status

    typer.echo(f"{'Run ID':<8} {'Job ID':<12} {'Status':<10} {'Params'}")
    typer.echo("-" * 60)
    for r in runs:
        typer.echo(f"{r.id:<8} {(r.job_id or '-'):<12} {r.status:<10} {r.params}")


@app.command()
def results(
    sweep_id: int = typer.Option(..., "--sweep"),
    out: Path = typer.Option("results.csv", "--out"),
):
    engine = init_db()
    sweep = get_sweep(engine, sweep_id)
    if not sweep:
        typer.echo(f"Sweep {sweep_id} not found", err=True)
        raise typer.Exit(1)

    done_runs = get_runs(engine, sweep_id, status="done")
    if not done_runs:
        typer.echo("No completed runs found")
        raise typer.Exit(1)

    param_keys = list(json.loads(done_runs[0].params).keys())
    fieldnames = param_keys + [sweep.metric_key]

    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in done_runs:
            row = r.params_dict
            row[sweep.metric_key] = r.metric_value
            writer.writerow(row)

    typer.echo(f"Wrote {len(done_runs)} rows to {out}")


if __name__ == "__main__":
    app()

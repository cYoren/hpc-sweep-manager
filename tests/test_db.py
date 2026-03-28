import json

import pytest

from nestflow.db import init_db, create_sweep, create_runs, get_sweep, get_runs, update_run


@pytest.fixture
def engine():
    return init_db("sqlite://")


def test_create_sweep(engine):
    param_grid = {"learning_rate": [0.001, 0.01], "n_neurons": [1000, 5000]}
    sweep = create_sweep(engine, "test-sweep", param_grid, "firing_rate", "job.sh")
    assert sweep.id is not None
    assert sweep.name == "test-sweep"
    assert sweep.metric_key == "firing_rate"
    assert sweep.param_grid_dict == param_grid


def test_create_runs(engine):
    param_grid = {"lr": [0.01, 0.1], "n": [100]}
    sweep = create_sweep(engine, "s1", param_grid, "acc", "t.sh")

    combos = [{"lr": 0.01, "n": 100}, {"lr": 0.1, "n": 100}]
    runs = create_runs(engine, sweep.id, combos)
    assert len(runs) == 2
    assert all(r.status == "pending" for r in runs)
    assert runs[0].params_dict == {"lr": 0.01, "n": 100}


def test_get_runs_filters_by_status(engine):
    sweep = create_sweep(engine, "s2", {"x": [1, 2]}, "m", "t.sh")
    runs = create_runs(engine, sweep.id, [{"x": 1}, {"x": 2}])

    update_run(engine, runs[0].id, status="running")

    pending = get_runs(engine, sweep.id, status="pending")
    running = get_runs(engine, sweep.id, status="running")
    assert len(pending) == 1
    assert len(running) == 1


def test_update_run_metric(engine):
    sweep = create_sweep(engine, "s3", {"x": [1]}, "m", "t.sh")
    runs = create_runs(engine, sweep.id, [{"x": 1}])

    update_run(engine, runs[0].id, status="done", metric_value=42.5)
    done = get_runs(engine, sweep.id, status="done")
    assert len(done) == 1
    assert done[0].metric_value == 42.5


def test_get_sweep_returns_none_for_missing(engine):
    assert get_sweep(engine, 9999) is None

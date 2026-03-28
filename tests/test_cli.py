import os
import tempfile
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from nestflow.cli import app
from nestflow import db

runner = CliRunner()


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.db")
    monkeypatch.setattr(db, "DB_PATH", db_path)
    return db_path


@pytest.fixture
def fixtures(tmp_path) -> dict:
    template = tmp_path / "job.sh"
    template.write_text(
        "#!/bin/bash\n"
        "python train.py --lr {{learning_rate}} --n {{n_neurons}}\n"
    )

    params_file = tmp_path / "params.yaml"
    params_file.write_text(yaml.dump({
        "learning_rate": [0.01, 0.1],
        "n_neurons": [100, 200],
    }))

    return {"template": str(template), "params": str(params_file)}


def test_init_creates_sweep(fixtures):
    result = runner.invoke(app, [
        "init",
        "--template", fixtures["template"],
        "--params", fixtures["params"],
        "--metric", "firing_rate",
    ])
    assert result.exit_code == 0
    assert "Created sweep 1 with 4 runs" in result.output


def test_init_missing_template(fixtures):
    result = runner.invoke(app, [
        "init",
        "--template", "/nonexistent/job.sh",
        "--params", fixtures["params"],
        "--metric", "m",
    ])
    assert result.exit_code == 1


def test_status_shows_runs(fixtures):
    mock_sacct = Path(fixtures["template"]).parent / "sacct"
    mock_sacct.write_text("#!/bin/bash\n")
    mock_sacct.chmod(0o755)

    runner.invoke(app, [
        "init",
        "--template", fixtures["template"],
        "--params", fixtures["params"],
        "--metric", "firing_rate",
    ])

    result = runner.invoke(app, [
        "status",
        "--sweep", "1",
        "--sacct-cmd", str(mock_sacct),
    ])
    assert result.exit_code == 0
    assert "pending" in result.output


def test_status_nonexistent_sweep():
    result = runner.invoke(app, [
        "status",
        "--sweep", "999",
    ])
    assert result.exit_code == 1

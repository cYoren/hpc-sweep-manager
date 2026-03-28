import tempfile
from pathlib import Path

import pytest

from nestflow.slurm import render_sbatch


@pytest.fixture
def slurm_template(tmp_path: Path) -> Path:
    template = tmp_path / "job.sh"
    template.write_text(
        "#!/bin/bash\n"
        "#SBATCH --job-name=sweep\n"
        "#SBATCH --output=slurm-%j.out\n"
        "python train.py --lr {{learning_rate}} --neurons {{n_neurons}} --ws {{weight_scale}}\n"
    )
    return template


def test_render_substitutes_all_params(slurm_template: Path):
    params = {"learning_rate": 0.01, "n_neurons": 5000, "weight_scale": 0.5}
    rendered = render_sbatch(str(slurm_template), params)
    assert "{{" not in rendered
    assert "--lr 0.01" in rendered
    assert "--neurons 5000" in rendered
    assert "--ws 0.5" in rendered


def test_render_preserves_sbatch_directives(slurm_template: Path):
    params = {"learning_rate": 0.01, "n_neurons": 5000, "weight_scale": 0.5}
    rendered = render_sbatch(str(slurm_template), params)
    assert "#SBATCH --job-name=sweep" in rendered
    assert "#!/bin/bash" in rendered


def test_render_raises_on_missing_param(slurm_template: Path):
    params = {"learning_rate": 0.01}
    with pytest.raises(ValueError, match="Unresolved template variables"):
        render_sbatch(str(slurm_template), params)

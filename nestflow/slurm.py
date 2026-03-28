import re
import subprocess
from pathlib import Path


def render_sbatch(template_path: str, params: dict) -> str:
    template = Path(template_path).read_text()
    rendered = template
    for key, val in params.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", str(val))
    unresolved = re.findall(r"\{\{(\w+)\}\}", rendered)
    if unresolved:
        raise ValueError(f"Unresolved template variables: {unresolved}")
    return rendered


def submit_job(sbatch_script: str, sbatch_cmd: str = "sbatch") -> str:
    """Submit an sbatch script and return the SLURM job ID."""
    proc = subprocess.run(
        [sbatch_cmd],
        input=sbatch_script,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"sbatch failed: {proc.stderr.strip()}")
    match = re.search(r"(\d+)", proc.stdout)
    if not match:
        raise RuntimeError(f"Could not parse job ID from sbatch output: {proc.stdout}")
    return match.group(1)


def poll_job_status(job_ids: list[str], sacct_cmd: str = "sacct") -> dict[str, str]:
    """Query sacct for job statuses. Returns {job_id: status}."""
    if not job_ids:
        return {}
    proc = subprocess.run(
        [sacct_cmd, "-j", ",".join(job_ids), "--format=JobID,State", "--noheader", "--parsable2"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"sacct failed: {proc.stderr.strip()}")
    status_map: dict[str, str] = {}
    for line in proc.stdout.strip().splitlines():
        parts = line.split("|")
        if len(parts) >= 2:
            jid = parts[0].split(".")[0]  # strip step suffix
            raw_state = parts[1].strip()
            status_map[jid] = _normalize_state(raw_state)
    return status_map


def _normalize_state(slurm_state: str) -> str:
    mapping = {
        "PENDING": "pending",
        "RUNNING": "running",
        "COMPLETED": "done",
        "FAILED": "failed",
        "CANCELLED": "failed",
        "TIMEOUT": "failed",
        "NODE_FAIL": "failed",
        "OUT_OF_MEMORY": "failed",
    }
    return mapping.get(slurm_state.upper(), "pending")

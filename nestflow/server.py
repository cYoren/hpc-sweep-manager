import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from nestflow.db import init_db, get_all_sweeps, get_sweep, get_runs

app = FastAPI(title="nestflow")

TEMPLATES_DIR = Path(__file__).parent / "templates"
STATIC_DIR = Path(__file__).parent / "static"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def _engine():
    return init_db()


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    engine = _engine()
    sweeps = get_all_sweeps(engine)
    sweep_data = []
    for s in sweeps:
        runs = get_runs(engine, s.id)
        counts = {"pending": 0, "running": 0, "done": 0, "failed": 0}
        for r in runs:
            counts[r.status] = counts.get(r.status, 0) + 1
        sweep_data.append({"sweep": s, "counts": counts, "total": len(runs)})
    return templates.TemplateResponse("index.html", {"request": request, "sweep_data": sweep_data})


@app.get("/sweeps")
def list_sweeps():
    engine = _engine()
    sweeps = get_all_sweeps(engine)
    return [
        {
            "id": s.id,
            "name": s.name,
            "created_at": s.created_at,
            "metric_key": s.metric_key,
            "param_grid": s.param_grid_dict,
        }
        for s in sweeps
    ]


@app.get("/sweep/{sweep_id}", response_class=HTMLResponse)
def sweep_detail(request: Request, sweep_id: int):
    engine = _engine()
    sweep = get_sweep(engine, sweep_id)
    if not sweep:
        return HTMLResponse("Sweep not found", status_code=404)
    runs = get_runs(engine, sweep_id)
    return templates.TemplateResponse("sweep.html", {
        "request": request,
        "sweep": sweep,
        "runs": runs,
        "param_grid": sweep.param_grid_dict,
    })


@app.get("/sweep/{sweep_id}/results")
def sweep_results(sweep_id: int):
    engine = _engine()
    sweep = get_sweep(engine, sweep_id)
    if not sweep:
        return JSONResponse({"error": "Sweep not found"}, status_code=404)
    runs = get_runs(engine, sweep_id)
    return [
        {
            "run_id": r.id,
            "params": r.params_dict,
            "status": r.status,
            "metric_key": sweep.metric_key,
            "metric_value": r.metric_value,
        }
        for r in runs
    ]

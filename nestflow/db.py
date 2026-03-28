from datetime import datetime, timezone
from typing import Optional
import json

from sqlmodel import SQLModel, Field, Session, create_engine, select

DB_PATH = "nestflow.db"


def get_engine(db_url: str | None = None):
    url = db_url or f"sqlite:///{DB_PATH}"
    return create_engine(url, echo=False)


def init_db(db_url: str | None = None):
    engine = get_engine(db_url)
    SQLModel.metadata.create_all(engine)
    return engine


class Sweep(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    param_grid: str  # JSON
    metric_key: str
    slurm_template_path: str

    @property
    def param_grid_dict(self) -> dict:
        return json.loads(self.param_grid)


class Run(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    sweep_id: int = Field(foreign_key="sweep.id")
    params: str  # JSON
    job_id: str | None = None
    status: str = "pending"
    metric_value: float | None = None
    stdout_path: str | None = None

    @property
    def params_dict(self) -> dict:
        return json.loads(self.params)


def create_sweep(engine, name: str, param_grid: dict, metric_key: str, template_path: str) -> Sweep:
    sweep = Sweep(
        name=name,
        param_grid=json.dumps(param_grid),
        metric_key=metric_key,
        slurm_template_path=template_path,
    )
    with Session(engine) as session:
        session.add(sweep)
        session.commit()
        session.refresh(sweep)
    return sweep


def create_runs(engine, sweep_id: int, param_combos: list[dict]) -> list[Run]:
    runs = [Run(sweep_id=sweep_id, params=json.dumps(combo)) for combo in param_combos]
    with Session(engine) as session:
        for run in runs:
            session.add(run)
        session.commit()
        for run in runs:
            session.refresh(run)
    return runs


def get_sweep(engine, sweep_id: int) -> Sweep | None:
    with Session(engine) as session:
        return session.get(Sweep, sweep_id)


def get_runs(engine, sweep_id: int, status: str | None = None) -> list[Run]:
    with Session(engine) as session:
        stmt = select(Run).where(Run.sweep_id == sweep_id)
        if status:
            stmt = stmt.where(Run.status == status)
        return list(session.exec(stmt).all())


def get_all_sweeps(engine) -> list[Sweep]:
    with Session(engine) as session:
        return list(session.exec(select(Sweep)).all())


def update_run(engine, run_id: int, **kwargs):
    with Session(engine) as session:
        run = session.get(Run, run_id)
        if not run:
            raise LookupError(f"Run {run_id} not found")
        for key, val in kwargs.items():
            setattr(run, key, val)
        session.add(run)
        session.commit()

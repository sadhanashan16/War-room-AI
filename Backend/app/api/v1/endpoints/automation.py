"""Automation status, job history, manual trigger, and enable/disable endpoints."""
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.automation.service import AutomationService
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.common import ApiResponse, ORMModel, ok

router = APIRouter()


class JobToggleIn(BaseModel):
    enabled: bool
    interval_seconds: int | None = Field(default=None, ge=10, le=86400)


class AutomationJobOut(ORMModel):
    id: int
    job_name: str
    description: str | None
    enabled: bool
    interval_seconds: int
    last_run_at: datetime | None
    last_success_at: datetime | None
    last_status: str | None
    last_error: str | None


class AutomationExecutionOut(ORMModel):
    id: int
    job_name: str
    trigger_type: str
    status: str
    attempts: int
    started_at: datetime | None
    completed_at: datetime | None
    duration_ms: float | None
    result: dict
    error_message: str | None


@router.get("/status", response_model=ApiResponse[dict])
def automation_status(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(AutomationService(db).status(user))


@router.get("/jobs", response_model=ApiResponse[list[AutomationJobOut]])
def list_jobs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok([AutomationJobOut.model_validate(j) for j in AutomationService(db).list_user_jobs(user)])


@router.get("/history", response_model=ApiResponse[list[AutomationExecutionOut]])
def job_history(
    job_name: str | None = Query(None),
    p: Pagination = Depends(pagination),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, total = AutomationService(db).list_history(user, job_name=job_name, page=p.page, page_size=p.page_size)
    return ok([AutomationExecutionOut.model_validate(e) for e in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.post("/jobs/{job_name}/run", response_model=ApiResponse[dict])
def trigger_job(job_name: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(AutomationService(db).run_job(job_name, user=user, trigger_type="manual"))


@router.patch("/jobs/{job_name}", response_model=ApiResponse[AutomationJobOut])
def toggle_job(job_name: str, body: JobToggleIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = AutomationService(db).set_job_enabled(user, job_name, body.enabled, body.interval_seconds)
    return ok(AutomationJobOut.model_validate(row))

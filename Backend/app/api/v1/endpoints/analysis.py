from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.base import AnalysisRequest, BaseAnalysisOut
from app.schemas.common import ApiResponse, ok
from app.services.base_service import MOCK_NOTICE, AnalysisService

router = APIRouter()


def _out(a) -> BaseAnalysisOut:
    o = BaseAnalysisOut.model_validate(a)
    o.provenance_notice = MOCK_NOTICE if a.is_mock else f"Structures from analyzer '{a.analyzer}'."
    return o


@router.post("", response_model=ApiResponse[BaseAnalysisOut], status_code=status.HTTP_201_CREATED)
def run_analysis(body: AnalysisRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Run the vision + spatial analysis pipeline for an enemy base."""
    return ok(_out(AnalysisService(db).run(user, body.enemy_base_id, body.provider)))


@router.get("", response_model=ApiResponse[list[BaseAnalysisOut]])
def list_analyses(enemy_base_id: int | None = Query(None), p: Pagination = Depends(pagination),
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = AnalysisService(db).list(user, p.page, p.page_size, enemy_base_id)
    return ok([_out(a) for a in items], {"pagination": page_meta(p.page, p.page_size, total)})


@router.get("/{analysis_id}", response_model=ApiResponse[BaseAnalysisOut])
def get_analysis(analysis_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(_out(AnalysisService(db).get(user, analysis_id)))


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(analysis_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    AnalysisService(db).delete(user, analysis_id)

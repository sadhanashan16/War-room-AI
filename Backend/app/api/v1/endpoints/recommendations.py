from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.common import ApiResponse, ok
from app.schemas.intelligence import (
    RecommendationFeedbackIn,
    RecommendationOut,
    RecommendationRequest,
    RLExperienceOut,
)
from app.services.intelligence_service import IntelligenceService

router = APIRouter()


@router.post("/generate", response_model=ApiResponse[list[RecommendationOut]], status_code=status.HTTP_201_CREATED)
def generate(body: RecommendationRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = IntelligenceService(db).generate_recommendations(user, body.enemy_town_hall, body.limit)
    return ok([RecommendationOut.model_validate(r) for r in items])


@router.get("", response_model=ApiResponse[list[RecommendationOut]])
def list_recs(p: Pagination = Depends(pagination), user: User = Depends(get_current_user),
              db: Session = Depends(get_db)):
    items, total = IntelligenceService(db).list_recommendations(user, p.page, p.page_size)
    return ok([RecommendationOut.model_validate(r) for r in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.post("/{recommendation_id}/feedback", response_model=ApiResponse[dict])
def feedback(recommendation_id: int, body: RecommendationFeedbackIn,
             user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec, fb, exp = IntelligenceService(db).submit_feedback(user, recommendation_id, body)
    return ok({
        "recommendation": RecommendationOut.model_validate(rec),
        "feedback_id": fb.id,
        "rl_experience": RLExperienceOut.model_validate(exp),
    })


@router.get("/rl-experiences", response_model=ApiResponse[list[RLExperienceOut]])
def rl_experiences(p: Pagination = Depends(pagination), user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    items, total = IntelligenceService(db).list_rl_experiences(user, p.page, p.page_size)
    return ok([RLExperienceOut.model_validate(e) for e in items],
              {"pagination": page_meta(p.page, p.page_size, total)})

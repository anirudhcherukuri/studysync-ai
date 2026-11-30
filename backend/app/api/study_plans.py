from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.models.models import User
from app.schemas.schemas import StudyPlanOut, StudyPlanRequest
from app.services.study_plan_service import get_study_plan_provider

router = APIRouter(prefix="/api/study-plans", tags=["AI Study Plan Generator"])


@router.post("/generate", response_model=StudyPlanOut)
def generate_study_plan(
    payload: StudyPlanRequest,
    current_user: User = Depends(get_current_user),
):
    provider = get_study_plan_provider()
    return provider.generate_plan(payload)

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.schemas.event import ExplanationResponse
from app.models.ai import Explanation
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/explanations", tags=["Explainable AI (XAI)"])


@router.get("/{prediction_id}", response_model=ExplanationResponse)
async def get_explanation_by_prediction(
    prediction_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve Grad-CAM heatmap explanation and multi-backbone attention weights for a prediction."""
    stmt = select(Explanation).where(Explanation.prediction_id == prediction_id)
    result = await db.execute(stmt)
    exp = result.scalars().first()
    if not exp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Explanation metadata not found for this prediction."
        )
    return ExplanationResponse.model_validate(exp)

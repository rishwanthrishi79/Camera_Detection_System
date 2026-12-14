from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.experiment_repository import ExperimentRepository
from app.schemas.experiment import ExperimentResponse, ExperimentCreate
from app.api.deps import get_current_user, RoleChecker
from app.models.user import User

router = APIRouter(prefix="/experiments", tags=["Research Experiments"])


@router.get("", response_model=List[ExperimentResponse])
async def list_experiments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve research experiment benchmarks (Ablation study & backbone comparisons)."""
    repo = ExperimentRepository(db)
    experiments = await repo.get_all_experiments()
    return [ExperimentResponse.model_validate(exp) for exp in experiments]


@router.post("", response_model=ExperimentResponse, dependencies=[Depends(RoleChecker(["ANALYST", "SUPER_ADMIN"]))])
async def register_experiment(
    exp_in: ExperimentCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register a new research experiment configuration."""
    repo = ExperimentRepository(db)
    exp = await repo.create_experiment(
        name=exp_in.name,
        dataset_name=exp_in.dataset_name,
        backbones_configured=exp_in.backbones_configured,
        fusion_strategy=exp_in.fusion_strategy,
        description=exp_in.description,
        hyperparameters=exp_in.hyperparameters
    )
    return ExperimentResponse.model_validate(exp)

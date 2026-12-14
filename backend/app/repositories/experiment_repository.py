from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.models.experiment import Experiment, ExperimentResult
from app.models.ai import Model


class ExperimentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_experiments(self) -> List[Experiment]:
        stmt = select(Experiment).options(selectinload(Experiment.results)).order_by(Experiment.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create_experiment(
        self,
        name: str,
        dataset_name: str,
        backbones_configured: List[str],
        fusion_strategy: str,
        description: Optional[str] = None,
        hyperparameters: Optional[dict] = None
    ) -> Experiment:
        exp = Experiment(
            name=name,
            description=description,
            dataset_name=dataset_name,
            backbones_configured=backbones_configured,
            fusion_strategy=fusion_strategy,
            hyperparameters=hyperparameters
        )
        self.db.add(exp)
        await self.db.flush()
        return exp

    async def record_result(
        self,
        experiment_id: str,
        accuracy: float,
        precision: float,
        recall: float,
        f1_score: float,
        fps: float,
        inference_latency_ms: float,
        model_size_mb: float,
        param_count_millions: float,
        model_id: Optional[str] = None,
        roc_auc: Optional[float] = None,
        confusion_matrix: Optional[dict] = None
    ) -> ExperimentResult:
        res = ExperimentResult(
            experiment_id=experiment_id,
            model_id=model_id,
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1_score,
            roc_auc=roc_auc,
            fps=fps,
            inference_latency_ms=inference_latency_ms,
            model_size_mb=model_size_mb,
            param_count_millions=param_count_millions,
            confusion_matrix=confusion_matrix
        )
        self.db.add(res)
        await self.db.flush()
        return res

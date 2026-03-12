"""
训练相关API
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any

from ..core.training.manager import get_training_manager

router = APIRouter(prefix='/api/training', tags=['training'])


class TrainingStartRequest(BaseModel):
    """开始训练请求"""
    population_size: Optional[int] = 50
    max_generations: Optional[int] = 1000
    games_per_individual: Optional[int] = 3
    max_moves_per_game: Optional[int] = 10000
    elite_count: Optional[int] = 2
    tournament_size: Optional[int] = 3
    crossover_rate: Optional[float] = 0.8
    mutation_rate: Optional[float] = 0.1
    mutation_strength: Optional[float] = 0.2
    seed: Optional[int] = None
    num_workers: Optional[int] = 4


class TrainingResponse(BaseModel):
    """训练响应"""
    success: bool
    message: str
    state: Optional[Dict[str, Any]] = None


@router.post('/start', response_model=TrainingResponse)
async def start_training(request: TrainingStartRequest):
    """开始训练"""
    manager = get_training_manager()

    if manager.is_running:
        return TrainingResponse(
            success=False,
            message='Training is already running',
            state=manager.get_state()
        )

    # 更新配置
    from ..core.training.trainer import TrainingConfig
    manager.config = TrainingConfig(
        population_size=request.population_size,
        max_generations=request.max_generations,
        games_per_individual=request.games_per_individual,
        max_moves_per_game=request.max_moves_per_game,
        elite_count=request.elite_count,
        tournament_size=request.tournament_size,
        crossover_rate=request.crossover_rate,
        mutation_rate=request.mutation_rate,
        mutation_strength=request.mutation_strength,
        seed=request.seed,
    )
    manager.num_workers = request.num_workers

    # 设置回调
    manager.on_generation_complete = None  # 将由WebSocket处理
    manager.on_progress = None

    success = manager.start()

    return TrainingResponse(
        success=success,
        message='Training started' if success else 'Failed to start training',
        state=manager.get_state()
    )


@router.post('/stop', response_model=TrainingResponse)
async def stop_training():
    """停止训练"""
    manager = get_training_manager()

    if not manager.is_running:
        return TrainingResponse(
            success=False,
            message='No training is running',
            state=manager.get_state()
        )

    final_state = manager.stop()

    return TrainingResponse(
        success=True,
        message='Training stopped',
        state=final_state
    )


@router.post('/pause', response_model=TrainingResponse)
async def pause_training():
    """暂停训练"""
    manager = get_training_manager()

    if not manager.is_running:
        return TrainingResponse(
            success=False,
            message='No training is running',
            state=manager.get_state()
        )

    if manager.is_paused:
        return TrainingResponse(
            success=False,
            message='Training is already paused',
            state=manager.get_state()
        )

    success = manager.pause()

    return TrainingResponse(
        success=success,
        message='Training paused' if success else 'Failed to pause training',
        state=manager.get_state()
    )


@router.post('/resume', response_model=TrainingResponse)
async def resume_training():
    """恢复训练"""
    manager = get_training_manager()

    if not manager.is_running:
        return TrainingResponse(
            success=False,
            message='No training is running',
            state=manager.get_state()
        )

    if not manager.is_paused:
        return TrainingResponse(
            success=False,
            message='Training is not paused',
            state=manager.get_state()
        )

    success = manager.resume()

    return TrainingResponse(
        success=success,
        message='Training resumed' if success else 'Failed to resume training',
        state=manager.get_state()
    )


@router.get('/status')
async def get_training_status():
    """获取训练状态"""
    manager = get_training_manager()
    return manager.get_state()

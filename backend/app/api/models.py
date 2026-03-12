"""
模型管理API
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os

from ..core.training.manager import get_training_manager

router = APIRouter(prefix='/api/models', tags=['models'])


class ModelInfo(BaseModel):
    """模型信息"""
    filepath: str
    name: str
    generation: int
    fitness: float
    saved_at: str


class SaveModelRequest(BaseModel):
    """保存模型请求"""
    name: Optional[str] = None


class SaveModelResponse(BaseModel):
    """保存模型响应"""
    success: bool
    message: str
    filepath: Optional[str] = None


@router.get('/', response_model=List[ModelInfo])
async def list_models():
    """获取所有模型列表"""
    manager = get_training_manager()
    models = manager.list_models()
    return [ModelInfo(**m) for m in models]


@router.post('/save', response_model=SaveModelResponse)
async def save_model(request: SaveModelRequest):
    """保存当前最佳模型"""
    manager = get_training_manager()

    if manager.population is None:
        raise HTTPException(status_code=400, detail='No model to save')

    filepath = manager.save_model(name=request.name)

    if filepath:
        return SaveModelResponse(
            success=True,
            message='Model saved successfully',
            filepath=filepath
        )
    else:
        return SaveModelResponse(
            success=False,
            message='Failed to save model'
        )


@router.post('/load/{model_id}')
async def load_model(model_id: int):
    """加载指定模型"""
    manager = get_training_manager()
    models = manager.list_models()

    if model_id < 0 or model_id >= len(models):
        raise HTTPException(status_code=404, detail='Model not found')

    model = models[model_id]
    chromosome = manager.load_model(model['filepath'])

    if chromosome is None:
        raise HTTPException(status_code=500, detail='Failed to load model')

    return {
        'success': True,
        'message': 'Model loaded successfully',
        'chromosome': chromosome.to_dict(),
    }


@router.delete('/{model_id}')
async def delete_model(model_id: int):
    """删除指定模型"""
    manager = get_training_manager()
    models = manager.list_models()

    if model_id < 0 or model_id >= len(models):
        raise HTTPException(status_code=404, detail='Model not found')

    model = models[model_id]
    success = manager.delete_model(model['filepath'])

    if success:
        return {'success': True, 'message': 'Model deleted successfully'}
    else:
        raise HTTPException(status_code=500, detail='Failed to delete model')

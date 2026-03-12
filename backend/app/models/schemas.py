"""
Pydantic模型定义
"""
from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class ChromosomeModel(BaseModel):
    """染色体模型"""
    id: str
    weights: Dict[str, float]
    fitness: float
    generation: int


class TrainingStatusModel(BaseModel):
    """训练状态模型"""
    is_running: bool
    is_paused: bool
    generation: int
    max_generations: int
    population_size: int
    best_fitness: float
    best_chromosome: Optional[ChromosomeModel]
    stats: Dict[str, Any]


class ModelInfoModel(BaseModel):
    """模型信息"""
    filepath: str
    name: str
    generation: int
    fitness: float
    saved_at: str


class GameStateModel(BaseModel):
    """游戏状态模型"""
    board: List[List[int]]
    current_piece: Optional[Dict[str, Any]]
    next_piece: Optional[Dict[str, Any]]
    score: int
    lines: int
    level: int
    state: str
    pieces_placed: int

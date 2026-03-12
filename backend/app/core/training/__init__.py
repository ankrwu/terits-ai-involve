"""
训练模块
"""
from .trainer import Trainer, TrainingConfig
from .worker import TrainingWorker
from .manager import TrainingManager

__all__ = [
    'Trainer',
    'TrainingConfig',
    'TrainingWorker',
    'TrainingManager',
]

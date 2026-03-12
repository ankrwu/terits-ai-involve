"""
API路由模块
"""
from .training import router as training_router
from .models import router as models_router
from .demo import router as demo_router
from .websocket import router as websocket_router

__all__ = [
    'training_router',
    'models_router',
    'demo_router',
    'websocket_router',
]

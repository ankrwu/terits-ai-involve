"""
演示API - 使用训练好的模型进行游戏演示
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import threading
import time

from ..core.tetris.game import Game
from ..core.tetris.ai_player import AIPlayer, Chromosome as AIChromosome
from ..core.genetic.chromosome import Chromosome
from ..core.training.manager import get_training_manager

router = APIRouter(prefix='/api/demo', tags=['demo'])


# 演示状态
_demo_state = {
    'is_running': False,
    'is_paused': False,
    'game': None,
    'ai_player': None,
    'thread': None,
    'stop_event': threading.Event(),
    'pause_event': threading.Event(),
    'on_update': None,
    'speed': 5.0,  # 当前速度
    'speed_lock': threading.Lock(),
}


class DemoStartRequest(BaseModel):
    """开始演示请求"""
    model_id: Optional[int] = None
    chromosome: Optional[Dict[str, Any]] = None
    speed: Optional[float] = 1.0  # 步数/秒
    seed: Optional[int] = None


class DemoStatus(BaseModel):
    """演示状态"""
    is_running: bool
    is_paused: bool
    score: int
    lines: int
    pieces: int
    board: Optional[List[List[int]]]


def _run_demo():
    """演示主循环"""
    global _demo_state

    while not _demo_state['stop_event'].is_set():
        while _demo_state['pause_event'].is_set():
            if _demo_state['stop_event'].is_set():
                break
            time.sleep(0.1)

        if _demo_state['stop_event'].is_set():
            break

        game = _demo_state['game']
        ai = _demo_state['ai_player']

        if game is None or ai is None or game.is_game_over():
            _demo_state['is_running'] = False
            break

        # 执行一步
        ai.play_step(game)

        # 更新回调
        if _demo_state['on_update']:
            _demo_state['on_update'](game.get_state())

        # 使用当前速度计算延迟
        with _demo_state['speed_lock']:
            speed = _demo_state['speed']
        interval = 1.0 / speed if speed > 0 else 0.1
        time.sleep(interval)

    _demo_state['is_running'] = False
    _demo_state['is_paused'] = False


def _get_chromosome_from_model_id(model_id: int) -> Chromosome:
    """根据模型ID获取染色体"""
    manager = get_training_manager()
    models = manager.list_models()

    if model_id < 0 or model_id >= len(models):
        raise HTTPException(status_code=404, detail='Model not found')

    model = models[model_id]
    return manager.load_model(model['filepath'])


@router.post('/start/{model_id}')
async def start_demo_with_model(model_id: int, speed: float = 1.0, seed: Optional[int] = None):
    """使用指定模型开始演示"""
    global _demo_state

    if _demo_state['is_running']:
        return {
            'success': False,
            'message': 'Demo is already running',
        }

    chromosome = _get_chromosome_from_model_id(model_id)

    # 创建AI玩家
    ai_chromosome = AIChromosome(
        lines_cleared=chromosome.lines_cleared,
        holes=chromosome.holes,
        bumpiness=chromosome.bumpiness,
        aggregate_height=chromosome.aggregate_height,
        complete_lines=chromosome.complete_lines,
        max_height=chromosome.max_height,
        wells=chromosome.wells,
    )

    _demo_state['game'] = Game(seed=seed)
    _demo_state['game'].start()
    _demo_state['ai_player'] = AIPlayer(chromosome=ai_chromosome)
    _demo_state['stop_event'].clear()
    _demo_state['pause_event'].clear()
    with _demo_state['speed_lock']:
        _demo_state['speed'] = speed

    # 启动演示线程
    _demo_state['thread'] = threading.Thread(
        target=_run_demo,
        daemon=True,
    )
    _demo_state['is_running'] = True
    _demo_state['thread'].start()

    return {
        'success': True,
        'message': 'Demo started',
        'state': _demo_state['game'].get_state(),
    }


@router.post('/stop')
async def stop_demo():
    """停止演示"""
    global _demo_state

    if not _demo_state['is_running']:
        return {
            'success': False,
            'message': 'No demo is running',
        }

    _demo_state['stop_event'].set()
    _demo_state['pause_event'].clear()

    if _demo_state['thread']:
        _demo_state['thread'].join(timeout=2)

    _demo_state['is_running'] = False
    _demo_state['is_paused'] = False

    final_state = _demo_state['game'].get_state() if _demo_state['game'] else None

    return {
        'success': True,
        'message': 'Demo stopped',
        'final_state': final_state,
    }


@router.post('/pause')
async def pause_demo():
    """暂停演示"""
    global _demo_state

    if not _demo_state['is_running']:
        return {'success': False, 'message': 'No demo is running'}

    if _demo_state['is_paused']:
        return {'success': False, 'message': 'Demo is already paused'}

    _demo_state['pause_event'].set()
    _demo_state['is_paused'] = True

    return {'success': True, 'message': 'Demo paused'}


@router.post('/resume')
async def resume_demo():
    """恢复演示"""
    global _demo_state

    if not _demo_state['is_running']:
        return {'success': False, 'message': 'No demo is running'}

    if not _demo_state['is_paused']:
        return {'success': False, 'message': 'Demo is not paused'}

    _demo_state['pause_event'].clear()
    _demo_state['is_paused'] = False

    return {'success': True, 'message': 'Demo resumed'}


@router.get('/status')
async def get_demo_status():
    """获取演示状态"""
    global _demo_state

    game = _demo_state['game']
    state = game.get_state() if game else None

    return {
        'is_running': _demo_state['is_running'],
        'is_paused': _demo_state['is_paused'],
        'state': state,
    }


@router.post('/restart')
async def restart_demo(speed: float = 1.0, seed: Optional[int] = None):
    """重新开始演示（使用当前模型）"""
    global _demo_state

    if not _demo_state['is_running']:
        return {'success': False, 'message': 'No demo is running'}

    # 停止当前演示
    _demo_state['stop_event'].set()
    if _demo_state['thread']:
        _demo_state['thread'].join(timeout=2)

    # 重新开始
    _demo_state['game'] = Game(seed=seed)
    _demo_state['game'].start()
    _demo_state['stop_event'].clear()
    _demo_state['pause_event'].clear()
    with _demo_state['speed_lock']:
        _demo_state['speed'] = speed

    _demo_state['thread'] = threading.Thread(
        target=_run_demo,
        daemon=True,
    )
    _demo_state['is_running'] = True
    _demo_state['is_paused'] = False
    _demo_state['thread'].start()

    return {
        'success': True,
        'message': 'Demo restarted',
        'state': _demo_state['game'].get_state(),
    }


@router.post('/speed')
async def set_demo_speed(speed: float = 1.0):
    """设置演示速度"""
    global _demo_state

    if not _demo_state['is_running']:
        return {'success': False, 'message': 'No demo is running'}

    with _demo_state['speed_lock']:
        _demo_state['speed'] = speed

    return {
        'success': True,
        'message': f'Speed set to {speed}',
        'speed': speed,
    }

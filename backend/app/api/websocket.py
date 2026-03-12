"""
WebSocket路由 - 实时推送训练进度
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import json
import asyncio
from typing import Dict, Any

from ..core.training.manager import get_training_manager

router = APIRouter(tags=['websocket'])


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """接受新连接"""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """断开连接"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        """广播消息给所有连接"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

    async def send_personal(self, websocket: WebSocket, message: Dict[str, Any]):
        """发送消息给特定连接"""
        try:
            await websocket.send_json(message)
        except:
            pass


manager = ConnectionManager()


async def send_training_updates():
    """定期发送训练更新"""
    while True:
        training_manager = get_training_manager()

        if training_manager.is_running:
            state = training_manager.get_state()
            await manager.broadcast({
                'type': 'training_update',
                'data': state,
            })

        await asyncio.sleep(0.5)  # 每0.5秒更新一次


@router.websocket('/ws/training')
async def training_websocket(websocket: WebSocket):
    """训练进度WebSocket"""
    await manager.connect(websocket)

    try:
        # 设置训练管理器的回调
        training_manager = get_training_manager()

        # 发送初始状态
        await manager.send_personal(websocket, {
            'type': 'initial_state',
            'data': training_manager.get_state(),
        })

        # 处理客户端消息
        while True:
            try:
                # 接收消息（带超时）
                data = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=1.0
                )
                message = json.loads(data)

                # 处理不同类型的消息
                if message.get('type') == 'ping':
                    await manager.send_personal(websocket, {
                        'type': 'pong',
                        'data': training_manager.get_state(),
                    })

            except asyncio.TimeoutError:
                # 超时，发送当前状态
                if training_manager.is_running:
                    await manager.send_personal(websocket, {
                        'type': 'training_update',
                        'data': training_manager.get_state(),
                    })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)


@router.websocket('/ws/demo')
async def demo_websocket(websocket: WebSocket):
    """演示进度WebSocket"""
    await manager.connect(websocket)

    try:
        from .demo import _demo_state

        # 发送初始状态
        game = _demo_state.get('game')
        if game:
            await manager.send_personal(websocket, {
                'type': 'initial_state',
                'data': game.get_state(),
            })

        # 处理客户端消息
        while True:
            try:
                data = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=0.2
                )
                message = json.loads(data)

                if message.get('type') == 'ping':
                    game = _demo_state.get('game')
                    if game:
                        await manager.send_personal(websocket, {
                            'type': 'pong',
                            'data': game.get_state(),
                        })

            except asyncio.TimeoutError:
                # 发送演示状态
                game = _demo_state.get('game')
                if _demo_state.get('is_running') and game:
                    await manager.send_personal(websocket, {
                        'type': 'demo_update',
                        'data': game.get_state(),
                    })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)

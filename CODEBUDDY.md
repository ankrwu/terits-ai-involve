# CODEBUDDY.md

This file provides guidance to CodeBuddy Code when working with code in this repository.

## 项目概述

AI俄罗斯方块训练游戏网站，使用遗传算法训练AI玩俄罗斯方块。前端 React 展示训练过程，后端 FastAPI + 多进程并行训练。

## 技术栈

- **前端**: React + React Context (状态管理)
- **后端**: Python FastAPI
- **AI算法**: 遗传算法
- **实时通信**: WebSocket
- **训练方式**: CPU多进程并行 (4-8个进程)

## 项目结构

```
terits/
├── frontend/           # React前端
│   └── src/
│       ├── components/ # Game/Training/Layout组件
│       ├── hooks/      # useTetris, useWebSocket, useTraining
│       ├── services/   # API和WebSocket封装
│       ├── context/    # React Context状态管理
│       └── utils/      # 工具函数
│
├── backend/            # Python后端
│   └── app/
│       ├── api/        # REST路由和WebSocket
│       ├── core/
│       │   ├── tetris/ # 游戏逻辑
│       │   ├── genetic/# 遗传算法
│       │   └── training/ # 多进程训练
│       ├── models/     # Pydantic模型
│       └── utils/      # 存储、日志
│
└── saved_models/       # 保存的模型
```

## 遗传算法配置

- **染色体编码**: 7个特征权重 (lines_cleared, holes, bumpiness, aggregate_height, complete_lines, max_height, wells)
- **种群规模**: 50-100（深度模式）
- **训练代数**: 1000+ 代
- **选择策略**: 锦标赛选择
- **交叉操作**: 算术交叉
- **变异操作**: 高斯变异

## API 端点

### REST API
- `POST /api/training/start` - 开始训练
- `POST /api/training/stop` - 停止训练
- `POST /api/training/pause` - 暂停训练
- `POST /api/training/resume` - 恢复训练
- `GET /api/training/status` - 获取训练状态
- `GET /api/models` - 获取模型列表
- `POST /api/models/save` - 保存模型
- `POST /api/models/load/{id}` - 加载模型
- `DELETE /api/models/{id}` - 删除模型
- `POST /api/demo/start/{id}` - 开始演示

### WebSocket
- `ws://host/ws/training` - 训练进度实时推送

## 开发阶段

1. **阶段1**: 基础框架搭建（FastAPI + React骨架）
2. **阶段2**: 游戏逻辑实现（俄罗斯方块核心 + AI决策）
3. **阶段3**: 遗传算法实现（染色体、选择、交叉、变异）
4. **阶段4**: 多进程训练（TrainerManager + Worker池）
5. **阶段5**: 模型管理与演示（保存/加载 + 演示控制）
6. **阶段6**: 优化与测试

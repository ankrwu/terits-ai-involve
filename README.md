# AI俄罗斯方块训练系统

使用遗传算法训练AI玩俄罗斯方块的Web应用。前端使用React展示训练过程和游戏演示，后端使用FastAPI实现多进程并行训练。

## 功能特性

- **遗传算法训练**: 通过自然选择原理训练AI玩家
- **实时训练监控**: WebSocket实时推送训练进度
- **多进程并行**: 支持4-8个CPU核心并行训练
- **模型管理**: 保存、加载、删除训练好的模型
- **游戏演示**: 实时观看训练好的AI玩游戏
- **速度调节**: 演示时可调整游戏速度(1x-20x)
- **高级配置**: 可自定义种群规模、变异率、交叉率等参数

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + React Context |
| 后端 | Python FastAPI + Uvicorn |
| AI算法 | 遗传算法 (锦标赛选择、算术交叉、高斯变异) |
| 实时通信 | WebSocket |
| 训练方式 | CPU多进程并行 |

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 安装与启动

```bash
# 克隆项目
git clone <repository-url>
cd terits

# 一键启动（自动创建虚拟环境并安装依赖）
./start.sh
```

启动完成后访问:
- **前端**: http://localhost:3002
- **后端API**: http://localhost:8080
- **API文档**: http://localhost:8080/docs

### 停止服务

```bash
./stop.sh
```

## 项目结构

```
terits/
├── frontend/                # React前端
│   ├── src/
│   │   ├── components/      # UI组件
│   │   │   ├── Game.js      # 游戏显示组件
│   │   │   ├── Training.js  # 训练控制面板
│   │   │   └── Layout.js    # 页面布局
│   │   ├── services/        # API封装
│   │   │   └── api.js       # REST API调用
│   │   ├── App.js           # 主应用组件
│   │   └── App.css          # 样式文件
│   └── package.json
│
├── backend/                 # Python后端
│   ├── app/
│   │   ├── api/             # API路由
│   │   │   ├── training.py  # 训练控制API
│   │   │   ├── demo.py      # 演示API
│   │   │   └── models.py    # 模型管理API
│   │   ├── core/
│   │   │   ├── tetris/      # 俄罗斯方块游戏逻辑
│   │   │   │   ├── game.py  # 游戏核心
│   │   │   │   └── ai_player.py  # AI玩家
│   │   │   ├── genetic/     # 遗传算法
│   │   │   │   └── chromosome.py  # 染色体编码
│   │   │   └── training/    # 训练系统
│   │   │       ├── trainer.py  # 单进程训练器
│   │   │       └── manager.py  # 多进程管理器
│   │   ├── models/          # 数据模型
│   │   └── main.py          # FastAPI应用入口
│   └── requirements.txt
│
├── saved_models/            # 保存的模型文件
├── start.sh                 # 启动脚本
├── stop.sh                  # 停止脚本
└── README.md
```

## 遗传算法详解

### 染色体编码

每个个体(染色体)包含7个特征权重，用于评估方块放置位置的好坏:

| 特征 | 说明 |
|------|------|
| lines_cleared | 消除的行数 |
| holes | 空洞数量（被方块包围的空格） |
| bumpiness | 地形平整度（相邻列高度差之和） |
| aggregate_height | 所有列高度之和 |
| complete_lines | 可消除行数 |
| max_height | 最高列高度 |
| wells | 深坑数量 |

### 算法参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| population_size | 50 | 种群规模 |
| max_generations | 1000 | 最大代数 |
| games_per_individual | 3 | 每个个体评估的游戏局数 |
| max_moves_per_game | 10000 | 每局最大移动次数 |
| elite_count | 2 | 精英保留数量 |
| tournament_size | 3 | 锦标赛选择规模 |
| crossover_rate | 0.8 | 交叉概率 |
| mutation_rate | 0.1 | 变异概率 |
| mutation_strength | 0.2 | 变异强度 |

### 选择策略

使用锦标赛选择: 随机选取N个个体，选择其中适应度最高的。

### 交叉操作

使用算术交叉: 子代染色体 = α × 父代1 + (1-α) × 父代2

### 变异操作

使用高斯变异: 以一定概率对每个基因添加正态分布的随机扰动。

## API 端点

### 训练控制

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/api/training/start` | 开始训练 |
| POST | `/api/training/stop` | 停止训练 |
| POST | `/api/training/pause` | 暂停训练 |
| POST | `/api/training/resume` | 恢复训练 |
| GET | `/api/training/status` | 获取训练状态 |

### 模型管理

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/models` | 获取模型列表 |
| POST | `/api/models/save` | 保存当前最佳模型 |
| DELETE | `/api/models/{id}` | 删除指定模型 |

### 演示控制

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/api/demo/start/{id}?speed=5` | 开始演示 |
| POST | `/api/demo/stop` | 停止演示 |
| POST | `/api/demo/pause` | 暂停演示 |
| POST | `/api/demo/resume` | 恢复演示 |
| POST | `/api/demo/speed?speed=10` | 设置演示速度 |
| GET | `/api/demo/status` | 获取演示状态 |

### WebSocket

| 端点 | 说明 |
|------|------|
| `ws://localhost:8080/ws/training` | 训练进度实时推送 |

## 使用指南

### 1. 开始训练

1. 打开 http://localhost:3002
2. 点击"显示高级配置"调整参数（可选）
3. 点击"开始训练"
4. 观察训练进度和最佳分数变化

### 2. 保存模型

1. 等待训练完成或手动停止
2. 点击"保存模型"
3. 模型将保存在 `saved_models/` 目录

### 3. 观看演示

1. 在"模型演示"区域选择已保存的模型
2. 调整演示速度滑块
3. 点击"开始演示"
4. 实时观看AI玩游戏

## 开发

### 前端开发

```bash
cd frontend
npm install
PORT=3002 npm start
```

### 后端开发

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r backend/requirements.txt

# 启动开发服务器
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8080
```

## 许可证

MIT License

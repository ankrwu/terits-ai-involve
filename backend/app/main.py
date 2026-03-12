"""
AI俄罗斯方块训练游戏 - FastAPI入口文件
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI俄罗斯方块训练系统",
    description="使用遗传算法训练AI玩俄罗斯方块",
    version="1.0.0"
)

# CORS配置 - 允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """健康检查端点"""
    return {"status": "ok", "message": "AI俄罗斯方块训练系统运行中"}


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}


# 注册API路由
from .api import training_router, models_router, demo_router, websocket_router

app.include_router(training_router)
app.include_router(models_router)
app.include_router(demo_router)
app.include_router(websocket_router)

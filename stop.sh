#!/bin/bash

# 停止AI俄罗斯方块训练系统

echo "停止后端服务..."
pkill -f "uvicorn backend" 2>/dev/null && echo "✓ 后端已停止" || echo "后端未运行"

echo "停止前端服务..."
pkill -f "react-scripts" 2>/dev/null && echo "✓ 前端已停止" || echo "前端未运行"

echo "所有服务已停止"

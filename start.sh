#!/bin/bash

# AI俄罗斯方块训练系统启动脚本
# 使用方法: ./start.sh

# 项目目录
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_PORT=8080
FRONTEND_PORT=3002

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}  AI俄罗斯方块训练系统${NC}"
echo -e "${GREEN}================================${NC}"

# 检查虚拟环境
if [ ! -d "$PROJECT_DIR/venv" ]; then
    echo -e "${YELLOW}创建虚拟环境...${NC}"
    cd "$PROJECT_DIR"
    python3 -m venv venv
    source venv/bin/activate
    pip install -r backend/requirements.txt -q
fi

# 关闭旧进程
echo -e "${YELLOW}关闭旧进程...${NC}"
pkill -9 -f "uvicorn backend" 2>/dev/null || true
pkill -9 -f "react-scripts" 2>/dev/null || true
sleep 2

# 启动后端
echo -e "${GREEN}启动后端服务 (端口 $BACKEND_PORT)...${NC}"
cd "$PROJECT_DIR"
source venv/bin/activate
nohup uvicorn backend.app.main:app --host 127.0.0.1 --port $BACKEND_PORT > /tmp/terits_backend.log 2>&1 &
BACKEND_PID=$!
echo "后端PID: $BACKEND_PID"

# 等待后端启动
echo -e "${YELLOW}等待后端启动...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:$BACKEND_PORT/ > /dev/null 2>&1; then
        echo -e "${GREEN}✓ 后端启动成功${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ 后端启动超时，请检查日志: /tmp/terits_backend.log${NC}"
        tail -20 /tmp/terits_backend.log
        exit 1
    fi
    sleep 1
done

# 启动前端
echo -e "${GREEN}启动前端服务 (端口 $FRONTEND_PORT)...${NC}"
cd "$PROJECT_DIR/frontend"
rm -f /tmp/terits_frontend.log

# 创建.env文件设置端口
echo "PORT=$FRONTEND_PORT" > .env
echo "BROWSER=none" >> .env

nohup npm start > /tmp/terits_frontend.log 2>&1 &
FRONTEND_PID=$!
echo "前端PID: $FRONTEND_PID"

# 等待前端启动
echo -e "${YELLOW}等待前端编译...${NC}"
for i in {1..60}; do
    if curl -s http://localhost:$FRONTEND_PORT > /dev/null 2>&1; then
        echo -e "${GREEN}✓ 前端启动成功${NC}"
        break
    fi
    if [ $i -eq 60 ]; then
        echo -e "${RED}✗ 前端启动超时，请检查日志: /tmp/terits_frontend.log${NC}"
        tail -20 /tmp/terits_frontend.log
        exit 1
    fi
    sleep 1
done

echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}  服务已启动${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo -e "前端地址: ${YELLOW}http://localhost:$FRONTEND_PORT${NC}"
echo -e "后端地址: ${YELLOW}http://localhost:$BACKEND_PORT${NC}"
echo -e "API文档:  ${YELLOW}http://localhost:$BACKEND_PORT/docs${NC}"
echo ""
echo -e "日志文件:"
echo "  后端: /tmp/terits_backend.log"
echo "  前端: /tmp/terits_frontend.log"
echo ""
echo -e "停止服务: ${RED}./stop.sh${NC}"
echo ""

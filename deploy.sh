#!/bin/bash
set -e
cd "$(dirname "$0")"

echo "=== VisFlow 部署 ==="

# 后端虚拟环境
if [ ! -d "venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3 -m venv venv
fi
source venv/bin/activate

echo "安装 Python 依赖..."
pip install -r backend/requirements.txt -q

# 前端构建
if command -v node &>/dev/null; then
    cd frontend
    if [ ! -d "node_modules" ]; then
        echo "安装前端依赖..."
        npm install
    fi
    echo "构建前端..."
    npm run build
    cd ..
fi

echo "启动服务..."
exec venv/bin/uvicorn backend.main:app --host 0.0.0.0 --port 5180

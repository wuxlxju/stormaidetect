#!/bin/bash

# 激活虚拟环境
source venv/bin/activate

# 检查环境变量
if [ ! -f .env ]; then
    echo "警告: .env 文件不存在，请先配置环境变量"
    exit 1
fi

# 运行应用
if [ "$1" == "prod" ]; then
    echo "启动生产环境..."
    gunicorn -w 4 -b 0.0.0.0:5000 --timeout 120 --access-logfile - --error-logfile - app:app
else
    echo "启动开发环境..."
    python app.py
fi


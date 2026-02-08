@echo off
echo 启动AI检测平台后端...

REM 检查虚拟环境
if not exist venv (
    echo 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 检查依赖
if not exist venv\Lib\site-packages\flask (
    echo 安装依赖...
    pip install -r requirements.txt
)

REM 检查环境变量文件
if not exist .env (
    echo 警告: .env 文件不存在，将使用默认配置
)

REM 运行应用
if "%1"=="prod" (
    echo 启动生产环境...
    gunicorn -w 4 -b 0.0.0.0:5000 --timeout 120 app:app
) else (
    echo 启动开发环境...
    python app.py
)

pause


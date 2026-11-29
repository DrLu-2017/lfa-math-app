@echo off
chcp 65001 >nul
echo [1/3] 检查 Python 虚拟环境...
if not exist ".venv" (
    where python >nul 2>nul
    if %errorlevel% equ 0 (
        python -m venv .venv
    ) else (
        py -m venv .venv
    )
)

echo [2/3] 安装/更新依赖...
call .venv\Scripts\activate.bat
pip install -r requirements.txt -q

echo [3/3] 启动 Streamlit 本地开发服务器...
streamlit run app.py --server.port 8501
pause

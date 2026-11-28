#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "=== [1/4] 更新 Termux 源与基础工具 ==="
pkg update -y && pkg upgrade -y
pkg install -y python git openssh iproute2

echo "=== [2/4] 安装预编译依赖（避免 pip 编译报错）==="
pkg install -y python-pillow python-numpy || true

echo "=== [3/4] 升级 pip 并安装 Streamlit、SymPy 与 Plotly ==="
pip install --upgrade pip
pip install streamlit sympy plotly

echo "=== [4/4] 安装完成！==="
echo "请运行: bash scripts/start_termux.sh 启动服务"

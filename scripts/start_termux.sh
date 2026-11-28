#!/data/data/com.termux/files/usr/bin/bash

# 1. 开启唤醒锁，防止华为手机息屏后断网或暂停进程
termux-wake-lock

# 2. 获取手机当前局域网 IP
LAN_IP=$(ip route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}')

echo "=========================================="
echo "📐 LFA Math Lab 正在启动..."
echo "📱 请在 iPad Safari 打开:"
echo "   http://${LAN_IP:-<手机IP>}:8501"
echo "=========================================="

# 3. 启动 Streamlit（监听局域网所有地址）
streamlit run app.py \
  --server.address 0.0.0.0 \
  --server.port 8501 \
  --server.headless true \
  --browser.gatherUsageStats false

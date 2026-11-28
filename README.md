# 📐 LFA Buc Math Lab (6ème / Klasse 6)

法德双语初中数学交互式预习、动态练习与模拟考 Web App（专为旧华为手机 Termux 部署 + iPad 局域网访问优化）。

## 1. 本地开发（PC / Antigravity）
Windows 直接双击运行 `run_dev.bat`，或在终端执行：
```bash
pip install -r requirements.txt
streamlit run app.py --server.port 8501
```

## 2. 推送到 GitHub
```bash
git init
git add .
git commit -m "feat: initial LFA Buc 6eme math app"
git branch -M main
git remote add origin https://github.com/<你的用户名>/lfa-math-app.git
git push -u origin main
```

## 3. 旧华为手机（Termux）一键部署
```bash
git clone https://github.com/<你的用户名>/lfa-math-app.git
cd lfa-math-app
bash scripts/install_termux.sh
bash scripts/start_termux.sh
```
启动后在 iPad Safari 打开终端显示的 `http://<手机IP>:8501`，点击“分享 → 添加到主屏幕”即可全屏使用。

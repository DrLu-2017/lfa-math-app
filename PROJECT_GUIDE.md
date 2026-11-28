# LFA Buc Math Lab - 开发规范 (给 AI Agent 的上下文)

## 项目目标
面向 LFA Buc（法德双语中学）初中生的数学预习、复习与模拟考 Web App。

## 运行环境限制（严格遵守）
1. **部署端**：旧华为手机 + Termux（ARM64 Android），局域网供 iPad Safari 访问。
2. **依赖红线**：禁止引入难以在 Termux 编译的重型库（如 scipy、matplotlib、torch）。图形可视化优先用 `plotly` 或原生 SVG/HTML；公式与判题仅用 `sympy`；存储用内置 `sqlite3`。
3. **双语规范**：所有 UI、题目、解析均需支持 `FR` / `DE` 切换，模拟考模式保持法德混合出题。
4. **代码结构**：新章节题型统一在 `curriculum.py` 中扩展，保持页面逻辑（`views/`）与题库解耦。

from __future__ import annotations
import streamlit as st
import plotly.graph_objects as go
from curriculum import DOMAINS, TOPICS
from db import (
    get_stats,
    get_topic_progress,
    get_help_requests,
    resolve_help_request,
    create_parent_mission,
    get_parent_missions,
    delete_parent_mission,
    update_parent_pin,
    add_xp,
)
from gamification import get_level_info, topic_mastery

stats = get_stats()
lang = st.session_state.lang

if "parent_unlocked" not in st.session_state:
    st.session_state.parent_unlocked = False

st.header("👨‍👩‍👧 家长空间 / Espace Parent")

# ==========================================
# 1. 家长 PIN 码验证门禁
# ==========================================
if not st.session_state.parent_unlocked:
    with st.container(border=True):
        st.subheader("🔐 请输入家长密码 / Code PIN Parent")
        if stats["parent_pin"] == "0000":
            st.info("💡 首次使用默认密码为 **`0000`**（登录后可在「⚙️ 家长设置」中修改）。")
        pin_input = st.text_input("PIN", type="password", max_chars=8, placeholder="0000")
        if st.button("🔓 进入家长模式 / Déverrouiller", type="primary"):
            if pin_input == stats["parent_pin"]:
                st.session_state.parent_unlocked = True
                st.rerun()
            else:
                st.error("❌ 密码不正确 / Code PIN incorrect.")
    st.stop()

# 顶部状态栏 + 一键锁定按钮
top_l, top_r = st.columns([4, 1])
with top_l:
    lvl = get_level_info(stats["xp"], "FR")
    st.caption(
        f"当前学习账号：**{stats['avatar']} {stats['username']}** · Niv.{lvl['level']} ({lvl['title']}) · ⚡ {stats['xp']} XP · 🪙 {stats['coins']} 金币"
    )
with top_r:
    if st.button("🔒 锁定退出", use_container_width=True):
        st.session_state.parent_unlocked = False
        st.rerun()

tab_dash, tab_sos, tab_missions, tab_settings = st.tabs(
    [
        "📊 学情诊断图谱",
        f"🆘 求助收件箱 ({stats['open_sos']})",
        "🎯 发布任务与奖励",
        "⚙️ 家长设置",
    ]
)

# ==========================================
# Tab 1: 学情诊断与 iParcours 2025 掌握度
# ==========================================
with tab_dash:
    progress_map = get_topic_progress()
    total_attempts = sum(v["attempts"] for v in progress_map.values())
    total_correct = sum(v["correct"] for v in progress_map.values())
    overall_acc = round((total_correct / total_attempts) * 100, 1) if total_attempts > 0 else 0.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("累计答对 / 总题数", f"{total_correct} / {total_attempts}")
    m2.metric("综合正确率", f"{overall_acc}%")
    m3.metric("待复习错题", stats["pending_mistakes"])
    m4.metric("待处理求助 (SOS)", stats["open_sos"])

    # 按四大模块汇总正确题数与平均正确率
    dom_names, dom_scores = [], []
    for d_key, d_meta in DOMAINS.items():
        d_topics = [k for k, v in TOPICS.items() if v["domain"] == d_key]
        d_corr = sum(progress_map.get(k, {"correct": 0})["correct"] for k in d_topics)
        # 以每章 10 题满分折算模块完成度百分比
        pct = min(100, round((d_corr / (len(d_topics) * 10)) * 100))
        dom_names.append(f"{d_meta['badge']} {d_meta['FR']}")
        dom_scores.append(pct)

    fig = go.Figure(
        go.Bar(
            x=dom_scores,
            y=dom_names,
            orientation="h",
            marker=dict(color=["#EA580C", "#16A34A", "#DB2777", "#2563EB"]),
            text=[f"{s}%" for s in dom_scores],
            textposition="auto",
        )
    )
    fig.update_layout(
        title="iParcours 6e (2025) 四大模块掌握进度 (%)",
        height=250,
        margin=dict(t=40, b=20, l=10, r=20),
        xaxis=dict(range=[0, 105], title="完成度 (%)"),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📋 12 章节详细诊断")
    rows_table = []
    for t_key, t_meta in TOPICS.items():
        p = progress_map.get(t_key, {"correct": 0, "attempts": 0})
        att, cor = p["attempts"], p["correct"]
        acc = f"{round((cor / att) * 100)}%" if att > 0 else "—"
        if att == 0:
            diag = "⚪ 尚未练习"
        elif cor / att < 0.6:
            diag = "⚠️ 薄弱（建议辅导）"
        elif cor >= 8:
            diag = "🌟 掌握扎实"
        else:
            diag = "📈 稳步提升"
        rows_table.append(
            {
                "章节": t_meta["FR"],
                "段位": topic_mastery(cor, "FR"),
                "答对 / 作答": f"{cor} / {att}",
                "正确率": acc,
                "诊断建议": diag,
            }
        )
    st.dataframe(rows_table, use_container_width=True, hide_index=True)

# ==========================================
# Tab 2: 孩子 SOS 求助收件箱
# ==========================================
with tab_sos:
    st.caption("当孩子在练习或趣味题卡壳时，点击「🆘 Demander de l'aide」发来的题目会显示在这里，并附带标准答案与解析，方便您晚上一起讲题。")
    open_reqs = get_help_requests("open")
    if not open_reqs:
        st.success("🎉 目前没有待处理的求助！孩子一切顺利。")
    else:
        for req in open_reqs:
            with st.container(border=True):
                t_title = TOPICS.get(req["topic"], {}).get("FR", req["topic"])
                st.markdown(f"#### 🆘 [{t_title}] — *{req['created_at']}*")
                st.warning(f"🗣️ **孩子留言 / 卡壳原因**：{req['student_note']}")
                st.markdown(f"**原题**：{req['prompt']}")
                st.latex(req["latex_expr"])
                st.info(
                    f"🔑 **参考答案**：`{req['correct_answer']}`\n\n"
                    f"📖 **教材方法解析（可直接讲给孩子听）**：{req['explanation']}"
                )
                reply_txt = st.text_input(
                    "💌 给孩子的鼓励留言（孩子将在首页收到通知）",
                    value="Bravo d'avoir posé la question ! On a bien compris l'astuce ensemble 💪",
                    key=f"reply_{req['id']}",
                )
                if st.button("✅ 已当面讲通并奖励孩子 (+15 XP & +5 🪙)", key=f"res_btn_{req['id']}", type="primary"):
                    resolve_help_request(req["id"], reply_txt, bonus_xp=15)
                    st.toast("🎉 已标记解决，并为孩子发放了 +15 XP 积极提问奖励！")
                    st.rerun()

    with st.expander("📂 查看已解决的历史求助记录"):
        done_reqs = get_help_requests("resolved")
        if not done_reqs:
            st.caption("暂无历史记录。")
        for r in done_reqs:
            st.markdown(f"- ✅ **{r['created_at']}** · {r['prompt']} → 答案 `{r['correct_answer']}` *(留言：{r['parent_reply']})*")

# ==========================================
# Tab 3: 发布任务与契约奖励 (Missions)
# ==========================================
with tab_missions:
    col_create, col_praise = st.columns([2, 1])

    with col_create:
        with st.container(border=True):
            st.subheader("🎯 给孩子发布新任务")
            with st.form("new_mission_form", clear_on_submit=True):
                m_title = st.text_input("任务名称（显示在孩子任务面板）", placeholder="例如：Sommatif N1-N2 考前冲刺 / 周末几何小达人")
                m_topic = st.selectbox(
                    "指定章节",
                    options=["all"] + list(TOPICS.keys()),
                    format_func=lambda k: "📚 任意章节均可 (Tous chapitres)" if k == "all" else TOPICS[k]["FR"],
                )
                c_a, c_b = st.columns(2)
                m_target = c_a.number_input("目标答对题数", min_value=2, max_value=50, value=6, step=1)
                m_xp = c_b.number_input("系统 XP 奖励", min_value=20, max_value=200, value=50, step=10)
                m_note = st.text_input("🎁 家庭实物/特权奖励约定（选填）", placeholder="例如：周日自选甜点 🍰 / 周末多看一集动画片")
                sub_m = st.form_submit_button("🚀 发布到孩子的任务栏", type="primary", use_container_width=True)

            if sub_m:
                if not m_title.strip():
                    st.warning("请填写任务名称！")
                else:
                    create_parent_mission(m_title, m_topic, int(m_target), int(m_xp), m_note)
                    st.success("✅ 任务已发布！孩子在首页「Missions de Papa / Maman」即可看到进度条。")
                    st.rerun()

    with col_praise:
        with st.container(border=True):
            st.subheader("🌟 课堂/作业表扬加分")
            st.caption("呼应学校老师的 **Note de valorisation**（作业工整、积极订正笔记、考前主动复习），随时给孩子发一笔惊喜奖励！")
            if st.button("🏅 发放表扬奖 (+25 XP & +10 🪙)", use_container_width=True):
                add_xp(25, coins=10)
                st.balloons()
                st.toast("🎉 已为孩子发放 +25 XP 与 +10 枚金币！")
                st.rerun()

    st.subheader("📋 任务列表与完成状态")
    all_missions = get_parent_missions(include_claimed=True)
    if not all_missions:
        st.caption("暂未发布任务。")
    for m in all_missions:
        with st.container(border=True):
            mc1, mc2 = st.columns([4, 1])
            status_badge = "🏆 已领取奖励" if m["claimed"] else ("✅ 已达标（待孩子点击领奖）" if m["completed"] else "⏳ 进行中")
            t_str = "任意章节" if m["topic"] == "all" else TOPICS.get(m["topic"], {}).get("code", m["topic"])
            mc1.markdown(
                f"**{m['title']}** `[{t_str}]` — {status_badge}  \n"
                f"进度：`{m['current_count']} / {m['target_count']}` · 奖励：`+{m['reward_xp']} XP` {('· 🎁 ' + m['reward_note']) if m['reward_note'] else ''}"
            )
            if mc2.button("🗑️ 删除", key=f"del_m_{m['id']}", use_container_width=True):
                delete_parent_mission(m["id"])
                st.rerun()

# ==========================================
# Tab 4: 家长设置
# ==========================================
with tab_settings:
    with st.container(border=True):
        st.subheader("🔐 修改家长模式 PIN 密码")
        new_pin = st.text_input("输入新密码（建议 4 位数字）", value=stats["parent_pin"], max_chars=8)
        if st.button("💾 保存新密码", type="primary"):
            update_parent_pin(new_pin)
            st.success("✅ 家长密码已更新！")
            st.rerun()

from __future__ import annotations
import streamlit as st
import plotly.graph_objects as go
from curriculum import DOMAINS, TOPICS
from db import (
    get_family,
    get_students_in_family,
    get_stats,
    get_topic_progress,
    get_help_requests,
    resolve_help_request,
    create_parent_mission,
    get_parent_missions,
    delete_parent_mission,
    update_parent_pin,
    update_family,
    add_student,
    delete_student,
    create_family,
    add_xp,
    update_student_pin,
    reset_student_onboarding,
)
from gamification import AVATARS, get_level_info, topic_mastery, compute_island_stars
from themes import get_theme_meta

fam_id = st.session_state.get("active_family_id", 1)
fam = get_family(fam_id)
members = get_students_in_family(fam_id)

if "parent_unlocked" not in st.session_state:
    st.session_state.parent_unlocked = False

st.header(f"👨‍👩‍👧 家长控制台 · {fam['family_name']}")

# ==========================================
# 1. 家庭 PIN 码门禁
# ==========================================
if not st.session_state.parent_unlocked:
    with st.container(border=True):
        st.subheader("🔐 请输入家长 PIN 码 / Code PIN Parent")
        if fam["parent_pin"] == "0000":
            st.info("💡 首次使用默认密码为 **`0000`**（登录后可在「👨‍👩‍👧 家庭与成员管理」中修改）。")
        pin_input = st.text_input("PIN", type="password", max_chars=8, placeholder="0000")
        if st.button("🔓 进入家长模式 / Déverrouiller", type="primary"):
            if pin_input == fam["parent_pin"]:
                st.session_state.parent_unlocked = True
                st.rerun()
            else:
                st.error("❌ 密码不正确 / Code PIN incorrect.")
    st.stop()

# 顶部状态栏
top_l, top_r = st.columns([4, 1])
with top_l:
    st.caption(f"🏡 家庭：**{fam['family_name']}** · 🏝️ 小岛名：**{fam['island_name']}** · 👶 孩子账号数：**{len(members)}**")
with top_r:
    if st.button("🔒 锁定并退出家长模式", use_container_width=True):
        st.session_state.parent_unlocked = False
        st.session_state.auth_role = None
        st.rerun()

open_reqs = get_help_requests(status="open", family_id=fam_id)

tab_dash, tab_sos, tab_missions, tab_family = st.tabs(
    [
        "📊 家庭学情诊断",
        f"🆘 SOS 求助箱 ({len(open_reqs)})",
        "🎯 任务与奖励契约",
        "👨‍👩‍👧 家庭与成员管理",
    ]
)

# ==========================================
# Tab 1: 多子女总览 + 单孩子学情雷达
# ==========================================
with tab_dash:
    st.subheader("🏡 家庭成员成长榜")
    overview_rows = []
    for m in members:
        ms = get_stats(m["id"])
        t_key = ms.get("theme", "nook")
        tm = get_theme_meta(t_key)
        lvl = get_level_info(ms["xp"], "FR", t_key)
        stars = compute_island_stars(ms["inventory"], t_key)
        overview_rows.append(
            {
                "成员": f"{ms['avatar']} {ms['username']}",
                "当前冒险主题": f"{tm['icon']} {tm['FR'].split('(')[0].strip()}",
                "等级头衔": f"{lvl['icon']} Lv.{lvl['level']} {lvl['title']}",
                "XP": ms["xp"],
                "主题代币": f"{ms['coins']} {tm['currency_icon']}",
                "基地星级": "⭐" * stars,
                "连续打卡": f"{ms['streak']} 天",
                "待复习错题": ms["pending_mistakes"],
            }
        )
    st.dataframe(overview_rows, use_container_width=True, hide_index=True)

    st.divider()
    member_map = {m["id"]: f"{m['avatar']} {m['username']}" for m in members}
    selected_child_id = st.selectbox(
        "选择要查看详细诊断的孩子",
        options=[m["id"] for m in members],
        format_func=lambda cid: member_map[cid],
    )
    c_stats = get_stats(selected_child_id)
    progress_map = get_topic_progress(selected_child_id)
    total_attempts = sum(v["attempts"] for v in progress_map.values())
    total_correct = sum(v["correct"] for v in progress_map.values())
    overall_acc = round((total_correct / total_attempts) * 100, 1) if total_attempts > 0 else 0.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("累计答对 / 总题数", f"{total_correct} / {total_attempts}")
    m2.metric("综合正确率", f"{overall_acc}%")
    m3.metric("待复习错题", c_stats["pending_mistakes"])
    m4.metric("最高连击 / Blitz", f"x{c_stats['best_combo']} / {c_stats['blitz_best']}")

    dom_names, dom_scores = [], []
    for d_key, d_meta in DOMAINS.items():
        d_topics = [k for k, v in TOPICS.items() if v["domain"] == d_key]
        d_corr = sum(progress_map.get(k, {"correct": 0})["correct"] for k in d_topics)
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
        title=f"{c_stats['avatar']} {c_stats['username']} — iParcours 6e (2025) 四大模块掌握度 (%)",
        height=240,
        margin=dict(t=40, b=20, l=10, r=20),
        xaxis=dict(range=[0, 105], title="完成度 (%)"),
    )
    st.plotly_chart(fig, use_container_width=True)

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
# Tab 2: 家庭 SOS 收件箱
# ==========================================
with tab_sos:
    st.caption("孩子点击「🆘 Demander de l'aide」发来的题目会汇总在此，附带答案与教材解法，方便您一起讲题。")
    if not open_reqs:
        st.success("🎉 目前没有待处理的求助！小岛风平浪静。")
    else:
        for req in open_reqs:
            with st.container(border=True):
                t_title = TOPICS.get(req["topic"], {}).get("FR", req["topic"])
                who = f"{req.get('student_avatar', '🦊')} {req.get('student_name', 'Enfant')}"
                st.markdown(f"#### 🆘 {who} · [{t_title}] — *{req['created_at']}*")
                st.warning(f"🗣️ **卡壳原因**：{req['student_note']}")
                st.markdown(f"**原题**：{req['prompt']}")
                st.latex(req["latex_expr"])
                st.info(
                    f"🔑 **参考答案**：`{req['correct_answer']}`\n\n"
                    f"📖 **教材方法解析**：{req['explanation']}"
                )
                reply_txt = st.text_input(
                    "💌 给孩子的鼓励留言",
                    value="Bravo d'avoir posé la question ! On a bien compris ensemble 💪",
                    key=f"reply_{req['id']}",
                )
                if st.button("✅ 已讲通并发放提问奖励 (+15 XP & +8 🔔)", key=f"res_btn_{req['id']}", type="primary"):
                    resolve_help_request(req["id"], reply_txt, bonus_xp=15)
                    st.toast("🎉 已解决，孩子在首页会收到通知与铃钱奖励！")
                    st.rerun()

    with st.expander("📂 查看已解决的历史求助"):
        done_reqs = get_help_requests(status="resolved", family_id=fam_id)
        if not done_reqs:
            st.caption("暂无历史记录。")
        for r in done_reqs:
            who = f"{r.get('student_avatar', '')} {r.get('student_name', '')}"
            st.markdown(f"- ✅ **{who}** ({r['created_at']}) · {r['prompt']} → `{r['correct_answer']}`")

# ==========================================
# Tab 3: 发布任务与表扬奖励
# ==========================================
with tab_missions:
    col_create, col_praise = st.columns([2, 1])

    with col_create:
        with st.container(border=True):
            st.subheader("🎯 发布家庭数学任务")
            with st.form("new_mission_form", clear_on_submit=True):
                target_opts = [0] + [m["id"] for m in members]
                target_names = {0: "🏡 全家所有孩子"}
                for m in members:
                    target_names[m["id"]] = f"{m['avatar']} {m['username']}"
                m_student = st.selectbox("指派对象", options=target_opts, format_func=lambda x: target_names[x])
                m_title = st.text_input("任务名称", placeholder="例如：Sommatif N1-N2 考前冲刺 / 赢取樱花树铃钱")
                m_topic = st.selectbox(
                    "指定章节",
                    options=["all"] + list(TOPICS.keys()),
                    format_func=lambda k: "📚 任意章节均可" if k == "all" else TOPICS[k]["FR"],
                )
                c_a, c_b = st.columns(2)
                m_target = c_a.number_input("目标答对题数", min_value=2, max_value=50, value=6, step=1)
                m_xp = c_b.number_input("XP 奖励（外加 +15 🔔）", min_value=20, max_value=200, value=50, step=10)
                m_note = st.text_input("🎁 家庭实物/特权奖励约定（选填）", placeholder="例如：周日自选甜点 🍰")
                sub_m = st.form_submit_button("🚀 发布任务", type="primary", use_container_width=True)

            if sub_m:
                if not m_title.strip():
                    st.warning("请填写任务名称！")
                else:
                    create_parent_mission(m_title, m_topic, int(m_target), int(m_xp), m_note, family_id=fam_id, student_id=m_student)
                    st.success("✅ 任务已发布到孩子的 NookPhone 任务栏！")
                    st.rerun()

    with col_praise:
        with st.container(border=True):
            st.subheader("🌟 表扬加分")
            st.caption("呼应学校老师的 **Note de valorisation**（笔记整洁、主动订正），随时发放惊喜奖励！")
            praise_sid = st.selectbox(
                "奖励给",
                options=[m["id"] for m in members],
                format_func=lambda cid: f"{next(x['avatar'] for x in members if x['id']==cid)} {next(x['username'] for x in members if x['id']==cid)}",
                key="praise_target",
            )
            if st.button("🏅 发放表扬奖 (+25 XP & +15 🔔)", use_container_width=True):
                add_xp(25, coins=15, student_id=praise_sid)
                st.balloons()
                st.toast("🎉 已发放 +25 XP 与 +15 枚铃钱！")
                st.rerun()

    st.subheader("📋 当前家庭任务列表")
    all_missions = get_parent_missions(include_claimed=True, family_id=fam_id)
    if not all_missions:
        st.caption("暂未发布任务。")
    for m in all_missions:
        with st.container(border=True):
            mc1, mc2 = st.columns([4, 1])
            status_badge = "🏆 已领取奖励" if m["claimed"] else ("✅ 已达标（待孩子领奖）" if m["completed"] else "⏳ 进行中")
            t_str = "任意章节" if m["topic"] == "all" else TOPICS.get(m["topic"], {}).get("code", m["topic"])
            who_str = "全家" if m["student_id"] == 0 else f"{m.get('target_avatar', '')}{m.get('target_name', '')}"
            mc1.markdown(
                f"**{m['title']}** `[{t_str} · {who_str}]` — {status_badge}  \n"
                f"进度：`{m['current_count']} / {m['target_count']}` · 奖励：`+{m['reward_xp']} XP & +15 🔔` {('· 🎁 ' + m['reward_note']) if m['reward_note'] else ''}"
            )
            if mc2.button("🗑️ 删除", key=f"del_m_{m['id']}", use_container_width=True):
                delete_parent_mission(m["id"])
                st.rerun()

# ==========================================
# Tab 4: 家庭与多成员管理
# ==========================================
with tab_family:
    col_f1, col_f2 = st.columns(2)

    with col_f1:
        with st.container(border=True):
            st.subheader("🏝️ 当前家庭与小岛设置")
            with st.form("fam_edit_form"):
                new_fam_name = st.text_input("家庭名称", value=fam["family_name"], max_chars=30)
                new_isl_name = st.text_input("小岛名称", value=fam["island_name"], max_chars=30)
                new_pin = st.text_input("家长 PIN 码", value=fam["parent_pin"], max_chars=8)
                if st.form_submit_button("💾 保存家庭信息", type="primary", use_container_width=True):
                    update_family(fam_id, new_fam_name, new_isl_name)
                    update_parent_pin(new_pin, family_id=fam_id)
                    st.success("✅ 家庭信息与密码已更新！")
                    st.rerun()

        with st.container(border=True):
            st.subheader("➕ 添加孩子档案（兄弟姐妹各自独立进度与小岛）")
            with st.form("add_child_form", clear_on_submit=True):
                c_name = st.text_input("孩子昵称", placeholder="例如：Léo / Mia")
                c_av = st.selectbox("选择小动物头像", options=AVATARS, index=2)
                if st.form_submit_button("🌱 创建孩子小岛账号", type="primary", use_container_width=True):
                    if not c_name.strip():
                        st.warning("请输入孩子昵称！")
                    else:
                        add_student(fam_id, c_name, c_av)
                        st.success(f"✅ 已创建 {c_av} {c_name}！孩子下次从登录大厅点击头像登录时，会亲自挑选冒险主题与角色。")
                        st.rerun()

    with col_f2:
        with st.container(border=True):
            st.subheader("👶 管理当前家庭的孩子")
            for m in members:
                ms = get_stats(m["id"])
                status_txt = "✅ 已完成首次建角" if ms["onboarded"] else "✨ 待首次登录选主题"
                r1, r2 = st.columns([3, 1])
                r1.markdown(f"### {ms['avatar']} {ms['username']}")
                r1.caption(f"⚡ {ms['xp']} XP · {status_txt} · {'🔒 已设登录码' if ms['child_pin'] else '🔓 1键直登'}")
                if len(members) > 1:
                    if r2.button("🗑️ 移除", key=f"rm_stu_{m['id']}", use_container_width=True):
                        delete_student(m["id"], fam_id)
                        if st.session_state.get("active_student_id") == m["id"]:
                            remaining = get_students_in_family(fam_id)
                            st.session_state.active_student_id = remaining[0]["id"]
                        st.rerun()
                else:
                    r2.caption("唯一成员")

                with st.expander(f"⚙️ {ms['username']} 登录码 / 重选引导"):
                    cp_in = st.text_input("孩子登录 PIN（留空则免密 1 键登录）", value=ms["child_pin"], max_chars=8, key=f"cpin_edit_{m['id']}")
                    b_col1, b_col2 = st.columns(2)
                    if b_col1.button("💾 保存登录码", key=f"save_cpin_{m['id']}", use_container_width=True):
                        update_student_pin(m["id"], cp_in)
                        st.success("✅ 已保存！")
                        st.rerun()
                    if b_col2.button("🔄 重置首次建角引导", key=f"rst_onb_{m['id']}", use_container_width=True):
                        reset_student_onboarding(m["id"])
                        st.toast("✨ 下次该孩子登录时将重新进入人物与主题创建向导！")
                        st.rerun()

        with st.container(border=True):
            st.subheader("🏡 新建另一个家庭（多家庭隔离）")
            with st.form("new_family_form", clear_on_submit=True):
                nf_name = st.text_input("新家庭名称", placeholder="例如：Famille Martin")
                nf_isl = st.text_input("新家庭小岛名称", placeholder="例如：Île Étoile")
                nf_pin = st.text_input("家长 PIN", value="0000", max_chars=8)
                nf_child = st.text_input("首位孩子昵称", placeholder="例如：Lucas")
                nf_av = st.selectbox("头像", options=AVATARS, index=1, key="nf_av")
                if st.form_submit_button("✨ 创建新家庭", use_container_width=True):
                    if not nf_name.strip() or not nf_child.strip():
                        st.warning("请填写家庭名称和首位孩子昵称！")
                    else:
                        new_fid, new_sid = create_family(nf_name, nf_isl, nf_pin, nf_child, nf_av)
                        st.session_state.active_family_id = new_fid
                        st.session_state.active_student_id = new_sid
                        st.session_state.parent_unlocked = False
                        st.success(f"✅ 已创建并切换到 {nf_name}！")
                        st.rerun()

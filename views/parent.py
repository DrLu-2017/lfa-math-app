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
    update_screen_controls,
    get_recent_activity,
    get_weekly_activity,
    export_student_activity_csv,
)
from gamification import AVATARS, get_level_info, topic_mastery, compute_island_stars
from themes import get_theme_meta

fam_id = st.session_state.get("active_family_id", 1)
fam = get_family(fam_id)
members = get_students_in_family(fam_id)

if "parent_unlocked" not in st.session_state:
    st.session_state.parent_unlocked = False

# ==========================================
# 1. 家庭 PIN 码门禁
# ==========================================
if not st.session_state.parent_unlocked:
    st.markdown(
        f"""
        <div class="lfa-hero">
            <span class="lfa-pill lfa-pill-amber">🔒 ACCÈS PROTÉGÉ</span>
            <h2>🛡️ Console Parentale Sécurisée · {fam['family_name']}</h2>
            <p>Gesicherte Eltern-Konsole · Contrôle d'accès & suivi pédagogique</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("🔐 Code PIN Parent")
        if fam["parent_pin"] == "0000":
            st.info("💡 首次使用默认密码为 **`0000`**（登录后可在「👨‍👩‍👧 家庭与成员管理」修改）。")
        pin_input = st.text_input("PIN", type="password", max_chars=8, placeholder="0000")
        if st.button("🔓 Déverrouiller / 进入家长控制台", type="primary"):
            if pin_input == fam["parent_pin"]:
                st.session_state.parent_unlocked = True
                st.rerun()
            else:
                st.error("❌ Code PIN incorrect.")
    st.stop()

# 初始化当前选中的孩子 ID
member_ids = [m["id"] for m in members]
if "parent_selected_child_id" not in st.session_state or st.session_state.parent_selected_child_id not in member_ids:
    st.session_state.parent_selected_child_id = member_ids[0]

sel_cid = st.session_state.parent_selected_child_id
c_stats = get_stats(sel_cid)
c_theme = get_theme_meta(c_stats.get("theme", "nook"))
c_lvl = get_level_info(c_stats["xp"], "FR", c_stats.get("theme", "nook"))
progress_map = get_topic_progress(sel_cid)

# ==========================================
# 2. Stitch 顶部安全栏 + 孩子快速切换胶囊
# ==========================================
st.markdown(
    f"""
    <div class="lfa-mission-bar" style="border-radius:20px;padding:0.85rem 1.25rem;">
        <div>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                <span style="font-size:1.2rem;font-weight:800;color:#1E293B;">🛡️ Console Parentale Sécurisée</span>
                <span class="lfa-pill lfa-pill-mint">🔒 PIN Actif</span>
                <span class="lfa-pill lfa-pill-sky">🏡 {fam['family_name']}</span>
            </div>
            <div style="font-size:0.82rem;color:#64748B;margin-top:2px;">
                Gesicherte Eltern-Konsole · Contrôle d'accès, temps d'écran & suivi pédagogique
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# 孩子切换胶囊栏 + 退出按钮
pill_cols = st.columns([1] * len(members) + [1.2])
for idx, m in enumerate(members):
    is_cur = m["id"] == sel_cid
    with pill_cols[idx]:
        if st.button(
            f"{m['avatar']} {m['username']}",
            key=f"parent_pick_{m['id']}",
            type="primary" if is_cur else "secondary",
            use_container_width=True,
        ):
            st.session_state.parent_selected_child_id = m["id"]
            st.rerun()
with pill_cols[-1]:
    if st.button("🔒 Verrouiller / 退出", use_container_width=True):
        st.session_state.parent_unlocked = False
        st.session_state.auth_role = None
        st.rerun()

open_reqs = get_help_requests(status="open", family_id=fam_id)

tab_dash, tab_sos, tab_missions, tab_family = st.tabs(
    [
        "📊 Tableau de bord & Temps d'écran",
        f"🆘 Boîte SOS ({len(open_reqs)})",
        "🎯 Missions & Récompenses",
        "👨‍👩‍👧 Gestion Famille",
    ]
)

# ==========================================
# Tab 1: Stitch Screen 4 家长学情分析与屏幕时间控制台
# ==========================================
with tab_dash:
    weekly_data = get_weekly_activity(sel_cid)
    weekly_mins = sum(d["minutes"] for d in weekly_data)
    weekly_sessions = sum(d["count"] for d in weekly_data)
    hrs, mins = divmod(weekly_mins, 60)
    time_str = f"{hrs}h {mins:02d}m" if hrs > 0 else f"{mins} min"

    total_attempts = sum(v["attempts"] for v in progress_map.values())
    total_correct = sum(v["correct"] for v in progress_map.values())
    acc_pct = round((total_correct / total_attempts) * 100) if total_attempts > 0 else 0

    # --- 1) 4 张顶部 KPI 卡片 ---
    k1, k2, k3, k4 = st.columns(4)
    kpi_items = [
        (k1, "⏱️", "Temps hebdo / Lernzeit", time_str, f"{weekly_sessions} activités cette sem.", "#D1FAE5", "#065F46"),
        (k2, "🎯", "Taux Réussite / Quote", f"{acc_pct}%", "Niveau solide" if acc_pct >= 75 else "En progression", "#FEF3C7", "#92400E"),
        (k3, "✅", "Exercices résolus", f"{total_correct}", f"sur {total_attempts} tentatives", "#D1FAE5", "#065F46"),
        (k4, c_theme["currency_icon"], "Récompenses", f"{c_stats['coins']} {c_theme['currency_icon']}", f"⚡ {c_stats['xp']} XP · Niv. {c_lvl['level']}", "#FDF0E6", "#9A3412"),
    ]
    for col, icon, label, val, sub, bg, fg in kpi_items:
        with col:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
                        <span style="font-size:0.8rem;color:#64748B;font-weight:700;">{label}</span>
                        <span style="background:{bg};color:{fg};padding:2px 8px;border-radius:999px;font-size:0.85rem;">{icon}</span>
                    </div>
                    <div style="font-size:1.75rem;font-weight:800;color:#1E293B;line-height:1.15;">{val}</div>
                    <div style="font-size:0.78rem;color:{fg};font-weight:600;margin-top:4px;">{sub}</div>
                    """,
                    unsafe_allow_html=True,
                )

    st.write("")

    # --- 2) 主体双栏：左侧屏幕时间管控 + 7天图 / 右侧 4 大领域进度 + 强弱项 ---
    left_col, right_col = st.columns([1, 1.45])

    with left_col:
        with st.container(border=True):
            status_pill = (
                "<span class='lfa-pill lfa-pill-amber'>⏸️ En Pause</span>"
                if c_stats["island_paused"]
                else "<span class='lfa-pill lfa-pill-mint'>Actif aujourd'hui</span>"
            )
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                    <div>
                        <div style="font-size:1.08rem;font-weight:800;color:#1E293B;">⏱️ Temps d'écran Quotidien</div>
                        <div style="font-size:0.78rem;color:#64748B;">Tägliche Bildschirmzeit & Pausenregelung</div>
                    </div>
                    {status_pill}
                </div>
                """,
                unsafe_allow_html=True,
            )

            cur_limit = c_stats["screen_limit_min"]
            math_part = round(cur_limit * 0.7)
            fun_part = cur_limit - math_part
            st.markdown(
                f"""
                <div style="background:#FAF3EB;border-radius:16px;padding:0.85rem 1rem;margin-bottom:0.65rem;text-align:center;">
                    <div style="font-size:1.85rem;font-weight:800;color:#1E293B;">{cur_limit} <span style="font-size:0.95rem;font-weight:600;color:#64748B;">min / jour</span></div>
                    <div style="font-size:0.76rem;color:#64748B;margin-bottom:8px;">Temps total alloué (Maths + Récréation)</div>
                    <div style="display:flex;height:9px;border-radius:999px;overflow:hidden;background:#E5D9C8;">
                        <div style="width:70%;background:#135D3E;"></div>
                        <div style="width:30%;background:#F59E0B;"></div>
                    </div>
                    <div style="display:flex;justify-content:space-between;font-size:0.74rem;font-weight:700;margin-top:5px;color:#475569;">
                        <span>🟢 {math_part} min Entraînement</span>
                        <span>🟡 +{fun_part} min Récréation</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            new_limit = st.slider(
                "Limite quotidienne (min)",
                min_value=15,
                max_value=90,
                value=cur_limit,
                step=5,
                key=f"sl_limit_{sel_cid}",
                label_visibility="collapsed",
            )
            if new_limit != cur_limit:
                update_screen_controls(sel_cid, screen_limit_min=new_limit, screen_mode="custom")
                st.rerun()

            p1, p2, p3 = st.columns(3)
            if p1.button("🏖️ Week-end (50m)", key=f"pre_wk_{sel_cid}", use_container_width=True):
                update_screen_controls(sel_cid, screen_limit_min=50, screen_mode="weekend")
                st.rerun()
            if p2.button("📚 Examen (45m)", key=f"pre_ex_{sel_cid}", use_container_width=True):
                update_screen_controls(sel_cid, screen_limit_min=45, screen_mode="exam")
                st.rerun()
            if p3.button("🌟 Standard (35m)", key=f"pre_st_{sel_cid}", use_container_width=True):
                update_screen_controls(sel_cid, screen_limit_min=35, screen_mode="standard")
                st.rerun()

            st.write("")
            # 一键暂停岛屿按钮
            pause_col1, pause_col2 = st.columns([1.4, 1])
            pause_col1.markdown("**⏸️ Mettre en pause l'Île**\n<span style='font-size:0.78rem;color:#64748B;'>Bloque immédiatement l'accès enfant</span>", unsafe_allow_html=True)
            if pause_col2.button(
                "⏸️ En Pause (Débloquer)" if c_stats["island_paused"] else "🔓 Île Débloquée",
                key=f"btn_pause_{sel_cid}",
                type="secondary" if c_stats["island_paused"] else "primary",
                use_container_width=True,
            ):
                update_screen_controls(sel_cid, island_paused=not c_stats["island_paused"])
                st.rerun()

            inc_val = st.toggle(
                "🎁 Moteur de Récompense (Incentive) : bonus quand objectif atteint",
                value=c_stats["incentive_mode"],
                key=f"tg_inc_{sel_cid}",
            )
            if inc_val != c_stats["incentive_mode"]:
                update_screen_controls(sel_cid, incentive_mode=inc_val)
                st.rerun()

            curf_val = st.toggle(
                f"🌙 Couvre-feu Numérique (Nachtruhe dès {c_stats['curfew_hour']})",
                value=c_stats["curfew_enabled"],
                key=f"tg_curf_{sel_cid}",
            )
            if curf_val != c_stats["curfew_enabled"]:
                update_screen_controls(sel_cid, curfew_enabled=curf_val)
                st.rerun()

            if c_stats["curfew_enabled"]:
                curf_opts = ["19:30", "20:00", "20:30", "21:00", "21:30"]
                idx_c = curf_opts.index(c_stats["curfew_hour"]) if c_stats["curfew_hour"] in curf_opts else 2
                new_h = st.selectbox("Heure du couvre-feu", options=curf_opts, index=idx_c, key=f"sel_curf_{sel_cid}")
                if new_h != c_stats["curfew_hour"]:
                    update_screen_controls(sel_cid, curfew_hour=new_h)
                    st.rerun()

        # 7天学习历史柱状图
        with st.container(border=True):
            avg_min = round(weekly_mins / 7, 1)
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong style="color:#1E293B;">📊 Historique 7 Derniers Jours</strong>
                    <span style="font-size:0.8rem;color:#64748B;">Moyenne : {avg_min} min/j</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            bar_colors = ["#6EE7B7", "#6EE7B7", "#10B981", "#6EE7B7", "#6EE7B7", "#FDBA74", "#6EE7B7"]
            fig_w = go.Figure(
                go.Bar(
                    x=[f"{d['label']} ({d['date'][-2:]})" for d in weekly_data],
                    y=[d["minutes"] for d in weekly_data],
                    marker=dict(color=bar_colors, cornerradius=6),
                    text=[f"{d['minutes']}m" if d["minutes"] > 0 else "" for d in weekly_data],
                    textposition="outside",
                )
            )
            fig_w.update_layout(
                height=175,
                margin=dict(t=20, b=20, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(visible=False, range=[0, max(25, max((d["minutes"] for d in weekly_data), default=10) + 10)]),
                xaxis=dict(showgrid=False),
            )
            st.plotly_chart(fig_w, use_container_width=True)

    with right_col:
        with st.container(border=True):
            st.markdown(
                """
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;">
                    <div>
                        <span style="font-size:1.12rem;font-weight:800;color:#1E293B;">📚 Progression du Programme 6e</span>
                        <span class="lfa-pill lfa-pill-mint">iParcours 2025</span>
                        <div style="font-size:0.78rem;color:#64748B;">Mathematik-Fortschritt 6. Klasse · 4 domaines évalués</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            for d_key, d_meta in DOMAINS.items():
                d_topics = [k for k, v in TOPICS.items() if v["domain"] == d_key]
                d_corr = sum(progress_map.get(k, {"correct": 0})["correct"] for k in d_topics)
                d_att = sum(progress_map.get(k, {"attempts": 0})["attempts"] for k in d_topics)
                pct = min(100, round((d_corr / (len(d_topics) * 8)) * 100))
                d_acc = round((d_corr / d_att) * 100) if d_att > 0 else 0
                status_txt = (
                    "⭐ Maîtrise Exceptionnelle" if pct >= 85
                    else ("Acquis robuste" if pct >= 55 else ("En bonne voie" if d_att > 0 else "À découvrir"))
                )
                bar_col = "#135D3E" if pct >= 60 else "#F59E0B"
                st.markdown(
                    f"""
                    <div style="background:#FAF3EB;border-radius:16px;padding:0.75rem 1rem;margin-bottom:0.65rem;border:1px solid #EFE4D6;">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                            <div>
                                <div style="font-weight:800;color:#1E293B;font-size:0.95rem;">{d_meta['badge']} {d_meta['FR']}</div>
                                <div style="font-size:0.75rem;color:#64748B;">{d_meta['DE']} · {d_corr}/{d_att} réussis ({d_acc}%)</div>
                            </div>
                            <div style="text-align:right;">
                                <div style="font-weight:800;color:#1E293B;font-size:1.05rem;">{pct}%</div>
                                <div style="font-size:0.72rem;color:#135D3E;font-weight:700;">{status_txt}</div>
                            </div>
                        </div>
                        <div style="background:#E5D9C8;height:8px;border-radius:999px;overflow:hidden;">
                            <div style="width:{max(4, pct)}%;height:100%;background:{bar_col};border-radius:999px;"></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # 强项 & 待巩固建议胶囊
            strengths = []
            needs_review = []
            for t_key, t_meta in TOPICS.items():
                p = progress_map.get(t_key, {"correct": 0, "attempts": 0})
                if p["attempts"] >= 2 and (p["correct"] / p["attempts"]) >= 0.75:
                    strengths.append(f"{t_meta['code']} · {t_meta['FR'].split('.')[1].strip()[:22]}")
                elif p["attempts"] == 0 or (p["correct"] / max(1, p["attempts"])) < 0.65:
                    needs_review.append(f"{t_meta['code']} · {t_meta['FR'].split('.')[1].strip()[:22]}")

            sw1, sw2 = st.columns(2)
            with sw1:
                st.markdown("**🟢 Points Forts / Stärken**")
                if not strengths:
                    st.caption("Apparaîtront dès 2+ exercices réussis.")
                else:
                    pills = "".join(f"<span class='lfa-pill lfa-pill-mint' style='margin-bottom:4px;'>⚡ {s}</span>" for s in strengths[:4])
                    st.markdown(pills, unsafe_allow_html=True)
            with sw2:
                st.markdown("**🟡 Conseils de révision / Förderbedarf**")
                if not needs_review:
                    st.caption("Aucun point bloquant détecté !")
                else:
                    pills = "".join(f"<span class='lfa-pill lfa-pill-amber' style='margin-bottom:4px;'>📖 {r}</span>" for r in needs_review[:4])
                    st.markdown(pills, unsafe_allow_html=True)

        with st.expander("📋 Tableau détaillé des 12 chapitres"):
            rows_table = []
            for t_key, t_meta in TOPICS.items():
                p = progress_map.get(t_key, {"correct": 0, "attempts": 0})
                att, cor = p["attempts"], p["correct"]
                acc = f"{round((cor / att) * 100)}%" if att > 0 else "—"
                rows_table.append(
                    {
                        "Chapitre": t_meta["FR"],
                        "Rang": topic_mastery(cor, "FR"),
                        "Réussis": f"{cor} / {att}",
                        "Précision": acc,
                    }
                )
            st.dataframe(rows_table, use_container_width=True, hide_index=True)

    st.write("")

    # --- 3) 底部双栏：最近活动日志 + CSV 导出 / 快速创建家庭挑战 ---
    b1, b2 = st.columns([1.35, 1])

    with b1:
        with st.container(border=True):
            st.markdown("#### 🕒 Journal d'Activité Récente <span style='font-size:0.82rem;color:#64748B;font-weight:500;'>/ Lern-Tagebuch</span>", unsafe_allow_html=True)
            logs = get_recent_activity(sel_cid, limit=5)
            if not logs:
                st.caption("Aucune activité enregistrée pour le moment. Les exercices et défis s'afficheront ici automatiquement !")
            else:
                for lg in logs:
                    t_label = TOPICS.get(lg["topic"], {}).get("code", lg["topic"] or "6e")
                    st.markdown(
                        f"""
                        <div style="background:#FAF6EE;border-radius:14px;padding:0.6rem 0.85rem;margin-bottom:0.45rem;border:1px solid #EFE4D6;">
                            <div style="display:flex;justify-content:space-between;font-size:0.85rem;">
                                <strong>{lg['title']} <span class="lfa-pill lfa-pill-mint">{t_label}</span></strong>
                                <span style="color:#64748B;font-size:0.76rem;">{lg['created_at']}</span>
                            </div>
                            <div style="font-size:0.78rem;color:#475569;margin-top:2px;">{lg['detail']} · ⏱️ {lg['minutes']} min</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            csv_data = export_student_activity_csv(sel_cid)
            st.download_button(
                "📥 Télécharger l'historique complet (CSV)",
                data=csv_data,
                file_name=f"lfa_math_{c_stats['username']}.csv",
                mime="text/csv",
                use_container_width=True,
            )

    with b2:
        with st.container(border=True):
            st.markdown(f"#### 🎯 Créer un Défi pour {c_stats['avatar']} {c_stats['username']}")
            with st.form("quick_parent_challenge", clear_on_submit=True):
                q_title = st.text_input("Objectif Mathématique", placeholder="ex: Maîtriser 6 exercices sur les fractions")
                q_topic = st.selectbox(
                    "Chapitre ciblé",
                    options=["all"] + list(TOPICS.keys()),
                    format_func=lambda k: "📚 Tous chapitres" if k == "all" else TOPICS[k]["FR"],
                )
                qc1, qc2 = st.columns(2)
                q_target = qc1.number_input("Objectif (réussites)", min_value=2, max_value=30, value=5)
                q_xp = qc2.number_input("XP Bonus", min_value=20, max_value=200, value=50, step=10)
                q_rew = st.text_input("Récompense monde réel", placeholder="ex: 30 min Nintendo Switch / Dessert 🍰")
                if st.form_submit_button(f"🚀 Publier sur la base de {c_stats['username']}", type="primary", use_container_width=True):
                    if q_title.strip():
                        create_parent_mission(q_title, q_topic, int(q_target), int(q_xp), q_rew, family_id=fam_id, student_id=sel_cid)
                        st.toast("✅ Défi publié !")
                        st.rerun()
                    else:
                        st.warning("Indiquez un objectif !")

    st.markdown(
        """
        <div style="background:#ECFDF5;border:1px solid #A7F3D0;border-radius:16px;padding:0.75rem 1.1rem;margin-top:0.8rem;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
            <span style="font-size:0.84rem;color:#065F46;">🛡️ <strong>Environnement Éducatif Conforme & Zéro Publicité</strong> · Programme iParcours 6e (2025) · Données locales SQLite</span>
            <span><span class="lfa-pill lfa-pill-mint">🔒 Données Locales</span><span class="lfa-pill lfa-pill-mint">🌱 100% Sans Pub</span></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ==========================================
# Tab 2: 家庭 SOS 收件箱
# ==========================================
with tab_sos:
    st.caption("孩子点击「🆘 Demander aux parents」发来的题目会汇总在此，附带答案与教材解法，方便您一起讲题。")
    if not open_reqs:
        st.success("🎉 目前没有待处理的求助！")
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
                if st.button("✅ 已讲通并发放提问奖励 (+15 XP & +8 🪙)", key=f"res_btn_{req['id']}", type="primary"):
                    resolve_help_request(req["id"], reply_txt, bonus_xp=15)
                    st.toast("🎉 已解决！")
                    st.rerun()

    with st.expander("📂 查看已解决的历史求助"):
        done_reqs = get_help_requests(status="resolved", family_id=fam_id)
        if not done_reqs:
            st.caption("暂无历史记录。")
        for r in done_reqs:
            who = f"{r.get('student_avatar', '')} {r.get('student_name', '')}"
            st.markdown(f"- ✅ **{who}** ({r['created_at']}) · {r['prompt']} → `{r['correct_answer']}`")

# ==========================================
# Tab 3: 任务列表与表扬奖励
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
                m_title = st.text_input("任务名称", placeholder="例如：Sommatif N1-N2 考前冲刺")
                m_topic = st.selectbox(
                    "指定章节",
                    options=["all"] + list(TOPICS.keys()),
                    format_func=lambda k: "📚 任意章节均可" if k == "all" else TOPICS[k]["FR"],
                )
                c_a, c_b = st.columns(2)
                m_target = c_a.number_input("目标答对题数", min_value=2, max_value=50, value=6, step=1)
                m_xp = c_b.number_input("XP 奖励（外加 +15 代币）", min_value=20, max_value=200, value=50, step=10)
                m_note = st.text_input("🎁 家庭实物/特权奖励约定（选填）", placeholder="例如：周日自选甜点 🍰")
                sub_m = st.form_submit_button("🚀 发布任务", type="primary", use_container_width=True)

            if sub_m:
                if not m_title.strip():
                    st.warning("请填写任务名称！")
                else:
                    create_parent_mission(m_title, m_topic, int(m_target), int(m_xp), m_note, family_id=fam_id, student_id=m_student)
                    st.success("✅ 任务已发布！")
                    st.rerun()

    with col_praise:
        with st.container(border=True):
            st.subheader("🌟 表扬加分")
            st.caption("呼应学校老师的 **Note de valorisation**，随时发放惊喜奖励！")
            praise_sid = st.selectbox(
                "奖励给",
                options=[m["id"] for m in members],
                format_func=lambda cid: f"{next(x['avatar'] for x in members if x['id']==cid)} {next(x['username'] for x in members if x['id']==cid)}",
                key="praise_target",
            )
            if st.button("🏅 发放表扬奖 (+25 XP & +15 代币)", use_container_width=True):
                add_xp(25, coins=15, student_id=praise_sid)
                st.balloons()
                st.toast("🎉 已发放奖励！")
                st.rerun()

    st.subheader("📋 当前家庭任务列表")
    all_missions = get_parent_missions(include_claimed=True, family_id=fam_id)
    if not all_missions:
        st.caption("暂未发布任务。")
    for m in all_missions:
        with st.container(border=True):
            mc1, mc2 = st.columns([4, 1])
            status_badge = "🏆 已领取奖励" if m["claimed"] else ("✅ 已达标（待领奖）" if m["completed"] else "⏳ 进行中")
            t_str = "任意章节" if m["topic"] == "all" else TOPICS.get(m["topic"], {}).get("code", m["topic"])
            who_str = "全家" if m["student_id"] == 0 else f"{m.get('target_avatar', '')}{m.get('target_name', '')}"
            mc1.markdown(
                f"**{m['title']}** `[{t_str} · {who_str}]` — {status_badge}  \n"
                f"进度：`{m['current_count']} / {m['target_count']}` · 奖励：`+{m['reward_xp']} XP & +15` {('· 🎁 ' + m['reward_note']) if m['reward_note'] else ''}"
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
            st.subheader("🏝️ 当前家庭与世界设置")
            with st.form("fam_edit_form"):
                new_fam_name = st.text_input("家庭名称", value=fam["family_name"], max_chars=30)
                new_isl_name = st.text_input("世界名称", value=fam["island_name"], max_chars=30)
                new_pin = st.text_input("家长 PIN 码", value=fam["parent_pin"], max_chars=8)
                if st.form_submit_button("💾 保存家庭信息", type="primary", use_container_width=True):
                    update_family(fam_id, new_fam_name, new_isl_name)
                    update_parent_pin(new_pin, family_id=fam_id)
                    st.success("✅ 家庭信息与密码已更新！")
                    st.rerun()

        with st.container(border=True):
            st.subheader("➕ 添加孩子档案")
            with st.form("add_child_form", clear_on_submit=True):
                c_name = st.text_input("孩子昵称", placeholder="例如：Léo / Mia")
                c_av = st.selectbox("选择小动物头像", options=AVATARS, index=2)
                if st.form_submit_button("🌱 创建孩子账号", type="primary", use_container_width=True):
                    if not c_name.strip():
                        st.warning("请输入孩子昵称！")
                    else:
                        add_student(fam_id, c_name, c_av)
                        st.success(f"✅ 已创建 {c_av} {c_name}！首次登录时将进入角色与主题向导。")
                        st.rerun()

    with col_f2:
        with st.container(border=True):
            st.subheader("👶 管理当前家庭的孩子")
            for m in members:
                ms = get_stats(m["id"])
                status_txt = "✅ 已建角" if ms["onboarded"] else "✨ 待首次建角"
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
                        st.toast("✨ 下次登录将重新进入人物与主题创建向导！")
                        st.rerun()

        with st.container(border=True):
            st.subheader("🏡 新建另一个家庭")
            with st.form("new_family_form", clear_on_submit=True):
                nf_name = st.text_input("新家庭名称", placeholder="例如：Famille Martin")
                nf_isl = st.text_input("新家庭世界名称", placeholder="例如：Île Étoile")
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

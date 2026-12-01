import re
import streamlit as st
from curriculum import DOMAINS, TOPICS, FICHES_METHODES, generate_question, check_answer
from db import (
    add_xp,
    get_stats,
    log_mistake,
    record_topic_attempt,
    record_skill_attempt,
    get_topic_progress,
    update_best_combo,
    create_help_request,
)
from gamification import (
    TOPIC_ICONS,
    topic_stars,
    topic_mastery,
    generate_mcq_choices,
    get_progressive_hints,
    get_villager_greeting,
)
from themes import get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)
theme_key = stats.get("theme", "nook")
t_meta = get_theme_meta(theme_key)
cur_icon = t_meta["currency_icon"]

all_topic_keys = list(TOPICS.keys())
if "selected_topic" not in st.session_state or st.session_state.selected_topic not in TOPICS:
    st.session_state.selected_topic = all_topic_keys[0]
if "combo" not in st.session_state:
    st.session_state.combo = 0

topic_key = st.session_state.selected_topic
active_subskill = st.session_state.get("selected_subskill")
active_subskill_lbl = st.session_state.get("selected_subskill_label")
progress_map = get_topic_progress(sid)
cur_correct = progress_map.get(topic_key, {"correct": 0})["correct"]
dom_badge = DOMAINS[TOPICS[topic_key]["domain"]]["badge"]

# ==========================================
# 1. Stitch 顶部任务栏 (Mission Header Bar)
# ==========================================
combo_html = (
    f'<span class="lfa-combo-pill">🔥 COMBO x{st.session_state.combo} !</span>'
    if st.session_state.combo >= 2
    else '<span class="lfa-pill lfa-pill-amber">🎯 Entraînement actif</span>'
)
subskill_pill = (
    f'<span class="lfa-pill lfa-pill-amber">{active_subskill_lbl}</span>'
    if active_subskill and active_subskill_lbl
    else ""
)
st.markdown(
    f"""
    <div class="lfa-mission-bar">
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            <span class="lfa-pill lfa-pill-mint">{TOPIC_ICONS.get(topic_key, '📘')} {TOPICS[topic_key]['code']}</span>
            <strong style="font-size:1.05rem;color:#1E293B;">{TOPICS[topic_key][lang]}</strong>
            {subskill_pill}
            <span class="lfa-pill lfa-pill-sky">{topic_mastery(cur_correct, lang)}</span>
        </div>
        <div style="display:flex;align-items:center;gap:8px;">
            {combo_html}
            <span class="lfa-pill lfa-pill-mint">{'🇫🇷 FR' if is_fr else '🇩🇪 DE'}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# 章节切换折叠栏（默认收起，保持主答题区简洁；随时可点开换关）
with st.expander(
    "🗺️ " + (f"Changer de chapitre · Actuel : {TOPICS[topic_key][lang]}" if is_fr else f"Kapitel wechseln · Aktiv: {TOPICS[topic_key][lang]}"),
    expanded=False,
):
    dom_options = ["all"] + list(DOMAINS.keys())
    dom_filter = st.radio(
        "Domaine / Bereich",
        options=dom_options,
        format_func=lambda d: (
            ("📚 Tous (12)" if is_fr else "📚 Alle (12)")
            if d == "all"
            else f"{DOMAINS[d]['badge']} {DOMAINS[d][lang]}"
        ),
        horizontal=True,
    )
    visible_keys = [
        k for k in all_topic_keys
        if dom_filter == "all" or TOPICS[k]["domain"] == dom_filter
    ]
    cols = st.columns(3)
    for idx, key in enumerate(visible_keys):
        info = progress_map.get(key, {"correct": 0, "attempts": 0})
        stars_str, _ = topic_stars(info["correct"])
        rank_str = topic_mastery(info["correct"], lang)
        icon = TOPIC_ICONS.get(key, "📘")
        dbadge = DOMAINS[TOPICS[key]["domain"]]["badge"]
        is_selected = topic_key == key
        with cols[idx % 3]:
            with st.container(border=True):
                st.markdown(f"**{dbadge} {icon} {TOPICS[key][lang]}**")
                st.caption(f"{rank_str} · {stars_str} ({info['correct']} ✅)")
                st.progress(min(1.0, info["correct"] / 15))
                btn_label = ("✅ En cours" if is_fr else "✅ Aktiv") if is_selected else ("Choisir" if is_fr else "Wählen")
                if st.button(
                    btn_label,
                    key=f"pick_topic_{key}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True,
                ):
                    st.session_state.selected_topic = key
                    st.session_state.selected_subskill = None
                    st.session_state.selected_subskill_label = None
                    st.session_state.practice_feedback = None
                    st.session_state.practice_answered = False
                    st.session_state.hint_step = 0
                    st.rerun()

# 生成或读取当前题目
q_state_key = f"current_q_{sid}_{topic_key}_{active_subskill or 'all'}_{lang}"
if q_state_key not in st.session_state:
    st.session_state[q_state_key] = generate_question(topic_key, lang, subskill=active_subskill)
    st.session_state[f"choices_{q_state_key}"] = generate_mcq_choices(st.session_state[q_state_key]["answer"])
    st.session_state.practice_feedback = None
    st.session_state.practice_answered = False
    st.session_state.hint_step = 0

q = st.session_state[q_state_key]
choices = st.session_state.get(f"choices_{q_state_key}") or generate_mcq_choices(q["answer"])


def _handle_submission(user_ans: str):
    if st.session_state.get("practice_answered"):
        return
    ok, status = check_answer(user_ans, q["answer"])
    if status == "empty":
        st.warning("Entre une réponse d'abord !" if is_fr else "Gib zuerst eine Antwort ein!")
        return
    if status == "parse_error":
        st.error("Format non reconnu (ex: 3/4 ou 12,5)." if is_fr else "Format nicht erkannt (z.B. 3/4 oder 12,5).")
        return

    st.session_state.practice_answered = True
    record_topic_attempt(q["topic"], ok, student_id=sid)
    if q.get("subskill"):
        record_skill_attempt(q["subskill"], ok, student_id=sid)

    if ok:
        st.session_state.combo += 1
        update_best_combo(st.session_state.combo, student_id=sid)
        bonus = min(15, (st.session_state.combo - 1) * 3) if st.session_state.combo >= 2 else 0
        earned = 10 + bonus
        bell_earned = 3 if bonus == 0 else 5
        add_xp(earned, coins=bell_earned, student_id=sid)
        if st.session_state.combo in (3, 5, 10):
            st.balloons()
        combo_txt = f" (🔥 Combo x{st.session_state.combo}, +{bonus} bonus)" if bonus else ""
        st.session_state.practice_feedback = (
            "success",
            (f"🎉 Bravo ! +{earned} XP & +{bell_earned} {cur_icon}{combo_txt}\n\n{q['explanation']}"
             if is_fr
             else f"🎉 Super! +{earned} XP & +{bell_earned} {cur_icon}{combo_txt}\n\n{q['explanation']}"),
        )
    else:
        st.session_state.combo = 0
        log_mistake(q["topic"], q["lang"], q["prompt"], q["latex"], q["answer"], user_ans, q["explanation"], student_id=sid)
        st.session_state.practice_feedback = (
            "error",
            (f"❌ Pas tout à fait (ajouté au carnet d'erreurs).\n\n{q['explanation']}"
             if is_fr
             else f"❌ Leider falsch (im Fehlerheft gespeichert).\n\n{q['explanation']}"),
        )


def _render_visual_aid(q_data: dict):
    """根据当前题目类型在左侧渲染不剧透答案的交互可视化辅助图（Stitch Screen 3 左侧面板）"""
    t_k = q_data["topic"]
    ltx = q_data.get("latex", "")
    frac_match = re.search(r"\\frac\{(\d+)\}\{(\d+)\}", ltx)

    if t_k in ("n2_fractions", "n5_fractions_ops") and frac_match:
        import plotly.graph_objects as go
        num = int(frac_match.group(1))
        den = max(1, min(12, int(frac_match.group(2))))
        num = min(num, den)
        colors = ["#135D3E" if i < num else "#FDE68A" for i in range(den)]
        fig = go.Figure(
            data=[
                go.Pie(
                    values=[1] * den,
                    hole=0.48,
                    marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2.5)),
                    textinfo="none",
                    hoverinfo="skip",
                    sort=False,
                )
            ]
        )
        fig.update_layout(
            showlegend=False,
            height=220,
            margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor="rgba(0,0,0,0)",
            annotations=[dict(text=f"<b>{num}/{den}</b>", x=0.5, y=0.5, font_size=22, showarrow=False)],
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"🟢 {num} {'part(s) sur' if is_fr else 'Teil(e) von'} {den}")
    elif t_k == "g6_triangles":
        import plotly.graph_objects as go
        fig = go.Figure(
            go.Scatter(
                x=[0, 4, 1.5, 0],
                y=[0, 0, 2.8, 0],
                fill="toself",
                fillcolor="rgba(19, 93, 62, 0.14)",
                line=dict(color="#135D3E", width=3),
                mode="lines+markers+text",
                text=["A", "B", "C", ""],
                textposition=["bottom left", "bottom right", "top center", "bottom left"],
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig.update_layout(
            height=210,
            margin=dict(t=20, b=20, l=20, r=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(visible=False, scaleanchor="y", scaleratio=1),
            yaxis=dict(visible=False),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.info("📐 **A + B + C = 180°**")
    elif t_k == "m1_aires":
        import plotly.graph_objects as go
        fig = go.Figure(
            go.Scatter(
                x=[0, 5, 5, 0, 0],
                y=[0, 0, 3, 3, 0],
                fill="toself",
                fillcolor="rgba(245, 158, 11, 0.18)",
                line=dict(color="#D97706", width=3),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig.update_layout(
            height=200,
            margin=dict(t=15, b=15, l=15, r=15),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(visible=False, range=[-0.5, 5.5], scaleanchor="y", scaleratio=1),
            yaxis=dict(visible=False, range=[-0.5, 3.5]),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.info("📏 Périmètre = tour · Aire = surface")
    else:
        st.markdown(FICHES_METHODES[t_k][lang])


# ==========================================
# 2. Stitch 双栏主答题工作区 (左辅助图 + 右题卡 & A/B/C/D)
# ==========================================
col_vis, col_q = st.columns([1, 1.35])

with col_vis:
    with st.container(border=True):
        st.markdown(
            f'<span class="lfa-pill lfa-pill-mint">{"Manipulable Visuel / Schaubild" if is_fr else "Schaubild & Regel"}</span>',
            unsafe_allow_html=True,
        )
        _render_visual_aid(q)

    speaker, quote = get_villager_greeting(stats["inventory"], lang, theme_key)
    st.markdown(
        f"""
        <div class="lfa-villager-bubble">
            <div style="font-size:0.84rem;color:#92400E;margin-bottom:2px;">💡 {'Conseil de' if is_fr else 'Tipp von'} {speaker}</div>
            « {quote} »
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_q:
    with st.container(border=True):
        q_head_l, q_head_r = st.columns([2.2, 1])
        with q_head_l:
            st.markdown(f"### {TOPIC_ICONS.get(topic_key, '📘')} {'Défi en cours' if is_fr else 'Aktuelle Aufgabe'}")
        with q_head_r:
            mode_label = st.radio(
                "Mode",
                options=["mcq", "input"],
                format_func=lambda m: "👆 A/B/C/D" if m == "mcq" else "⌨️ Saisie",
                horizontal=True,
                label_visibility="collapsed",
            )

        st.markdown(f"**{q['prompt']}**")
        st.latex(q["latex"])

    # 答题区（2x2 Stitch A/B/C/D 大选项卡 或 键盘输入）
    if mode_label == "mcq":
        letters = ["A", "B", "C", "D"]
        c1, c2 = st.columns(2)
        for idx, choice in enumerate(choices):
            target_col = c1 if idx % 2 == 0 else c2
            lbl_letter = letters[idx] if idx < len(letters) else str(idx + 1)
            with target_col:
                if st.button(
                    f"{lbl_letter}  ·  {choice}",
                    key=f"mcq_{q_state_key}_{idx}_{choice}",
                    disabled=st.session_state.get("practice_answered", False),
                    use_container_width=True,
                ):
                    _handle_submission(choice)
                    st.rerun()
    else:
        with st.form("practice_form", clear_on_submit=False):
            user_ans = st.text_input("Ta réponse / Deine Antwort", placeholder=q["placeholder"])
            submitted = st.form_submit_button("✅ Valider ma réponse / Prüfen", type="primary", use_container_width=True)
        if submitted:
            _handle_submission(user_ans)
            st.rerun()

    if st.session_state.get("practice_feedback"):
        kind, msg = st.session_state.practice_feedback
        if kind == "success":
            st.success(msg)
        else:
            st.error(msg)

    if st.button(
        "➡️ Question suivante / Nächste Aufgabe",
        type="primary" if st.session_state.get("practice_answered") else "secondary",
        use_container_width=True,
    ):
        st.session_state[q_state_key] = generate_question(topic_key, lang, subskill=active_subskill)
        st.session_state[f"choices_{q_state_key}"] = generate_mcq_choices(st.session_state[q_state_key]["answer"])
        st.session_state.practice_feedback = None
        st.session_state.practice_answered = False
        st.session_state.hint_step = 0
        st.rerun()

# ==========================================
# 3. 底部 Stitch 工具栏 (锦囊提示 + 双语词卡 + 求助家长)
# ==========================================
st.write("")
hint1, hint2 = get_progressive_hints(q, FICHES_METHODES[topic_key][lang], lang)
u1, u2, u3 = st.columns(3)
with u1:
    hint_step = st.session_state.get("hint_step", 0)
    btn_h_txt = (
        ("💡 Indice 1 (Méthode)" if is_fr else "💡 Tipp 1 (Regel)")
        if hint_step == 0
        else (("💡 Indice 2 (Piste)" if is_fr else "💡 Tipp 2 (Rechenweg)") if hint_step == 1 else "✅ 2/2 Indices ouverts")
    )
    if st.button(btn_h_txt, disabled=hint_step >= 2, use_container_width=True):
        st.session_state.hint_step = hint_step + 1
        st.rerun()
with u2:
    with st.expander("📖 Vocabulaire FR↔DE" if is_fr else "📖 Vokabeln FR↔DE"):
        for fr, de in q["terms"].items():
            st.write(f"🇫🇷 {fr} ↔ 🇩🇪 {de}")
with u3:
    with st.expander("🆘 " + ("Demander aux parents" if is_fr else "Eltern um Hilfe bitten")):
        reason = st.selectbox(
            "Pourquoi ça bloque ?" if is_fr else "Wo hakt es?",
            options=(
                [
                    "Je ne comprends pas bien la consigne",
                    "Je ne sais pas quelle méthode utiliser",
                    "Mon calcul ne tombe pas juste",
                    "On peut le revoir ensemble ce soir ?",
                ]
                if is_fr
                else [
                    "Ich verstehe die Aufgabenstellung nicht",
                    "Welche Formel brauche ich hier?",
                    "Meine Rechnung geht nicht auf",
                    "Können wir das zusammen anschauen?",
                ]
            ),
            key=f"sos_reason_{q_state_key}",
        )
        if st.button("📨 " + ("Envoyer SOS" if is_fr else "SOS senden"), key=f"send_sos_{q_state_key}", type="primary", use_container_width=True):
            create_help_request(
                topic=topic_key,
                lang=lang,
                prompt=q["prompt"],
                latex_expr=q["latex"],
                correct_answer=q["answer"],
                explanation=q["explanation"],
                student_note=reason,
                student_id=sid,
            )
            st.toast("📨 " + ("SOS envoyé !" if is_fr else "SOS gesendet!"))

if st.session_state.get("hint_step", 0) >= 1:
    st.info("📑 " + hint1)
if st.session_state.get("hint_step", 0) >= 2:
    st.warning(hint2)

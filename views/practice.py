import streamlit as st
from curriculum import DOMAINS, TOPICS, FICHES_METHODES, generate_question, check_answer
from db import (
    add_xp,
    get_stats,
    log_mistake,
    record_topic_attempt,
    get_topic_progress,
    update_best_combo,
    create_help_request,
)
from gamification import TOPIC_ICONS, topic_stars, topic_mastery, generate_mcq_choices, get_progressive_hints
from themes import get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
cur_icon = get_theme_meta(get_stats(sid).get("theme", "nook"))["currency_icon"]

st.header("🎯 Entraînement & Progression RPG" if is_fr else "🎯 Training & Kapitel-Ränge")

all_topic_keys = list(TOPICS.keys())
if "selected_topic" not in st.session_state or st.session_state.selected_topic not in TOPICS:
    st.session_state.selected_topic = all_topic_keys[0]
if "combo" not in st.session_state:
    st.session_state.combo = 0

# 1. 按 iParcours 2025 四大色系领域筛选关卡卡片
progress_map = get_topic_progress(sid)

with st.expander("🗺️ " + ("Arbre des chapitres iParcours 6e (Bronze → Maître)" if is_fr else "Kapitel-Baum iParcours 6e (Bronze → Meister)"), expanded=True):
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
        dom_badge = DOMAINS[TOPICS[key]["domain"]]["badge"]
        is_selected = st.session_state.selected_topic == key
        with cols[idx % 3]:
            with st.container(border=True):
                st.markdown(f"**{dom_badge} {icon} {TOPICS[key][lang]}**")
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
                    st.session_state.practice_feedback = None
                    st.session_state.practice_answered = False
                    st.session_state.hint_step = 0
                    st.rerun()

topic_key = st.session_state.selected_topic

# 2. 答题模式切换 + 连击展示
top_col1, top_col2 = st.columns([2, 1])
with top_col1:
    mode_label = st.radio(
        "Mode de réponse / Antwortmodus",
        options=["mcq", "input"],
        format_func=lambda m: (
            ("👆 Choix rapide (iPad)" if is_fr else "👆 Schnellwahl (iPad)")
            if m == "mcq"
            else ("⌨️ Saisie libre" if is_fr else "⌨️ Freie Eingabe")
        ),
        horizontal=True,
    )
with top_col2:
    if st.session_state.combo >= 2:
        st.markdown(
            f'<div class="lfa-combo-pill">🔥 Combo x{st.session_state.combo} !</div>',
            unsafe_allow_html=True,
        )

q_state_key = f"current_q_{sid}_{topic_key}_{lang}"
if q_state_key not in st.session_state:
    st.session_state[q_state_key] = generate_question(topic_key, lang)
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


# 3. 展示题目 + 渐进式锦囊提示 + 一键向家长发 SOS
with st.container(border=True):
    cur_correct = progress_map.get(topic_key, {"correct": 0})["correct"]
    dom_badge = DOMAINS[TOPICS[topic_key]["domain"]]["badge"]
    st.markdown(f"**{dom_badge} {TOPIC_ICONS.get(topic_key, '📘')} {TOPICS[topic_key][lang]}** &nbsp;·&nbsp; {topic_mastery(cur_correct, lang)}")
    st.markdown(f"#### {q['prompt']}")
    st.latex(q["latex"])

    hint1, hint2 = get_progressive_hints(q, FICHES_METHODES[topic_key][lang], lang)
    h_col1, h_col2, h_col3 = st.columns(3)
    with h_col1:
        hint_step = st.session_state.get("hint_step", 0)
        btn_h_txt = (
            ("💡 Indice 1 (Méthode)" if is_fr else "💡 Tipp 1 (Regel)")
            if hint_step == 0
            else (("💡 Indice 2 (Piste)" if is_fr else "💡 Tipp 2 (Rechenweg)") if hint_step == 1 else "✅ 2/2 Indices ouverts")
        )
        if st.button(btn_h_txt, disabled=hint_step >= 2, use_container_width=True):
            st.session_state.hint_step = hint_step + 1
            st.rerun()
    with h_col2:
        with st.expander("📖 Vocabulaire FR↔DE" if is_fr else "📖 Vokabeln FR↔DE"):
            for fr, de in q["terms"].items():
                st.write(f"🇫🇷 {fr} ↔ 🇩🇪 {de}")
    with h_col3:
        with st.expander("🆘 " + ("Demander de l'aide" if is_fr else "Eltern um Hilfe bitten")):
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
            if st.button("📨 " + ("Envoyer SOS aux parents" if is_fr else "SOS an Eltern senden"), key=f"send_sos_{q_state_key}", type="primary", use_container_width=True):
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
                st.toast("📨 " + ("SOS envoyé ! Tes parents le verront dans l'Espace Parent." if is_fr else "SOS gesendet!"))

    if st.session_state.get("hint_step", 0) >= 1:
        st.info("📑 " + hint1)
    if st.session_state.get("hint_step", 0) >= 2:
        st.warning(hint2)

# 4. 答题区
if mode_label == "mcq":
    c1, c2 = st.columns(2)
    for idx, choice in enumerate(choices):
        target_col = c1 if idx % 2 == 0 else c2
        with target_col:
            if st.button(
                f"🔹 {choice}",
                key=f"mcq_{q_state_key}_{idx}_{choice}",
                disabled=st.session_state.get("practice_answered", False),
                use_container_width=True,
            ):
                _handle_submission(choice)
                st.rerun()
else:
    with st.form("practice_form", clear_on_submit=False):
        user_ans = st.text_input("Ta réponse / Deine Antwort", placeholder=q["placeholder"])
        submitted = st.form_submit_button("✅ Valider / Prüfen", type="primary", use_container_width=True)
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
    st.session_state[q_state_key] = generate_question(topic_key, lang)
    st.session_state[f"choices_{q_state_key}"] = generate_mcq_choices(st.session_state[q_state_key]["answer"])
    st.session_state.practice_feedback = None
    st.session_state.practice_answered = False
    st.session_state.hint_step = 0
    st.rerun()

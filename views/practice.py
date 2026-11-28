import streamlit as st
from curriculum import TOPICS, generate_question, check_answer
from db import add_xp, log_mistake

lang = st.session_state.lang
st.header("🎯 Entraînement dynamique" if lang == "FR" else "🎯 Dynamisches Training")

topic_key = st.selectbox(
    "Chapitre / Thema",
    options=list(TOPICS.keys()),
    format_func=lambda k: TOPICS[k][lang],
)

# 切换章节或语言时自动刷新题目
q_state_key = f"current_q_{topic_key}_{lang}"
if q_state_key not in st.session_state:
    st.session_state[q_state_key] = generate_question(topic_key, lang)
    st.session_state.practice_feedback = None

q = st.session_state[q_state_key]

# 展示题目
with st.container(border=True):
    st.markdown(f"**{q['prompt']}**")
    st.latex(q["latex"])

    # 双语术语提示（防卡壳但不直接剧透答案）
    with st.expander("💡 Aide vocabulaire FR ↔ DE / Vokabelhilfe"):
        for fr, de in q["terms"].items():
            st.write(f"🇫🇷 {fr}  ↔  🇩🇪 {de}")

# 答题表单
with st.form("practice_form", clear_on_submit=False):
    user_ans = st.text_input("Ta réponse / Deine Antwort", placeholder=q["placeholder"])
    submitted = st.form_submit_button("✅ Valider / Prüfen", type="primary")

if submitted:
    ok, status = check_answer(user_ans, q["answer"])
    if status == "empty":
        st.warning("Entre une réponse d'abord !" if lang == "FR" else "Gib zuerst eine Antwort ein!")
    elif status == "parse_error":
        st.error("Format non reconnu (ex: 3/4 ou -2)." if lang == "FR" else "Format nicht erkannt (z.B. 3/4 oder -2).")
    elif ok:
        add_xp(10)
        st.session_state.practice_feedback = (
            "success",
            f"🎉 Bravo ! +10 XP\n\n{q['explanation']}"
            if lang == "FR"
            else f"🎉 Super! +10 XP\n\n{q['explanation']}",
        )
    else:
        log_mistake(q["topic"], q["lang"], q["prompt"], q["latex"], q["answer"], user_ans, q["explanation"])
        st.session_state.practice_feedback = (
            "error",
            f"❌ Pas tout à fait (ajouté au carnet d'erreurs).\n\n{q['explanation']}"
            if lang == "FR"
            else f"❌ Leider falsch (im Fehlerheft gespeichert).\n\n{q['explanation']}",
        )

if st.session_state.get("practice_feedback"):
    kind, msg = st.session_state.practice_feedback
    if kind == "success":
        st.success(msg)
    else:
        st.error(msg)

if st.button("➡️ Question suivante / Nächste Aufgabe"):
    st.session_state[q_state_key] = generate_question(topic_key, lang)
    st.session_state.practice_feedback = None
    st.rerun()

import time
import random
import streamlit as st
from curriculum import TOPICS, generate_question, check_answer
from db import add_xp, log_mistake

lang = st.session_state.lang
st.header("📝 Simulation Klassenarbeit / Devoir Surveillé (FR + DE)")
st.caption(
    "Mode LFA Buc : les questions alternent entre français et allemand, sans aide vocabulaire."
    if lang == "FR"
    else "LFA Buc Modus: Aufgaben wechseln zwischen Französisch und Deutsch, ohne Vokabelhilfe."
)

if "exam_questions" not in st.session_state:
    st.session_state.exam_questions = None
    st.session_state.exam_start = None
    st.session_state.exam_results = None

if st.session_state.exam_questions is None:
    num_q = st.slider("Nombre de questions / Anzahl der Aufgaben", 4, 10, 4, step=2)
    if st.button("🚀 Démarrer l'examen / Prüfung starten", type="primary"):
        qs = []
        topic_list = list(TOPICS.keys())
        for i in range(num_q):
            q_lang = "FR" if i % 2 == 0 else "DE"  # 交替生成法语与德语题
            qs.append(generate_question(random.choice(topic_list), q_lang))
        st.session_state.exam_questions = qs
        st.session_state.exam_start = time.time()
        st.session_state.exam_results = None
        st.rerun()
else:
    qs = st.session_state.exam_questions

    if st.session_state.exam_results is None:
        elapsed = int(time.time() - st.session_state.exam_start)
        st.info(f"⏱️ Temps écoulé / Vergangene Zeit : {elapsed // 60} min {elapsed % 60} s")

        with st.form("exam_form"):
            answers = []
            for idx, q in enumerate(qs):
                flag = "🇫🇷" if q["lang"] == "FR" else "🇩🇪"
                st.markdown(f"#### {flag} Aufgabe / Exercice {idx + 1}")
                st.write(q["prompt"])
                st.latex(q["latex"])
                ans = st.text_input(f"Réponse #{idx + 1}", key=f"exam_ans_{idx}", placeholder=q["placeholder"])
                answers.append(ans)
                st.divider()

            submit_exam = st.form_submit_button("📤 Rendre la copie / Abgeben", type="primary")

        if submit_exam:
            score = 0
            results = []
            for q, user_ans in zip(qs, answers):
                ok, _ = check_answer(user_ans, q["answer"])
                if ok:
                    score += 1
                else:
                    log_mistake(q["topic"], q["lang"], q["prompt"], q["latex"], q["answer"], user_ans or "(vide)", q["explanation"])
                results.append((q, user_ans, ok))

            total_time = int(time.time() - st.session_state.exam_start)
            xp_earned = score * 15
            if xp_earned > 0:
                add_xp(xp_earned)
            st.session_state.exam_results = {"score": score, "total": len(qs), "time": total_time, "details": results, "xp": xp_earned}
            st.rerun()
    else:
        res = st.session_state.exam_results
        st.success(f"🏆 Score : **{res['score']} / {res['total']}** | ⏱️ {res['time']}s | ⚡ +{res['xp']} XP")

        for idx, (q, user_ans, ok) in enumerate(res["details"]):
            icon = "✅" if ok else "❌"
            with st.expander(f"{icon} Q{idx + 1} ({q['lang']}) — Ta réponse : {user_ans or '(vide)'}", expanded=not ok):
                st.latex(q["latex"])
                st.write(q["explanation"])

        if st.button("🔄 Nouvel examen / Neue Prüfung"):
            st.session_state.exam_questions = None
            st.session_state.exam_results = None
            st.rerun()

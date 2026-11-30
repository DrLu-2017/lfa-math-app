import time
import random
import streamlit as st
from curriculum import TOPICS, generate_question, check_answer
from db import add_xp, log_mistake, record_topic_attempt

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"

st.header("📝 Évaluation Sommative & Fiche de Révision" if is_fr else "📝 Klassenarbeit & Wiederholungsblatt")
st.caption(
    "Aligné sur le barème de la classe : Sommatif (Coeff. 2, noté sur 20) ou Fiche de Révision (Coeff. 1)."
    if is_fr
    else "Passend zur Bewertung im Unterricht: Sommatif (Koeff. 2, Note /20) oder Fiche de Révision (Koeff. 1)."
)

if "exam_questions" not in st.session_state:
    st.session_state.exam_questions = None
    st.session_state.exam_start = None
    st.session_state.exam_results = None
    st.session_state.exam_coeff = 2

if st.session_state.exam_questions is None:
    eval_type = st.radio(
        "Type d'évaluation / Prüfungsart",
        options=["sommatif", "revision"],
        format_func=lambda t: (
            ("📝 Sommatif (Coefficient 2 — sélection de chapitres)" if is_fr else "📝 Sommatif (Koeffizient 2 — Kapitelauswahl)")
            if t == "sommatif"
            else ("📄 Fiche de Révision (Coefficient 1 — 1 chapitre ciblé)" if is_fr else "📄 Fiche de Révision (Koeffizient 1 — 1 Kapitel)")
        ),
    )

    lang_mode = st.radio(
        "Langue des énoncés / Aufgabensprache",
        options=["FR", "MIX", "DE"],
        format_func=lambda m: (
            "🇫🇷 Français (comme en classe)" if m == "FR"
            else ("🇫🇷+🇩🇪 Mixte LFA (FR & DE)" if m == "MIX" else "🇩🇪 Deutsch")
        ),
        horizontal=True,
    )

    all_keys = list(TOPICS.keys())
    if eval_type == "sommatif":
        chosen_topics = st.multiselect(
            "Chapitres au programme du contrôle (laisser vide = N1 & N2 par défaut)" if is_fr else "Prüfungskapitel wählen",
            options=all_keys,
            default=all_keys[:2],
            format_func=lambda k: TOPICS[k][lang],
        )
        if not chosen_topics:
            chosen_topics = all_keys[:2]
        num_q = st.slider("Nombre d'exercices / Anzahl der Aufgaben", 4, 10, 6, step=2)
        coeff = 2
    else:
        single_topic = st.selectbox(
            "Chapitre à réviser / Kapitel",
            options=all_keys,
            format_func=lambda k: TOPICS[k][lang],
        )
        chosen_topics = [single_topic]
        num_q = 4
        coeff = 1

    if st.button("🚀 Démarrer / Starten", type="primary", use_container_width=True):
        qs = []
        for i in range(num_q):
            if lang_mode == "MIX":
                q_lang = "FR" if i % 2 == 0 else "DE"
            else:
                q_lang = lang_mode
            t_key = chosen_topics[i % len(chosen_topics)] if len(chosen_topics) <= num_q else random.choice(chosen_topics)
            qs.append(generate_question(t_key, q_lang))
        random.shuffle(qs)
        st.session_state.exam_questions = qs
        st.session_state.exam_start = time.time()
        st.session_state.exam_results = None
        st.session_state.exam_coeff = coeff
        st.rerun()
else:
    qs = st.session_state.exam_questions
    coeff = st.session_state.get("exam_coeff", 2)

    if st.session_state.exam_results is None:
        elapsed = int(time.time() - st.session_state.exam_start)
        st.info(f"⏱️ Temps écoulé : {elapsed // 60} min {elapsed % 60} s  |  ⚖️ Coefficient {coeff}")

        with st.form("exam_form"):
            answers = []
            for idx, q in enumerate(qs):
                flag = "🇫🇷" if q["lang"] == "FR" else "🇩🇪"
                st.markdown(f"#### {flag} Exercice {idx + 1} — *{TOPICS[q['topic']]['code']}*")
                st.write(q["prompt"])
                st.latex(q["latex"])
                ans = st.text_input(f"Réponse #{idx + 1}", key=f"exam_ans_{idx}", placeholder=q["placeholder"])
                answers.append(ans)
                st.divider()

            submit_exam = st.form_submit_button("📤 Rendre la copie / Abgeben", type="primary", use_container_width=True)

        if submit_exam:
            score = 0
            results = []
            for q, user_ans in zip(qs, answers):
                ok, _ = check_answer(user_ans, q["answer"])
                record_topic_attempt(q["topic"], ok, student_id=sid)
                if ok:
                    score += 1
                else:
                    log_mistake(q["topic"], q["lang"], q["prompt"], q["latex"], q["answer"], user_ans or "(vide)", q["explanation"], student_id=sid)
                results.append((q, user_ans, ok))

            total_time = int(time.time() - st.session_state.exam_start)
            xp_earned = score * 12 * coeff
            if xp_earned > 0:
                add_xp(xp_earned, coins=score * 4, student_id=sid)
            note_20 = round((score / len(qs)) * 20, 1)
            st.session_state.exam_results = {
                "score": score,
                "total": len(qs),
                "note_20": note_20,
                "coeff": coeff,
                "time": total_time,
                "details": results,
                "xp": xp_earned,
            }
            st.rerun()
    else:
        res = st.session_state.exam_results
        note_str = str(res["note_20"]).replace(".", ",")
        if res["note_20"] >= 16:
            st.balloons()
            mention = "🌟 Très bien ! Félicitations !" if is_fr else "🌟 Sehr gut!"
        elif res["note_20"] >= 12:
            mention = "👍 Bon travail, continue !" if is_fr else "👍 Gute Arbeit!"
        else:
            mention = "💪 Revois les Fiches Méthodes et le Carnet d'erreurs !" if is_fr else "💪 Schau ins Fehlerheft!"

        c1, c2, c3 = st.columns(3)
        c1.metric("📊 Note sur 20", f"{note_str} / 20", delta=f"Coeff. {res['coeff']}")
        c2.metric("✅ Bonnes réponses", f"{res['score']} / {res['total']}")
        c3.metric("⚡ XP gagnés", f"+{res['xp']} XP")
        st.success(mention)

        for idx, (q, user_ans, ok) in enumerate(res["details"]):
            icon = "✅" if ok else "❌"
            with st.expander(f"{icon} Ex.{idx + 1} [{TOPICS[q['topic']]['code']}] — Ta réponse : {user_ans or '(vide)'}", expanded=not ok):
                st.latex(q["latex"])
                st.write(q["explanation"])

        if st.button("🔄 Nouvelle évaluation / Neue Prüfung", type="primary", use_container_width=True):
            st.session_state.exam_questions = None
            st.session_state.exam_results = None
            st.rerun()

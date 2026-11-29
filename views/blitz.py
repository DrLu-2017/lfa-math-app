import time
import random
import streamlit as st
from curriculum import TOPICS, generate_question, check_answer
from db import add_xp, get_stats, update_blitz_best, record_topic_attempt
from gamification import generate_mcq_choices, TOPIC_ICONS

lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats()

st.header("⚡ " + ("Défi Blitz 60s" if is_fr else "Blitz-Duell 60s"))
st.caption(
    "Réponds un maximum de fois en 60 secondes avec les gros boutons !"
    if is_fr
    else "Beantworte in 60 Sekunden so viele Aufgaben wie möglich!"
)

BLITZ_DURATION = 60

if "blitz_active" not in st.session_state:
    st.session_state.blitz_active = False
    st.session_state.blitz_finished = False
    st.session_state.blitz_score = 0
    st.session_state.blitz_total = 0
    st.session_state.blitz_start = 0.0
    st.session_state.blitz_q = None
    st.session_state.blitz_choices = []
    st.session_state.blitz_is_record = False


def _next_blitz_q():
    topic = random.choice(list(TOPICS.keys()))
    q_lang = random.choice(["FR", "DE"])
    q = generate_question(topic, q_lang)
    st.session_state.blitz_q = q
    st.session_state.blitz_choices = generate_mcq_choices(q["answer"])


if not st.session_state.blitz_active and not st.session_state.blitz_finished:
    st.info(f"🏅 {'Record actuel' if is_fr else 'Aktueller Rekord'} : **{stats['blitz_best']}** " + ("bonnes réponses" if is_fr else "Richtige"))
    if st.button("🚀 " + ("C'est parti ! (60s)" if is_fr else "Los geht's! (60s)"), type="primary", use_container_width=True):
        st.session_state.blitz_active = True
        st.session_state.blitz_finished = False
        st.session_state.blitz_score = 0
        st.session_state.blitz_total = 0
        st.session_state.blitz_start = time.time()
        st.session_state.blitz_is_record = False
        _next_blitz_q()
        st.rerun()

elif st.session_state.blitz_active:
    elapsed = time.time() - st.session_state.blitz_start
    remaining = max(0, int(BLITZ_DURATION - elapsed))

    if remaining <= 0:
        st.session_state.blitz_active = False
        st.session_state.blitz_finished = True
        xp_earned = st.session_state.blitz_score * 8
        if xp_earned > 0:
            add_xp(xp_earned)
        st.session_state.blitz_is_record = update_blitz_best(st.session_state.blitz_score)
        st.rerun()

    m1, m2, m3 = st.columns(3)
    m1.metric("⏱️ " + ("Temps" if is_fr else "Zeit"), f"{remaining} s")
    m2.metric("✅ Score", st.session_state.blitz_score)
    m3.metric("🏅 Record", max(stats["blitz_best"], st.session_state.blitz_score))
    st.progress(remaining / BLITZ_DURATION)

    q = st.session_state.blitz_q
    flag = "🇫🇷" if q["lang"] == "FR" else "🇩🇪"
    with st.container(border=True):
        st.caption(f"{flag} {TOPIC_ICONS.get(q['topic'], '📘')} {TOPICS[q['topic']][q['lang']]}")
        st.markdown(f"#### {q['prompt']}")
        st.latex(q["latex"])

    c1, c2 = st.columns(2)
    for idx, choice in enumerate(st.session_state.blitz_choices):
        col = c1 if idx % 2 == 0 else c2
        with col:
            if st.button(f"⚡ {choice}", key=f"blitz_opt_{st.session_state.blitz_total}_{idx}", use_container_width=True):
                if time.time() - st.session_state.blitz_start >= BLITZ_DURATION:
                    st.session_state.blitz_active = False
                    st.session_state.blitz_finished = True
                    xp_earned = st.session_state.blitz_score * 8
                    if xp_earned > 0:
                        add_xp(xp_earned)
                    st.session_state.blitz_is_record = update_blitz_best(st.session_state.blitz_score)
                    st.rerun()

                ok, _ = check_answer(choice, q["answer"])
                st.session_state.blitz_total += 1
                record_topic_attempt(q["topic"], ok)
                if ok:
                    st.session_state.blitz_score += 1
                    st.toast("✅ +1 !")
                else:
                    st.toast(f"❌ {q['answer'].replace('.', ',')}")
                _next_blitz_q()
                st.rerun()

    if st.button("⏹️ " + ("Terminer maintenant" if is_fr else "Jetzt beenden")):
        st.session_state.blitz_active = False
        st.session_state.blitz_finished = True
        xp_earned = st.session_state.blitz_score * 8
        if xp_earned > 0:
            add_xp(xp_earned)
        st.session_state.blitz_is_record = update_blitz_best(st.session_state.blitz_score)
        st.rerun()

else:
    score = st.session_state.blitz_score
    total = st.session_state.blitz_total
    xp_earned = score * 8
    if st.session_state.blitz_is_record and score > 0:
        st.balloons()
        st.success("🏆 " + (f"NOUVEAU RECORD : {score} bonnes réponses !" if is_fr else f"NEUER REKORD: {score} Richtige!"))
    st.metric("🎯 " + ("Résultat final" if is_fr else "Endergebnis"), f"{score} / {total}", delta=f"+{xp_earned} XP")

    if st.button("🔄 " + ("Rejouer (60s)" if is_fr else "Nochmal spielen (60s)"), type="primary", use_container_width=True):
        st.session_state.blitz_active = True
        st.session_state.blitz_finished = False
        st.session_state.blitz_score = 0
        st.session_state.blitz_total = 0
        st.session_state.blitz_start = time.time()
        st.session_state.blitz_is_record = False
        _next_blitz_q()
        st.rerun()

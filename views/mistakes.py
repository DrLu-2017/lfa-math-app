import streamlit as st
from db import get_unresolved_mistakes, mark_mistake_resolved, add_xp, get_stats
from curriculum import check_answer
from themes import get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
cur_icon = get_theme_meta(get_stats(sid).get("theme", "nook"))["currency_icon"]
st.header("🔁 Carnet d'erreurs" if lang == "FR" else "🔁 Fehlerheft")

mistakes = get_unresolved_mistakes(student_id=sid)

if not mistakes:
    st.balloons()
    st.success("Aucune erreur en attente ! Bravo 🎉" if lang == "FR" else "Keine offenen Fehler! Super gemacht 🎉")
else:
    for m in mistakes:
        with st.container(border=True):
            st.caption(f"📅 {m['created_at']} | 🌐 {m['lang']} | ❌ Erreur précédente : `{m['user_answer']}`")
            st.markdown(f"**{m['prompt']}**")
            st.latex(m["latex_expr"])

            col1, col2 = st.columns([3, 1])
            retry = col1.text_input("Nouvelle tentative / Neuer Versuch", key=f"retry_{sid}_{m['id']}")
            if col2.button("✅ Vérifier", key=f"btn_{sid}_{m['id']}", use_container_width=True):
                ok, _ = check_answer(retry, m["correct_answer"])
                if ok:
                    mark_mistake_resolved(m["id"])
                    add_xp(15, coins=5, student_id=sid)
                    st.toast(f"🎉 Erreur corrigée ! +15 XP & +5 {cur_icon}")
                    st.rerun()
                else:
                    st.error(f"Pas encore ! Indice : {m['explanation']}")

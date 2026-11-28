import streamlit as st
from db import get_unresolved_mistakes, mark_mistake_resolved, add_xp
from curriculum import check_answer

lang = st.session_state.lang
st.header("🔁 Carnet d'erreurs" if lang == "FR" else "🔁 Fehlerheft")

mistakes = get_unresolved_mistakes()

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
            retry = col1.text_input("Nouvelle tentative / Neuer Versuch", key=f"retry_{m['id']}")
            if col2.button("✅ Vérifier", key=f"btn_{m['id']}", use_container_width=True):
                ok, _ = check_answer(retry, m["correct_answer"])
                if ok:
                    mark_mistake_resolved(m["id"])
                    add_xp(15)
                    st.toast("🎉 Erreur corrigée ! +15 XP")
                    st.rerun()
                else:
                    st.error(f"Pas encore ! Indice : {m['explanation']}")

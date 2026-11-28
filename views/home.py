import streamlit as st
from db import get_stats
from curriculum import GLOSSARY

lang = st.session_state.lang
stats = get_stats()

st.header("🏠 Bienvenue au LFA Math Lab" if lang == "FR" else "🏠 Willkommen im LFA Math Lab")

c1, c2, c3 = st.columns(3)
c1.metric("Points XP", stats["xp"])
c2.metric("Série / Streak", f"{stats['streak']} jours" if lang == "FR" else f"{stats['streak']} Tage")
c3.metric("Erreurs à revoir" if lang == "FR" else "Offene Fehler", stats["pending_mistakes"])

st.divider()
st.subheader("📖 Glossaire Mathématique FR ↔ DE" if lang == "FR" else "📖 Mathe-Glossar FR ↔ DE")

search = st.text_input("Rechercher un terme / Begriff suchen...", "")

for category, pairs in GLOSSARY.items():
    filtered = {
        fr: de for fr, de in pairs.items()
        if search.lower() in fr.lower() or search.lower() in de.lower()
    }
    if filtered:
        with st.expander(f"📂 {category}", expanded=True):
            for fr, de in filtered.items():
                col_a, col_b = st.columns(2)
                col_a.markdown(f"🇫🇷 **{fr}**")
                col_b.markdown(f"🇩🇪 **{de}**")

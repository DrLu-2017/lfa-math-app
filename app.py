import streamlit as st
from db import init_db, get_stats
from gamification import inject_custom_css, get_level_info

st.set_page_config(page_title="LFA Buc Math Lab", page_icon="📐", layout="wide")
init_db()
inject_custom_css()

if "lang" not in st.session_state:
    st.session_state.lang = "FR"
if "combo" not in st.session_state:
    st.session_state.combo = 0

stats = get_stats()
is_fr = st.session_state.lang == "FR"

# 侧边栏：角色切换 + 语言 + 学生实时 RPG 面板
with st.sidebar:
    st.title(f"{stats['avatar']} {stats['username']}")
    st.session_state.lang = st.radio(
        "Langue / Sprache",
        options=["FR", "DE"],
        horizontal=True,
        index=0 if st.session_state.lang == "FR" else 1,
    )
    is_fr = st.session_state.lang == "FR"
    st.divider()

    lvl = get_level_info(stats["xp"], st.session_state.lang)
    st.markdown(
        f"### {lvl['icon']} Niv. {lvl['level']} — {lvl['title']}"
        if is_fr
        else f"### {lvl['icon']} Lv. {lvl['level']} — {lvl['title']}"
    )
    st.progress(lvl["progress"])
    if lvl["xp_to_next"] > 0:
        st.caption(
            f"Encore **{lvl['xp_to_next']} XP** → {lvl['next_title']}"
            if is_fr
            else f"Noch **{lvl['xp_to_next']} XP** → {lvl['next_title']}"
        )
    else:
        st.caption("👑 Grand Maître atteint !" if is_fr else "👑 Großmeister erreicht!")

    col1, col2 = st.columns(2)
    col1.metric("⚡ XP", stats["xp"])
    col2.metric("🪙 Pièces" if is_fr else "🪙 Münzen", stats["coins"])

    col3, col4 = st.columns(2)
    col3.metric("🔥 Streak", f"{stats['streak']} j")
    col4.metric("💥 Combo", f"x{st.session_state.combo}")

    if stats["unread_sos_replies"] > 0:
        st.success(f"💬 Réponse SOS reçue ({stats['unread_sos_replies']}) !" if is_fr else f"💬 SOS-Antwort ({stats['unread_sos_replies']})!")
    if stats["active_missions"] > 0:
        st.info(f"🎯 Missions parents : **{stats['active_missions']}**")
    if stats["pending_mistakes"] > 0:
        st.warning(f"📌 Carnet d'erreurs : **{stats['pending_mistakes']}**")

sos_badge = f" (🆘 {stats['open_sos']})" if stats["open_sos"] > 0 else ""

pages = [
    st.Page("views/home.py", title="QG & Quêtes" if is_fr else "HQ & Quests", icon="🏠"),
    st.Page("views/practice.py", title="Entraînement" if is_fr else "Übung", icon="🎯"),
    st.Page("views/fun_math.py", title="Maths Magiques & Kangourou" if is_fr else "Mathe-Magie & Rätsel", icon="🎪"),
    st.Page("views/preview.py", title="Labo & Méthodes" if is_fr else "Labor & Methoden", icon="🧪"),
    st.Page("views/blitz.py", title="Défi Blitz 60s" if is_fr else "Blitz-Duell 60s", icon="⚡"),
    st.Page("views/exam.py", title="Sommatif /20" if is_fr else "Klassenarbeit /20", icon="📝"),
    st.Page("views/mistakes.py", title="Carnet d'erreurs" if is_fr else "Fehlerheft", icon="🔁"),
    st.Page("views/parent.py", title=("Espace Parent" if is_fr else "Eltern-Bereich") + sos_badge, icon="👨‍👩‍👧"),
]

nav = st.navigation(pages)
nav.run()

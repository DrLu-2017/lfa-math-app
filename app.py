import streamlit as st
from db import init_db, get_stats

st.set_page_config(page_title="LFA Buc Math Lab", page_icon="📐", layout="wide")
init_db()

# 初始化全局语言状态
if "lang" not in st.session_state:
    st.session_state.lang = "FR"

# 侧边栏：语言切换 + 实时积分面板
with st.sidebar:
    st.title("📐 LFA Math Lab")
    st.session_state.lang = st.radio(
        "Langue / Sprache",
        options=["FR", "DE"],
        horizontal=True,
        index=0 if st.session_state.lang == "FR" else 1,
    )
    st.divider()
    stats = get_stats()
    col1, col2 = st.columns(2)
    col1.metric("⚡ XP", stats["xp"])
    col2.metric("🔥 Streak", f"{stats['streak']} j")
    if stats["pending_mistakes"] > 0:
        st.warning(f"📌 错题待复习 / Fehler: **{stats['pending_mistakes']}**")

# 多页面导航（根据当前语言动态切换菜单标题）
is_fr = st.session_state.lang == "FR"
pages = [
    st.Page("views/home.py", title="Accueil & Glossaire" if is_fr else "Start & Glossar", icon="🏠"),
    st.Page("views/preview.py", title="Labo Découverte" if is_fr else "Entdeckungs-Labor", icon="🧪"),
    st.Page("views/practice.py", title="Entraînement" if is_fr else "Übung", icon="🎯"),
    st.Page("views/exam.py", title="Contrôle (Mixte FR/DE)" if is_fr else "Klassenarbeit (Mix)", icon="📝"),
    st.Page("views/mistakes.py", title="Carnet d'erreurs" if is_fr else "Fehlerheft", icon="🔁"),
]

nav = st.navigation(pages)
nav.run()

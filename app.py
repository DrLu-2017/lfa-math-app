import streamlit as st
from db import init_db, get_stats
from gamification import inject_custom_css, get_level_info

st.set_page_config(page_title="LFA Buc Math Lab", page_icon="📐", layout="wide")
init_db()
inject_custom_css()

# 初始化全局语言与连击状态
if "lang" not in st.session_state:
    st.session_state.lang = "FR"
if "combo" not in st.session_state:
    st.session_state.combo = 0

is_fr = st.session_state.lang == "FR"

# 侧边栏：语言切换 + 等级进度 + 实时积分面板
with st.sidebar:
    st.title("📐 LFA Math Lab")
    st.session_state.lang = st.radio(
        "Langue / Sprache",
        options=["FR", "DE"],
        horizontal=True,
        index=0 if st.session_state.lang == "FR" else 1,
    )
    is_fr = st.session_state.lang == "FR"
    st.divider()

    stats = get_stats()
    lvl = get_level_info(stats["xp"], st.session_state.lang)
    st.markdown(f"### {lvl['icon']} Niv. {lvl['level']} — {lvl['title']}" if is_fr else f"### {lvl['icon']} Lv. {lvl['level']} — {lvl['title']}")
    st.progress(lvl["progress"])
    if lvl["xp_to_next"] > 0:
        st.caption(
            f"Encore **{lvl['xp_to_next']} XP** → {lvl['next_title']}"
            if is_fr
            else f"Noch **{lvl['xp_to_next']} XP** → {lvl['next_title']}"
        )
    else:
        st.caption("🏆 Niveau max atteint !" if is_fr else "🏆 Maximales Level erreicht!")

    col1, col2 = st.columns(2)
    col1.metric("⚡ XP", stats["xp"])
    col2.metric("🔥 Streak", f"{stats['streak']} j")

    col3, col4 = st.columns(2)
    col3.metric("💥 Combo", f"x{st.session_state.combo}")
    col4.metric("🏅 Record", f"x{stats['best_combo']}")

    if stats["pending_mistakes"] > 0:
        st.warning(f"📌 错题待复习 / Fehler: **{stats['pending_mistakes']}**")

# 多页面导航（根据当前语言动态切换菜单标题）
pages = [
    st.Page("views/home.py", title="Accueil & Mini-Jeu" if is_fr else "Start & Mini-Spiel", icon="🏠"),
    st.Page("views/preview.py", title="Labo Découverte" if is_fr else "Entdeckungs-Labor", icon="🧪"),
    st.Page("views/practice.py", title="Entraînement" if is_fr else "Übung", icon="🎯"),
    st.Page("views/blitz.py", title="Défi Blitz 60s" if is_fr else "Blitz-Duell 60s", icon="⚡"),
    st.Page("views/exam.py", title="Contrôle (Mixte FR/DE)" if is_fr else "Klassenarbeit (Mix)", icon="📝"),
    st.Page("views/mistakes.py", title="Carnet d'erreurs" if is_fr else "Fehlerheft", icon="🔁"),
]

nav = st.navigation(pages)
nav.run()

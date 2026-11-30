import streamlit as st
from db import init_db, get_families, get_students_in_family, get_stats
from gamification import inject_custom_css, get_level_info
from themes import get_theme_meta

st.set_page_config(page_title="LFA Math Universe · 6e", page_icon="🏝️", layout="wide")
init_db()

if "lang" not in st.session_state:
    st.session_state.lang = "FR"
if "combo" not in st.session_state:
    st.session_state.combo = 0
if "user_role" not in st.session_state:
    st.session_state.user_role = "student"

families = get_families()
fam_ids = [f["id"] for f in families]
if "active_family_id" not in st.session_state or st.session_state.active_family_id not in fam_ids:
    st.session_state.active_family_id = fam_ids[0]

students_in_fam = get_students_in_family(st.session_state.active_family_id)
stu_ids = [s["id"] for s in students_in_fam]
if "active_student_id" not in st.session_state or st.session_state.active_student_id not in stu_ids:
    st.session_state.active_student_id = stu_ids[0]

stats = get_stats(st.session_state.active_student_id)
active_theme = stats.get("theme", "nook") if st.session_state.user_role == "student" else "nook"
inject_custom_css(active_theme)
t_meta = get_theme_meta(active_theme)
is_fr = st.session_state.lang == "FR"

# ==========================================
# 侧边栏：家庭与多主题切换面板
# ==========================================
with st.sidebar:
    st.markdown(f"## {t_meta['icon']} {stats['island_name']}")
    st.caption(f"🏡 {stats['family_name']} · {t_meta[st.session_state.lang]}")

    st.session_state.lang = st.radio(
        "Langue / Sprache",
        options=["FR", "DE"],
        horizontal=True,
        index=0 if st.session_state.lang == "FR" else 1,
    )
    is_fr = st.session_state.lang == "FR"

    if len(families) > 1:
        fam_map = {f["id"]: f"🏡 {f['family_name']} ({f['island_name']})" for f in families}
        chosen_fam = st.selectbox(
            "Famille / Familie",
            options=fam_ids,
            index=fam_ids.index(st.session_state.active_family_id),
            format_func=lambda fid: fam_map[fid],
        )
        if chosen_fam != st.session_state.active_family_id:
            st.session_state.active_family_id = chosen_fam
            new_members = get_students_in_family(chosen_fam)
            st.session_state.active_student_id = new_members[0]["id"]
            st.session_state.parent_unlocked = False
            st.session_state.combo = 0
            st.rerun()

    role_choice = st.radio(
        "Mode / Modus",
        options=["student", "parent"],
        index=0 if st.session_state.user_role == "student" else 1,
        format_func=lambda r: (
            ("🎒 Espace Enfant" if is_fr else "🎒 Kinder-Modus")
            if r == "student"
            else ("👨‍👩‍👧 Espace Parent" if is_fr else "👨‍👩‍👧 Eltern-Modus")
            + (f" (🆘 {stats['open_sos']})" if stats["open_sos"] > 0 else "")
        ),
        horizontal=True,
    )
    if role_choice != st.session_state.user_role:
        st.session_state.user_role = role_choice
        st.rerun()

    st.divider()

    if st.session_state.user_role == "student":
        stu_map = {s["id"]: f"{s['avatar']} {s['username']}" for s in students_in_fam}
        chosen_stu = st.selectbox(
            "Joueur / Spieler",
            options=stu_ids,
            index=stu_ids.index(st.session_state.active_student_id),
            format_func=lambda sid_opt: stu_map[sid_opt],
        )
        if chosen_stu != st.session_state.active_student_id:
            st.session_state.active_student_id = chosen_stu
            st.session_state.combo = 0
            st.session_state.practice_feedback = None
            st.session_state.practice_answered = False
            st.rerun()

        lvl = get_level_info(stats["xp"], st.session_state.lang, active_theme)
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
            st.caption("👑 Niveau Max !" if is_fr else "👑 Max-Level!")

        col1, col2 = st.columns(2)
        col1.metric("⚡ XP", stats["xp"])
        col2.metric(f"{t_meta['currency_icon']} {t_meta['currency_FR'] if is_fr else t_meta['currency_DE']}", stats["coins"])

        col3, col4 = st.columns(2)
        col3.metric("🔥 Streak", f"{stats['streak']} j")
        col4.metric("💥 Combo", f"x{st.session_state.combo}")

        if stats["unread_sos_replies"] > 0:
            st.success(f"💬 Réponse SOS ({stats['unread_sos_replies']}) !" if is_fr else f"💬 SOS-Antwort ({stats['unread_sos_replies']})!")
        if stats["active_missions"] > 0:
            st.info(f"🎯 Missions : **{stats['active_missions']}**")
        if stats["pending_mistakes"] > 0:
            st.warning(f"📌 Erreurs : **{stats['pending_mistakes']}**")
    else:
        st.info(
            f"🏡 **{stats['family_name']}**\n\n"
            f"👶 Enfants : **{len(students_in_fam)}**\n\n"
            f"🆘 SOS ouverts : **{stats['open_sos']}**"
        )

# ==========================================
# 多页面导航
# ==========================================
if st.session_state.user_role == "parent":
    pages = [
        st.Page("views/parent.py", title="Console Familiale" if is_fr else "Eltern-Konsole", icon="👨‍👩‍👧"),
    ]
else:
    world_title = t_meta["world_FR"] if is_fr else t_meta["world_DE"]
    shop_title = t_meta["shop_FR"] if is_fr else t_meta["shop_DE"]
    pages = [
        st.Page("views/home.py", title=f"{world_title} & Quêtes" if is_fr else f"{world_title} & Quests", icon=t_meta["icon"]),
        st.Page("views/island.py", title=f"Thèmes & {shop_title}" if is_fr else f"Themen & {shop_title}", icon="🎨"),
        st.Page("views/practice.py", title="Entraînement" if is_fr else "Übung", icon="🎯"),
        st.Page("views/fun_math.py", title="Maths Magiques & Kangourou" if is_fr else "Mathe-Magie & Rätsel", icon="🎪"),
        st.Page("views/preview.py", title="Labo & Méthodes" if is_fr else "Labor & Methoden", icon="🧪"),
        st.Page("views/blitz.py", title="Défi Blitz 60s" if is_fr else "Blitz-Duell 60s", icon="⚡"),
        st.Page("views/exam.py", title="Sommatif /20" if is_fr else "Klassenarbeit /20", icon="📝"),
        st.Page("views/mistakes.py", title="Carnet d'erreurs" if is_fr else "Fehlerheft", icon="🔁"),
    ]

nav = st.navigation(pages)
nav.run()

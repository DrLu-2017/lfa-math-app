from datetime import datetime
import streamlit as st
from db import init_db, get_families, get_students_in_family, get_stats
from gamification import inject_custom_css, get_level_info
from themes import get_theme_meta
from views.portal import render_login_portal, render_onboarding_wizard

st.set_page_config(page_title="LFA Math Universe · 6e", page_icon="🏝️", layout="wide")


@st.cache_resource
def _ensure_db_initialized() -> bool:
    init_db()
    return True


_ensure_db_initialized()

if "lang" not in st.session_state:
    st.session_state.lang = "FR"
if "combo" not in st.session_state:
    st.session_state.combo = 0
if "auth_role" not in st.session_state:
    st.session_state.auth_role = None  # None | "student" | "parent"

families = get_families()
fam_ids = [f["id"] for f in families]
if "active_family_id" not in st.session_state or st.session_state.active_family_id not in fam_ids:
    st.session_state.active_family_id = fam_ids[0]

students_in_fam = get_students_in_family(st.session_state.active_family_id)
stu_ids = [s["id"] for s in students_in_fam]
if "active_student_id" not in st.session_state or st.session_state.active_student_id not in stu_ids:
    st.session_state.active_student_id = stu_ids[0]

# ==========================================
# 1. 未登录时：显示 Google 家庭风格登录大厅
# ==========================================
if st.session_state.auth_role is None:
    inject_custom_css("nook")
    render_login_portal(families=families, preloaded_members=students_in_fam)
    st.stop()

stats = get_stats(st.session_state.active_student_id)
is_fr = st.session_state.lang == "FR"

# ==========================================
# 2. 学生首次登录：显示角色创建与主题选择向导
# ==========================================
if st.session_state.auth_role == "student" and not stats["onboarded"]:
    preview_theme = st.session_state.get("onb_theme", stats.get("theme", "nook"))
    inject_custom_css(preview_theme)
    render_onboarding_wizard(stats["student_id"])
    st.stop()

active_theme = stats.get("theme", "nook") if st.session_state.auth_role == "student" else "nook"
inject_custom_css(active_theme)
t_meta = get_theme_meta(active_theme)

# ==========================================
# 2.5 家长暂停岛屿 / 夜间宵禁检查
# ==========================================
if st.session_state.auth_role == "student":
    now_hhmm = datetime.now().strftime("%H:%M")
    is_curfew_now = stats.get("curfew_enabled") and (now_hhmm >= stats.get("curfew_hour", "20:30") or now_hhmm < "06:30")
    if stats.get("island_paused") or is_curfew_now:
        with st.container(border=True):
            if stats.get("island_paused"):
                st.markdown(
                    f"## ⏸️ {'Pause demandée par Papa & Maman' if is_fr else 'Pause durch die Eltern'}\n"
                    f"{'Ton île est momentanément en pause. Repose-toi bien ou demande aux parents dans l\'Espace Parent !' if is_fr else 'Deine Insel macht gerade eine Pause!'}"
                )
            else:
                st.markdown(
                    f"## 🌙 {'Couvre-feu Numérique' if is_fr else 'Nachtruhe aktiv'} ({stats.get('curfew_hour')})\n"
                    f"{'Bonne nuit ! L\'île se repose jusqu\'à demain matin 06h30.' if is_fr else 'Gute Nacht! Deine Insel schläft bis morgen früh.'}"
                )
            if st.button("← " + ("Retour au Portail Familial" if is_fr else "Zurück zum Familien-Portal"), type="primary"):
                st.session_state.auth_role = None
                st.rerun()
        st.stop()

# ==========================================
# 3. 已登录后的侧边栏面板
# ==========================================
with st.sidebar:
    st.markdown(f"## {t_meta['icon']} {stats['island_name']}")
    st.caption(f"🏡 {stats['family_name']} · 🌐 {st.session_state.lang}")
    st.divider()

    if st.session_state.auth_role == "student":
        lvl = get_level_info(stats["xp"], st.session_state.lang, active_theme)
        st.markdown(f"### {stats['avatar']} {stats['username']}")
        st.caption(f"{t_meta['icon']} {t_meta[st.session_state.lang]}")
        st.markdown(
            f"**{lvl['icon']} Niv. {lvl['level']} — {lvl['title']}**"
            if is_fr
            else f"**{lvl['icon']} Lv. {lvl['level']} — {lvl['title']}**"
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

        if stats.get("pending_trades", 0) > 0:
            st.success(f"🤝 Échange en attente ({stats['pending_trades']}) !" if is_fr else f"🤝 Tauschangebot ({stats['pending_trades']})!")
        if stats["unread_sos_replies"] > 0:
            st.success(f"💬 Réponse SOS ({stats['unread_sos_replies']}) !" if is_fr else f"💬 SOS-Antwort ({stats['unread_sos_replies']})!")
        if stats["active_missions"] > 0:
            st.info(f"🎯 Missions : **{stats['active_missions']}**")
        if stats["pending_mistakes"] > 0:
            st.warning(f"📌 Erreurs : **{stats['pending_mistakes']}**")
    else:
        st.markdown("### 👨‍👩‍👧 " + ("Mode Parent" if is_fr else "Eltern-Modus"))
        st.info(
            f"🏡 **{stats['family_name']}**\n\n"
            f"👶 Enfants : **{len(students_in_fam)}**\n\n"
            f"🆘 SOS ouverts : **{stats['open_sos']}**"
        )

    st.divider()
    if st.button("🚪 " + ("Changer de compte / Quitter" if is_fr else "Konto wechseln / Abmelden"), use_container_width=True):
        st.session_state.auth_role = None
        st.session_state.parent_unlocked = False
        st.session_state.combo = 0
        st.session_state.practice_feedback = None
        st.session_state.practice_answered = False
        st.rerun()

# ==========================================
# 4. 多页面导航
# ==========================================
if st.session_state.auth_role == "parent":
    pages = [
        st.Page("views/parent.py", title="Console Familiale" if is_fr else "Eltern-Konsole", icon="👨‍👩‍👧"),
    ]
else:
    world_title = t_meta["world_FR"] if is_fr else t_meta["world_DE"]
    shop_title = t_meta["shop_FR"] if is_fr else t_meta["shop_DE"]
    pages = [
        st.Page("views/home.py", title=f"{world_title} & Quêtes" if is_fr else f"{world_title} & Quests", icon=t_meta["icon"]),
        st.Page("views/skill_tree.py", title="Arbre des Compétences" if is_fr else "Kompetenzbaum", icon="🌳"),
        st.Page("views/temple_percent.py", title="Temple des %" if is_fr else "Prozent-Tempel", icon="🏛️"),
        st.Page("views/atrium_game.py", title="Épreuve de l'Atrium" if is_fr else "Atrium-Prüfung", icon="🕯️"),
        st.Page("views/boss_battle.py", title="Combat de Boss" if is_fr else "Boss-Kampf", icon="⚔️"),
        st.Page("views/island.py", title=f"{world_title} & {shop_title}", icon="🛍️"),
        st.Page("views/practice.py", title="Entraînement" if is_fr else "Übung", icon="🎯"),
        st.Page("views/fun_math.py", title="Maths Magiques & Kangourou" if is_fr else "Mathe-Magie & Rätsel", icon="🎪"),
        st.Page("views/preview.py", title="Labo & Méthodes" if is_fr else "Labor & Methoden", icon="🧪"),
        st.Page("views/blitz.py", title="Défi Blitz 60s" if is_fr else "Blitz-Duell 60s", icon="⚡"),
        st.Page("views/exam.py", title="Sommatif /20" if is_fr else "Klassenarbeit /20", icon="📝"),
        st.Page("views/mistakes.py", title="Carnet d'erreurs" if is_fr else "Fehlerheft", icon="🔁"),
        st.Page("views/settings.py", title="Paramètres" if is_fr else "Einstellungen", icon="⚙️"),
    ]

nav = st.navigation(pages)
nav.run()

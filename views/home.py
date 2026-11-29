import random
import streamlit as st
from db import get_stats, get_topic_progress, add_xp
from curriculum import GLOSSARY
from gamification import get_level_info, get_badges

lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats()
progress = get_topic_progress()
lvl = get_level_info(stats["xp"], lang)

# 1. 顶部英雄横幅
st.markdown(
    f"""
    <div class="lfa-hero">
        <h2>{lvl['icon']} {'LFA Math Lab · iParcours 6e (Édition 2025)' if is_fr else 'LFA Math Lab · iParcours 6e (Ausgabe 2025)'}</h2>
        <p>{'Niveau' if is_fr else 'Level'} {lvl['level']} · <strong>{lvl['title']}</strong> &nbsp;|&nbsp; ⚡ {stats['xp']} XP &nbsp;|&nbsp; 🔥 {stats['streak']} {'jours' if is_fr else 'Tage'} &nbsp;|&nbsp; 📙 12 chapitres N·G·M·D</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 2. 成就徽章墙
with st.expander("🏅 " + ("Mes Badges & Succès" if is_fr else "Meine Abzeichen & Erfolge"), expanded=False):
    badges = get_badges(stats, progress, lang)
    cols = st.columns(3)
    for idx, b in enumerate(badges):
        cls = "unlocked" if b["unlocked"] else "locked"
        status_txt = "✅" if b["unlocked"] else "🔒"
        with cols[idx % 3]:
            st.markdown(
                f"""
                <div class="lfa-badge {cls}">
                    <div style="font-size:1.6rem;">{b['icon']}</div>
                    <div style="font-weight:700;">{status_txt} {b['name']}</div>
                    <div style="font-size:0.82rem; opacity:0.85;">{b['desc']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# 3. 法德双语术语消消乐小游戏
st.subheader("🎮 " + ("Mini-Jeu : Duo FR ↔ DE" if is_fr else "Mini-Spiel: Duo FR ↔ DE"))
st.caption(
    "Associe chaque terme français à son équivalent allemand pour gagner des XP !"
    if is_fr
    else "Verbinde jeden französischen Begriff mit dem deutschen Gegenstück und sammle XP!"
)


def _init_match_game():
    all_pairs = []
    for pairs in GLOSSARY.values():
        all_pairs.extend(list(pairs.items()))
    chosen = random.sample(all_pairs, 4)
    fr_list = [p[0] for p in chosen]
    de_list = [p[1] for p in chosen]
    random.shuffle(fr_list)
    random.shuffle(de_list)
    st.session_state.match_pairs = dict(chosen)
    st.session_state.match_fr = fr_list
    st.session_state.match_de = de_list
    st.session_state.match_sel_fr = None
    st.session_state.match_sel_de = None
    st.session_state.match_solved = set()
    st.session_state.match_bonus_given = False


if "match_pairs" not in st.session_state:
    _init_match_game()

col_fr, col_de = st.columns(2)
with col_fr:
    st.markdown("**🇫🇷 Français**")
    for fr_term in st.session_state.match_fr:
        solved = fr_term in st.session_state.match_solved
        selected = st.session_state.match_sel_fr == fr_term
        label = f"✅ {fr_term}" if solved else (f"👉 {fr_term}" if selected else fr_term)
        if st.button(
            label,
            key=f"m_fr_{fr_term}",
            disabled=solved,
            type="primary" if selected else "secondary",
            use_container_width=True,
        ):
            st.session_state.match_sel_fr = fr_term
            st.rerun()

with col_de:
    st.markdown("**🇩🇪 Deutsch**")
    for de_term in st.session_state.match_de:
        # 反查是否已解决
        solved = any(
            st.session_state.match_pairs[f] == de_term
            for f in st.session_state.match_solved
        )
        selected = st.session_state.match_sel_de == de_term
        label = f"✅ {de_term}" if solved else (f"👉 {de_term}" if selected else de_term)
        if st.button(
            label,
            key=f"m_de_{de_term}",
            disabled=solved,
            type="primary" if selected else "secondary",
            use_container_width=True,
        ):
            st.session_state.match_sel_de = de_term
            st.rerun()

# 判定配对结果
if st.session_state.match_sel_fr and st.session_state.match_sel_de:
    sel_fr = st.session_state.match_sel_fr
    sel_de = st.session_state.match_sel_de
    if st.session_state.match_pairs.get(sel_fr) == sel_de:
        st.session_state.match_solved.add(sel_fr)
        add_xp(5)
        st.toast("🎉 +5 XP ! " + ("Bonne paire !" if is_fr else "Richtiges Paar!"))
    else:
        st.toast("❌ " + ("Pas encore, réessaie !" if is_fr else "Leider falsch, versuch's nochmal!"))
    st.session_state.match_sel_fr = None
    st.session_state.match_sel_de = None
    st.rerun()

if len(st.session_state.match_solved) == 4:
    if not st.session_state.match_bonus_given:
        add_xp(10)
        st.session_state.match_bonus_given = True
        st.balloons()
    st.success("🏆 " + ("Bravo ! 4/4 paires trouvées (+10 XP bonus) !" if is_fr else "Super! Alle 4 Paare gefunden (+10 XP Bonus)!"))

if st.button("🔄 " + ("Nouvelle grille" if is_fr else "Neues Spiel"), key="reset_match"):
    _init_match_game()
    st.rerun()

st.divider()

# 4. 双语数学词典
st.subheader("📖 Glossaire Mathématique FR ↔ DE" if is_fr else "📖 Mathe-Glossar FR ↔ DE")
search = st.text_input("Rechercher un terme / Begriff suchen...", "")

for category, pairs in GLOSSARY.items():
    filtered = {
        fr: de for fr, de in pairs.items()
        if search.lower() in fr.lower() or search.lower() in de.lower()
    }
    if filtered:
        with st.expander(f"📂 {category}", expanded=bool(search)):
            for fr, de in filtered.items():
                col_a, col_b = st.columns(2)
                col_a.markdown(f"🇫🇷 **{fr}**")
                col_b.markdown(f"🇩🇪 **{de}**")

import random
import streamlit as st
from db import (
    get_stats,
    get_topic_progress,
    add_xp,
    update_profile,
    claim_daily_chest,
    get_parent_missions,
    claim_parent_mission,
    get_help_requests,
    mark_sos_replies_seen,
)
from curriculum import GLOSSARY, TOPICS
from gamification import (
    AVATARS,
    get_level_info,
    get_badges,
    render_island_html,
    get_villager_greeting,
)

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)
progress = get_topic_progress(sid)
lvl = get_level_info(stats["xp"], lang)

# 1. NookPhone 英雄横幅
st.markdown(
    f"""
    <div class="lfa-hero">
        <h2>{stats['avatar']} {stats['username']} · {lvl['icon']} {'Niv.' if is_fr else 'Lv.'} {lvl['level']} ({lvl['title']})</h2>
        <p>🏡 {stats['family_name']} &nbsp;|&nbsp; ⚡ <strong>{stats['xp']} XP</strong> &nbsp;|&nbsp; 🔔 <strong>{stats['coins']} {'Clochettes' if is_fr else 'Sternis'}</strong> &nbsp;|&nbsp; 🔥 <strong>{stats['streak']} {'jours' if is_fr else 'Tage'}</strong></p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 2. 动森小岛居民问候 + 实时岛屿全景
speaker, quote = get_villager_greeting(stats["inventory"], lang)
st.markdown(
    f'<div class="lfa-villager-bubble">💬 <strong>{speaker}</strong> : « {quote} »</div>',
    unsafe_allow_html=True,
)
st.markdown(
    render_island_html(
        stats["island_grid"],
        stats["island_name"],
        stats["username"],
        stats["avatar"],
        stats["inventory"],
    ),
    unsafe_allow_html=True,
)

# 修改当前学生户名与头像
with st.expander("✏️ " + ("Modifier mon pseudo & mon avatar" if is_fr else "Benutzername & Avatar ändern"), expanded=False):
    p_col1, p_col2, p_col3 = st.columns([2, 2, 1])
    with p_col1:
        new_name = st.text_input("Mon pseudo / Mein Name", value=stats["username"], max_chars=24, key=f"name_{sid}")
    with p_col2:
        cur_idx = AVATARS.index(stats["avatar"]) if stats["avatar"] in AVATARS else 0
        new_av = st.selectbox("Avatar", options=AVATARS, index=cur_idx, key=f"av_{sid}")
    with p_col3:
        st.write("")
        if st.button("💾 Enregistrer" if is_fr else "💾 Speichern", type="primary", use_container_width=True):
            update_profile(new_name, new_av, student_id=sid)
            st.toast("✅ Profil mis à jour !" if is_fr else "✅ Profil gespeichert!")
            st.rerun()

# 3. 家长回复的 SOS 通知区
resolved_sos = [r for r in get_help_requests(status="resolved", student_id=sid) if r["student_seen"] == 0]
if resolved_sos:
    with st.container(border=True):
        st.subheader("💬 " + ("Papa / Maman a répondu à ta demande d'aide !" if is_fr else "Antwort auf deine SOS-Frage!"))
        for r in resolved_sos:
            st.markdown(f"**📌 {r['prompt']}**")
            st.latex(r["latex_expr"])
            if r["parent_reply"]:
                st.success(f"💌 **Message des parents** : {r['parent_reply']}")
            st.info(f"📖 **Explication** : {r['explanation']}")
        if st.button("✅ " + ("Super, j'ai compris ! (Marquer comme lu)" if is_fr else "Verstanden! (Als gelesen markieren)"), type="primary"):
            mark_sos_replies_seen(student_id=sid)
            st.rerun()

# 4. 每日任务宝箱 (Quêtes Nook du Jour) + 家长专属任务
q_col1, q_col2 = st.columns(2)

with q_col1:
    with st.container(border=True):
        st.subheader("📜 " + ("Quêtes Nook du Jour" if is_fr else "Tages-Quests"))
        s_done = min(5, stats["daily_solved"])
        f_done = min(1, stats["daily_fun"])

        st.markdown(f"{'✅' if s_done >= 5 else '⏳'} **{'5 bonnes réponses en Entraînement' if is_fr else '5 richtige Aufgaben im Training'}** (`{s_done}/5`)")
        st.progress(s_done / 5)

        st.markdown(f"{'✅' if f_done >= 1 else '⏳'} **{'1 défi Maths Magiques / Kangourou' if is_fr else '1 Rätsel in Mathe-Magie'}** (`{f_done}/1`)")
        st.progress(f_done / 1)

        if stats["daily_claimed"]:
            st.success("🎁 " + ("Coffre du jour déjà ouvert ! Reviens demain !" if is_fr else "Tages-Truhe heute schon geöffnet!"))
        elif s_done >= 5 and f_done >= 1:
            if st.button("🎁 " + ("Ouvrir le Coffre (+35 XP & +20 🔔)" if is_fr else "Truhe öffnen (+35 XP & +20 🔔)"), type="primary", use_container_width=True):
                if claim_daily_chest(student_id=sid):
                    st.balloons()
                    st.rerun()
        else:
            st.caption("🎁 " + ("Termine les 2 quêtes pour débloquer +35 XP & +20 🔔 !" if is_fr else "Schließe beide Quests für +35 XP & +20 🔔 ab!"))

with q_col2:
    with st.container(border=True):
        st.subheader("🎯 " + ("Missions de Papa / Maman" if is_fr else "Eltern-Missionen"))
        missions = get_parent_missions(include_claimed=False, family_id=stats["family_id"], student_id=sid)
        if not missions:
            st.caption(
                "Aucune mission en cours. Tes parents peuvent t'en créer dans l'**Espace Parent** !"
                if is_fr
                else "Aktuell keine Eltern-Mission. Deine Eltern können im **Eltern-Bereich** eine erstellen!"
            )
        else:
            for m in missions:
                t_label = ("Tous chapitres" if is_fr else "Alle Kapitel") if m["topic"] == "all" else TOPICS.get(m["topic"], {}).get("code", m["topic"])
                who_lbl = "" if m["student_id"] == 0 else f" · {m.get('target_avatar', '')}{m.get('target_name', '')}"
                st.markdown(f"**🏅 {m['title']}** *({t_label}{who_lbl})*")
                st.progress(min(1.0, m["current_count"] / max(1, m["target_count"])))
                rew_str = f"⚡ +{m['reward_xp']} XP · +15 🔔" + (f" · 🎁 {m['reward_note']}" if m["reward_note"] else "")
                st.caption(f"{m['current_count']} / {m['target_count']} — {rew_str}")
                if m["completed"]:
                    if st.button(f"🏆 Réclamer : {m['title']}", key=f"claim_m_{sid}_{m['id']}", type="primary", use_container_width=True):
                        claim_parent_mission(m["id"], student_id=sid)
                        st.balloons()
                        st.rerun()

# 5. 成就徽章墙
with st.expander("🏅 " + ("Mes Badges de l'Île (8 badges)" if is_fr else "Meine Insel-Abzeichen (8)"), expanded=False):
    badges = get_badges(stats, progress, lang)
    cols = st.columns(4)
    for idx, b in enumerate(badges):
        cls = "unlocked" if b["unlocked"] else "locked"
        status_txt = "✅" if b["unlocked"] else "🔒"
        with cols[idx % 4]:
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

st.divider()

# 6. 法德双语术语消消乐小游戏
st.subheader("🎮 " + ("Mini-Jeu : Duo FR ↔ DE" if is_fr else "Mini-Spiel: Duo FR ↔ DE"))
st.caption(
    "Associe chaque terme français à son équivalent allemand pour gagner des XP et des Clochettes !"
    if is_fr
    else "Verbinde jeden französischen Begriff mit dem deutschen Gegenstück!"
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

if st.session_state.match_sel_fr and st.session_state.match_sel_de:
    sel_fr = st.session_state.match_sel_fr
    sel_de = st.session_state.match_sel_de
    if st.session_state.match_pairs.get(sel_fr) == sel_de:
        st.session_state.match_solved.add(sel_fr)
        add_xp(5, coins=2, student_id=sid)
        st.toast("🎉 +5 XP & +2 🔔 !")
    else:
        st.toast("❌ " + ("Pas encore, réessaie !" if is_fr else "Leider falsch, versuch's nochmal!"))
    st.session_state.match_sel_fr = None
    st.session_state.match_sel_de = None
    st.rerun()

if len(st.session_state.match_solved) == 4:
    if not st.session_state.match_bonus_given:
        add_xp(10, coins=5, student_id=sid)
        st.session_state.match_bonus_given = True
        st.balloons()
    st.success("🏆 " + ("Bravo ! 4/4 paires trouvées (+10 XP & +5 🔔) !" if is_fr else "Super! Alle 4 Paare gefunden (+10 XP & +5 🔔)!"))

if st.button("🔄 " + ("Nouvelle grille" if is_fr else "Neues Spiel"), key="reset_match"):
    _init_match_game()
    st.rerun()

st.divider()

# 7. 双语数学词典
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

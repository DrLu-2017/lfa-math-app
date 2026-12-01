import random
import streamlit as st
from db import (
    get_stats,
    get_topic_progress,
    add_xp,
    claim_daily_chest,
    get_parent_missions,
    claim_parent_mission,
    get_help_requests,
    mark_sos_replies_seen,
    get_family_leaderboard,
)
from curriculum import GLOSSARY, TOPICS
from gamification import (
    get_level_info,
    get_badges,
    render_island_html,
    get_villager_greeting,
)
from themes import get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)
theme_key = stats.get("theme", "nook")
t_meta = get_theme_meta(theme_key)
cur_icon = t_meta["currency_icon"]
cur_name = t_meta["currency_FR"] if is_fr else t_meta["currency_DE"]

progress = get_topic_progress(sid)
lvl = get_level_info(stats["xp"], lang, theme_key)

# ==========================================
# 1. Stitch 顶部英雄档案卡 + 右侧 3 枚彩色状态胶囊
# ==========================================
h_left, h_right = st.columns([2.3, 1.1])
with h_left:
    pct_bar = int(lvl["progress"] * 100)
    next_txt = (
        (f"+{lvl['xp_to_next']} XP → {lvl['next_title']}" if is_fr else f"+{lvl['xp_to_next']} XP → {lvl['next_title']}")
        if lvl["xp_to_next"] > 0
        else ("👑 Niveau Max !" if is_fr else "👑 Max-Level!")
    )
    is_light = theme_key == "nook"
    h_ink = "#1E293B" if is_light else "#FFFFFF"
    h_sub = "#475569" if is_light else "rgba(255,255,255,0.9)"
    st.markdown(
        f"""
        <div class="lfa-hero" style="margin-bottom:0;">
            <div style="display:flex;align-items:center;gap:16px;margin-bottom:0.85rem;">
                <div style="width:68px;height:68px;border-radius:50%;background:rgba(255,255,255,0.9);border:3px solid #FFFFFF;display:flex;align-items:center;justify-content:center;font-size:2.4rem;box-shadow:0 4px 10px rgba(0,0,0,0.08);">
                    {stats['avatar']}
                </div>
                <div>
                    <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                        <span style="font-size:1.55rem;font-weight:800;color:{h_ink};">{stats['username']}</span>
                        <span class="lfa-pill lfa-pill-sky">Bilingue FR • DE</span>
                        <span class="lfa-pill lfa-pill-mint">{lvl['icon']} Niv. {lvl['level']}</span>
                    </div>
                    <div style="font-size:0.95rem;font-weight:700;color:{h_sub};margin-top:2px;">
                        {t_meta['icon']} {t_meta[lang]} · {lvl['title']}
                    </div>
                </div>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:0.84rem;font-weight:700;color:{h_sub};margin-bottom:5px;">
                <span>XP : {stats['xp']}</span>
                <span>{next_txt}</span>
            </div>
            <div style="background:rgba(255,255,255,0.55);height:10px;border-radius:999px;overflow:hidden;">
                <div style="width:{max(8, pct_bar)}%;height:100%;background:linear-gradient(90deg,#135D3E,#52B788);border-radius:999px;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with h_right:
    st.markdown(
        f"""
        <div class="lfa-stat-stack">
            <div class="lfa-stat-pill" style="background:#FEF9E7;color:#854D0E;">
                <span>⚡ {stats['xp']} XP</span>
                <span style="font-size:0.74rem;opacity:0.85;">EXPÉRIENCE</span>
            </div>
            <div class="lfa-stat-pill" style="background:#FDF0E6;color:#9A3412;">
                <span>{cur_icon} {stats['coins']}</span>
                <span style="font-size:0.74rem;opacity:0.85;">{cur_name.upper()}</span>
            </div>
            <div class="lfa-stat-pill" style="background:#FEF3C7;color:#92400E;">
                <span>🔥 {stats['streak']} {'Jours' if is_fr else 'Tage'}</span>
                <span style="font-size:0.74rem;opacity:0.85;">SÉRIE</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# ==========================================
# 2. 同伴问候气泡 + Stitch 4×2 数学世界全景图
# ==========================================
speaker, quote = get_villager_greeting(stats["inventory"], lang, theme_key)
st.markdown(
    f'<div class="lfa-villager-bubble">💬 <strong>{speaker}</strong> : « {quote} »</div>',
    unsafe_allow_html=True,
)
st.markdown(
    render_island_html(
        stats["island_grid"],
        f"{stats['island_name']} · {t_meta['world_FR'] if is_fr else t_meta['world_DE']}",
        stats["username"],
        stats["avatar"],
        stats["inventory"],
        theme_key=theme_key,
        lang=lang,
    ),
    unsafe_allow_html=True,
)

# 3. 家庭排行榜速览 & 交换提醒
board = get_family_leaderboard(stats["family_id"])
if len(board) > 1:
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    rank_pills = " &nbsp;·&nbsp; ".join(
        f"{medals.get(e['rank'], '🏅')} #{e['rank']} {e['avatar']} **{e['username']}** (`{e['xp']} XP`)"
        for e in board[:4]
    )
    st.info(f"🏆 **{'Classement familial' if is_fr else 'Familien-Rangliste'}** : {rank_pills}")

if stats.get("pending_trades", 0) > 0:
    st.success(
        f"🤝 Tu as **{stats['pending_trades']} proposition(s) d'échange** en attente dans **{t_meta['world_FR']} & {t_meta['shop_FR']}** !"
        if is_fr
        else f"🤝 Du hast **{stats['pending_trades']} Tauschangebot(e)** im Laden-Tab!"
    )

# 4. 家长回复的 SOS 通知区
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

# ==========================================
# 5. Stitch 每日任务 + 家长任务双栏卡片
# ==========================================
q_col1, q_col2 = st.columns(2)

with q_col1:
    with st.container(border=True):
        s_done = min(5, stats["daily_solved"])
        f_done = min(1, stats["daily_fun"])
        ready_cnt = int(s_done >= 5) + int(f_done >= 1)
        st.markdown(
            f"""
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;">
                <span style="font-size:1.15rem;font-weight:800;color:#1E293B;">📜 {'Quêtes Quotidiennes' if is_fr else 'Tages-Quests'}</span>
                <span class="lfa-pill lfa-pill-amber">{ready_cnt}/2 {'Prêtes' if is_fr else 'Fertig'}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(f"{'✅' if s_done >= 5 else '⏳'} **{'5 bonnes réponses en Entraînement' if is_fr else '5 richtige Aufgaben im Training'}** (`{s_done}/5`)")
        st.progress(s_done / 5)

        st.markdown(f"{'✅' if f_done >= 1 else '⏳'} **{'1 défi Maths Magiques / Kangourou' if is_fr else '1 Rätsel in Mathe-Magie'}** (`{f_done}/1`)")
        st.progress(f_done / 1)

        if stats["daily_claimed"]:
            st.success("🎁 " + ("Coffre du jour déjà ouvert ! Reviens demain !" if is_fr else "Tages-Truhe heute schon geöffnet!"))
        elif s_done >= 5 and f_done >= 1:
            if st.button(f"🎁 Réclamer le Coffre (+35 XP & +20 {cur_icon})" if is_fr else f"🎁 Truhe öffnen (+35 XP & +20 {cur_icon})", type="primary", use_container_width=True):
                if claim_daily_chest(student_id=sid):
                    st.balloons()
                    st.rerun()
        else:
            st.caption(f"🎁 Termine les 2 quêtes pour débloquer +35 XP & +20 {cur_icon} !" if is_fr else f"🎁 Beide Quests lösen für +35 XP & +20 {cur_icon}!")

with q_col2:
    with st.container(border=True):
        missions = get_parent_missions(include_claimed=False, family_id=stats["family_id"], student_id=sid)
        st.markdown(
            f"""
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;">
                <span style="font-size:1.15rem;font-weight:800;color:#1E293B;">👨‍👩‍👧 {'Mission des Parents' if is_fr else 'Eltern-Missionen'}</span>
                <span class="lfa-pill lfa-pill-mint">{len(missions)} {'Active(s)' if is_fr else 'Aktiv'}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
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
                st.markdown(f"**🏅 « {m['title']} »** *({t_label}{who_lbl})*")
                st.progress(min(1.0, m["current_count"] / max(1, m["target_count"])))
                rew_str = f"⚡ +{m['reward_xp']} XP · +15 {cur_icon}" + (f" · 🎁 {m['reward_note']}" if m["reward_note"] else "")
                st.caption(f"{m['current_count']} / {m['target_count']} — {rew_str}")
                if m["completed"]:
                    if st.button(f"🏆 Réclamer : {m['title']}", key=f"claim_m_{sid}_{m['id']}", type="primary", use_container_width=True):
                        claim_parent_mission(m["id"], student_id=sid)
                        st.balloons()
                        st.rerun()

# 6. 成就徽章墙
with st.expander("🏅 " + ("Mes Badges d'Aventure (8 badges)" if is_fr else "Meine Abenteuer-Abzeichen (8)"), expanded=False):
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

# 7. 法德双语术语消消乐小游戏
st.subheader("🎮 " + ("Mini-Jeu : Duo FR ↔ DE" if is_fr else "Mini-Spiel: Duo FR ↔ DE"))
st.caption(
    f"Associe chaque terme français à son équivalent allemand pour gagner des XP et des {cur_name} !"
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
        st.toast(f"🎉 +5 XP & +2 {cur_icon} !")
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
    st.success(f"🏆 Bravo ! 4/4 paires trouvées (+10 XP & +5 {cur_icon}) !" if is_fr else f"🏆 Super! Alle 4 Paare gefunden (+10 XP & +5 {cur_icon})!")

if st.button("🔄 " + ("Nouvelle grille" if is_fr else "Neues Spiel"), key="reset_match"):
    _init_match_game()
    st.rerun()

st.divider()

# 8. 双语数学词典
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

st.markdown(
    """
    <div class="lfa-footer">
        <span>🟢 <strong>L'Île Mathématique</strong> · iParcours 6e (2025)</span>
        <span>Programme FR / DE · Sauvegardé automatiquement</span>
    </div>
    """,
    unsafe_allow_html=True,
)

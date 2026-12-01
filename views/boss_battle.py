import random
import re
import time
import streamlit as st
import streamlit.components.v1 as components
from curriculum import generate_question, check_answer, FICHES_METHODES
from db import add_xp, spend_coins, get_stats, record_topic_attempt, record_skill_attempt, log_activity, update_best_combo
from gamification import generate_mcq_choices, get_progressive_hints, get_level_info
from themes import get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)
theme_key = stats.get("theme", "nook")
t_meta = get_theme_meta(theme_key)
cur_icon = t_meta["currency_icon"]
cur_name = t_meta["currency_FR"] if is_fr else t_meta["currency_DE"]

MAX_BOSS_HP = 5000
MAX_HEARTS = 4


def _generate_boss_phase_q(phase: int, lang_code: str) -> dict:
    """3个Boss阶段对应不同深度：Phase 1 等值扩分 -> Phase 2 约分/通分 -> Phase 3 综合Boss题"""
    if phase == 1:
        return generate_question("n2_fractions", lang_code, subskill="frac_equiv")
    elif phase == 2:
        sk = random.choice(["frac_meme_den", "frac_simplif"])
        return generate_question("n5_fractions_ops", lang_code, subskill=sk)
    else:
        return generate_question("n5_fractions_ops", lang_code, subskill="frac_boss")


def _init_boss_state():
    st.session_state.boss_hp = MAX_BOSS_HP
    st.session_state.boss_hearts = MAX_HEARTS
    st.session_state.boss_phase = 1
    st.session_state.boss_combo = 0
    st.session_state.boss_max_combo = 0
    st.session_state.boss_shots = 0
    st.session_state.boss_hits = 0
    st.session_state.boss_start_time = time.time()
    st.session_state.boss_elapsed_sec = 0
    st.session_state.boss_history = []
    st.session_state.boss_feedback = None
    st.session_state.boss_victory = False
    st.session_state.boss_defeat = False
    st.session_state.boss_eliminated = []
    st.session_state.boss_reveal_hint = False
    st.session_state.boss_show_pad = False
    st.session_state.boss_show_replay = False
    st.session_state.boss_shared_family = False
    q = _generate_boss_phase_q(1, lang)
    st.session_state.boss_q = q
    st.session_state.boss_choices = generate_mcq_choices(q["answer"])


if "boss_hp" not in st.session_state or st.session_state.get("boss_sid") != sid:
    st.session_state.boss_sid = sid
    _init_boss_state()

boss_hp = st.session_state.boss_hp
hearts = st.session_state.boss_hearts
phase = st.session_state.boss_phase
q = st.session_state.boss_q
choices = st.session_state.boss_choices

# ==========================================
# 1. VICTORY & LOOT CELEBRATION (对齐第6张 Stitch 胜利结算图)
# ==========================================
if st.session_state.boss_victory:
    st.balloons()
    lvl = get_level_info(stats["xp"], lang, theme_key)
    pct_lvl = int(lvl["progress"] * 100)
    elapsed_s = max(1, int(st.session_state.get("boss_elapsed_sec", 60)))
    el_min, el_sec = divmod(elapsed_s, 60)
    time_txt = f"{el_min} min {el_sec:02d}s" if el_min > 0 else f"{el_sec}s"
    shots = max(1, st.session_state.get("boss_shots", 3))
    hits = st.session_state.get("boss_hits", 3)
    acc_pct = min(100, round((hits / shots) * 100))
    max_combo = st.session_state.get("boss_max_combo", 3)

    if acc_pct == 100:
        rank_letter, rank_sub = "Rang S", ("100% Précision sans faute !" if is_fr else "100% Fehlerfrei!")
        stars_earned = 3
    elif acc_pct >= 75:
        rank_letter, rank_sub = "Rang A", (f"{acc_pct}% Précision solide !" if is_fr else f"{acc_pct}% Starke Leistung!")
        stars_earned = 3
    else:
        rank_letter, rank_sub = "Rang B", (f"{acc_pct}% Précision !" if is_fr else f"{acc_pct}% Geschafft!")
        stars_earned = 2

    star_badges = "".join(
        f'<span style="display:inline-flex;width:{"56px" if i==1 else "44px"};height:{"56px" if i==1 else "44px"};border-radius:50%;background:{"linear-gradient(135deg,#FCD34D,#D97706)" if i < stars_earned else "#E5D9C8"};color:white;align-items:center;justify-content:center;font-size:{"1.8rem" if i==1 else "1.35rem"};box-shadow:0 6px 14px rgba(217,119,6,0.28);margin:0 6px;">★</span>'
        for i in range(3)
    )

    st.markdown(
        f"""
        <div style="text-align:center;margin-bottom:1.1rem;">
            <div style="margin-bottom:0.55rem;">
                <span class="lfa-pill lfa-pill-sky">✨ {'COMBAT DE BOSS TERMINÉ • 6E / 6. KLASSE' if is_fr else 'BOSS-KAMPF BEENDET • 6. KLASSE'}</span>
                <span class="lfa-pill lfa-pill-amber">🏆 {'Boss Dépassé !' if is_fr else 'Boss Besiegt!'}</span>
            </div>
            <div style="display:inline-block;background:linear-gradient(135deg,#FFF8F5,#FFEADD);border:2px solid #FFDCC5;border-radius:26px;padding:1.1rem 2.4rem;box-shadow:0 8px 24px rgba(71,41,18,0.08);margin-bottom:0.85rem;">
                <div style="font-size:1.1rem;margin-bottom:4px;">🍃 🏅 🍃</div>
                <div style="font-size:2rem;font-weight:900;color:#0F5238;line-height:1.15;">{'Victoire Épique !' if is_fr else 'Epischer Sieg!'}</div>
                <div style="font-size:0.9rem;color:#663F00;font-weight:700;margin-top:4px;">
                    {'Le Grand Gardien des Chênes est apaisé' if is_fr else 'Der Uralte Eichen-Boss ist besänftigt'}
                </div>
            </div>
            <div style="margin-bottom:0.65rem;">{star_badges}</div>
            <div>
                <span style="display:inline-flex;align-items:center;gap:8px;background:#FFFFFF;border:2px solid #92F7C3;border-radius:999px;padding:0.35rem 1.1rem;box-shadow:0 4px 12px rgba(15,82,56,0.08);">
                    <span style="background:#0F5238;color:#FFFFFF;padding:2px 10px;border-radius:999px;font-weight:900;font-size:0.85rem;">{rank_letter}</span>
                    <strong style="color:#0F5238;font-size:0.92rem;">{'Maître des Fractions / Bruchmeister' if is_fr else 'Bruchmeister'}</strong>
                    <span style="color:#64748B;font-size:0.82rem;">• {rank_sub}</span>
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    vic_l, vic_r = st.columns([1.45, 1])

    with vic_l:
        # 1) 等级提升 & 战斗统计卡
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                    <div>
                        <span class="lfa-pill lfa-pill-mint">🎖️ {'NIVEAU & PROGRESSION' if is_fr else 'LEVEL & FORTSCHRITT'}</span>
                        <div style="font-size:1.22rem;font-weight:800;color:#1E293B;margin-top:4px;">
                            {stats['avatar']} {stats['username']} · {lvl['icon']} Niv. {lvl['level']} ({lvl['title']})
                        </div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:1.35rem;font-weight:900;color:#0F5238;">+300 XP</div>
                        <div style="font-size:0.74rem;color:#64748B;font-weight:700;">Bonus Boss Triomphal</div>
                    </div>
                </div>
                <div style="background:#E5D9C8;height:10px;border-radius:999px;overflow:hidden;margin-bottom:6px;">
                    <div style="width:{max(8, pct_lvl)}%;height:100%;background:linear-gradient(90deg,#0F5238,#52B788);border-radius:999px;"></div>
                </div>
                <div style="display:flex;justify-content:space-between;font-size:0.78rem;font-weight:700;color:#64748B;margin-bottom:10px;">
                    <span>XP Total : {stats['xp']}</span>
                    <span style="color:#0F5238;">{f'+{lvl["xp_to_next"]} XP → {lvl["next_title"]}' if lvl['xp_to_next'] > 0 else '👑 Niveau Max !'}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st1, st2, st3 = st.columns(3)
            for sc, s_ico, s_lbl, s_val, s_sub in [
                (st1, "⏱️", "Temps", time_txt, "Zeitaufwand"),
                (st2, "🔥", "Combo Max", f"x{max_combo} Série", "Max. Serie"),
                (st3, "🎯", "Précision", f"{hits} / {shots}", f"{acc_pct}% Richtig"),
            ]:
                with sc:
                    st.markdown(
                        f"""
                        <div style="background:#FAF3EB;border-radius:14px;padding:0.65rem;text-align:center;">
                            <div style="font-size:0.76rem;color:#64748B;font-weight:700;">{s_ico} {s_lbl}</div>
                            <div style="font-size:1.15rem;font-weight:800;color:#1E293B;margin:2px 0;">{s_val}</div>
                            <div style="font-size:0.7rem;color:#64748B;">{s_sub}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        # 2) Coffre Magique Ouvert (4个战利品槽)
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                    <div>
                        <div style="font-size:1.1rem;font-weight:800;color:#1E293B;">🎁 {'Coffre Magique Ouvert / Siegestruhe' if is_fr else 'Siegestruhe Geöffnet'}</div>
                        <div style="font-size:0.78rem;color:#64748B;">{'Le Gardien a offert ses trésors sylvestres à l\'aventurier !' if is_fr else 'Der Wächter teilt seine Schätze mit dir!'}</div>
                    </div>
                    <span class="lfa-pill lfa-pill-amber">4 Nouveaux Lots</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            l1, l2 = st.columns(2)
            loot_cards = [
                (l1, "⚡", "Expérience Étoilée", "+300 XP", f"Total : {stats['xp']} XP", "#FEF9E7", "#854D0E"),
                (l2, cur_icon, cur_name, "+80", f"Total : {stats['coins']} {cur_icon} en banque", "#FDF0E6", "#9A3412"),
                (l1, "🧪", "Potion d'Énergie", "Rare", "Rechargée pour le prochain défi", "#ECFDF5", "#065F46"),
                (l2, "🎮", "Bonus Famille", "+15 min", "Partageable à Papa & Maman", "#F0F9FF", "#075985"),
            ]
            for col_t, ico, title, gain, sub, bg, fg in loot_cards:
                with col_t:
                    st.markdown(
                        f"""
                        <div style="background:{bg};border-radius:14px;padding:0.7rem 0.85rem;margin-bottom:8px;border:1px solid rgba(0,0,0,0.05);">
                            <div style="display:flex;justify-content:space-between;align-items:center;">
                                <strong style="color:#1E293B;font-size:0.9rem;">{ico} {title}</strong>
                                <strong style="color:{fg};font-size:0.95rem;">{gain}</strong>
                            </div>
                            <div style="font-size:0.75rem;color:#475569;margin-top:2px;">{sub}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    with vic_r:
        # 3) Nouveau Badge Obtenu
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="text-align:center;padding:0.4rem 0;">
                    <span class="lfa-pill lfa-pill-mint">✅ {'NOUVEAU BADGE OBTENU !' if is_fr else 'NEUES ABZEICHEN!'}</span>
                    <div style="width:86px;height:86px;border-radius:50%;background:linear-gradient(135deg,#0F5238,#2D6A4F);color:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;margin:0.8rem auto 0.5rem auto;border:4px solid #92F7C3;box-shadow:0 6px 16px rgba(15,82,56,0.22);">
                        <span style="font-size:1.7rem;">🛡️</span>
                        <span style="font-size:0.7rem;font-weight:800;">1/2 = 2/4</span>
                    </div>
                    <div style="font-size:1.18rem;font-weight:800;color:#1E293B;">{'Protecteur de la Canopée' if is_fr else 'Hüter des Blätterdachs'}</div>
                    <div style="font-size:0.8rem;color:#0F5238;font-weight:700;margin-bottom:6px;">Boss #01 · Bois des Fractions</div>
                    <p style="font-size:0.8rem;color:#64748B;margin-bottom:8px;">
                        « {'Décerné pour avoir maîtrisé les fractions et apaisé le Grand Chêne.' if is_fr else 'Für das Meistern der Bruchrechnung verliehen.'} »
                    </p>
                    <div>
                        <span class="lfa-pill lfa-pill-amber">Fractions Équivalentes</span>
                        <span class="lfa-pill lfa-pill-amber">Dénominateur Commun</span>
                        <span class="lfa-pill lfa-pill-amber">Simplification</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # 4) Nouvelle Île Débloquée (离线 SVG 天空神庙插画)
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                    <span class="lfa-pill lfa-pill-mint">🔓 {'Nouvelle Zone Débloquée !' if is_fr else 'Neues Gebiet Frei!'}</span>
                    <span style="font-size:0.74rem;color:#0F5238;font-weight:700;">Accès Libre</span>
                </div>
                <div style="font-size:1.12rem;font-weight:800;color:#1E293B;">🏛️ {'Le Temple des Pourcentages' if is_fr else 'Der Prozent-Tempel'}</div>
                <div style="font-size:0.78rem;color:#64748B;margin-bottom:8px;">Proportionnalité & Pourcentages · D2–D3</div>
                <div style="border-radius:16px;overflow:hidden;background:linear-gradient(180deg,#BAE6FD 0%,#FEF3C7 100%);padding:0.6rem;text-align:center;border:1px solid #E2E8F0;">
                    <svg viewBox="0 0 260 110" style="width:100%;height:105px;display:block;">
                        <ellipse cx="130" cy="88" rx="95" ry="18" fill="#86EFAC"/>
                        <path d="M55 82 L205 82 L180 104 L80 104 Z" fill="#D97706" opacity="0.7"/>
                        <rect x="82" y="42" width="96" height="40" rx="6" fill="#FFF8F5" stroke="#D97706" stroke-width="2"/>
                        <polygon points="74,44 130,14 186,44" fill="#F59E0B" stroke="#92400E" stroke-width="2"/>
                        <text x="130" y="68" text-anchor="middle" font-size="22" font-weight="900" fill="#0F5238">%</text>
                        <circle cx="42" cy="28" r="10" fill="#FFFFFF" opacity="0.8"/>
                        <circle cx="220" cy="24" r="12" fill="#FFFFFF" opacity="0.8"/>
                    </svg>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.write("")

    # 底部 4 个行动按钮栏
    ac1, ac2, ac3, ac4 = st.columns(4)
    if ac1.button("🔍 " + ("Revoir les Calculs" if is_fr else "Rechenwege ansehen"), use_container_width=True):
        st.session_state.boss_show_replay = not st.session_state.get("boss_show_replay", False)
        st.rerun()

    if ac2.button(
        ("✅ Partagé aux Parents !" if st.session_state.get("boss_shared_family") else "📣 Partager au Portail Famille"),
        disabled=st.session_state.get("boss_shared_family", False),
        use_container_width=True,
    ):
        log_activity(
            sid,
            "boss_bonus",
            "n5_fractions_ops",
            f"🏆 Victoire Boss ({rank_letter}) — Demande Bonus +15 min",
            f"Précision {acc_pct}% ({hits}/{shots}), Combo x{max_combo}",
            minutes=5,
        )
        st.session_state.boss_shared_family = True
        st.toast("📣 Bravo ! Le résultat et le bonus +15 min ont été transmis à Papa & Maman !")
        st.rerun()

    if ac3.button("🏠 " + ("Retourner au QG de l'Île" if is_fr else "Zurück zum Insel-HQ"), use_container_width=True):
        _init_boss_state()
        st.switch_page("views/home.py")

    if ac4.button("🏛️ " + ("Explorer le Temple (%)" if is_fr else "Prozent-Tempel starten"), type="primary", use_container_width=True):
        _init_boss_state()
        st.session_state.selected_topic = "d2_d3_probas_prop"
        st.session_state.selected_subskill = None
        st.session_state.selected_subskill_label = None
        st.switch_page("views/temple_percent.py")

    # 展开回看本次战斗的所有题目与解析
    if st.session_state.get("boss_show_replay"):
        with st.expander("📖 Replay : Calculs du Combat", expanded=True):
            for idx, (ph_n, hq, h_ans, h_ok) in enumerate(st.session_state.get("boss_history", [])):
                st.markdown(f"**{'✅' if h_ok else '❌'} Tour {idx + 1} (Phase {ph_n})** — Ta réponse : `{h_ans}`")
                st.latex(hq["latex"])
                st.caption(hq["explanation"])
    st.stop()


# ==========================================
# 2. TOP COMBAT STATUS HUD (战斗进行中)
# ==========================================
hp_pct = max(0, min(100, round((boss_hp / MAX_BOSS_HP) * 100)))
hearts_html = "".join("❤️" for _ in range(hearts)) + "".join("🖤" for _ in range(MAX_HEARTS - hearts))
phase_titles = {
    1: ("Phase 1 / 3 • Équivalences !" if is_fr else "Phase 1 / 3 • Gleichwertig!"),
    2: ("Phase 2 / 3 • Dénominateurs !" if is_fr else "Phase 2 / 3 • Nenner!"),
    3: ("Phase 3 / 3 • Coup Final !" if is_fr else "Phase 3 / 3 • Finaler Schlag!"),
}

hud_l, hud_c, hud_r = st.columns([1.2, 2.3, 1.3])
with hud_l:
    if st.button("← " + ("Quitter le combat" if is_fr else "Kampf verlassen"), use_container_width=True):
        st.switch_page("views/skill_tree.py")
    st.caption("🌲 Bois des Fractions • Bruch-Wald")

with hud_c:
    st.markdown(
        f"""
        <div style="background:#FFF1E9;border:2px solid #FFDCC5;border-radius:20px;padding:0.75rem 1rem;box-shadow:0 4px 12px rgba(71,41,18,0.06);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:6px;">
                <div>
                    <strong style="font-size:1.1rem;color:#2E1502;">🌲 {'Le Grand Gardien des Chênes' if is_fr else 'Der Uralte Eichen-Boss'}</strong>
                </div>
                <span style="background:#865400;color:#FFD29E;padding:3px 10px;border-radius:999px;font-size:0.76rem;font-weight:800;">
                    {phase_titles.get(phase, '')}
                </span>
            </div>
            <div style="background:#FFDCC5;height:24px;border-radius:999px;padding:3px;position:relative;overflow:hidden;">
                <div style="width:{hp_pct}%;height:100%;background:linear-gradient(90deg,#0F5238,#2D6A4F);border-radius:999px;transition:width 0.5s ease;"></div>
                <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:0.78rem;font-weight:800;color:{'#FFFFFF' if hp_pct > 55 else '#2E1502'};">
                    🛡️ {boss_hp:,} / {MAX_BOSS_HP:,} PV ({hp_pct}%)
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with hud_r:
    st.markdown(
        f"""
        <div style="background:#FFEADD;border-radius:18px;padding:0.65rem 0.9rem;border:1px solid #FFDCC5;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:1.05rem;">{hearts_html}</span>
                <span style="background:#FFFFFF;padding:2px 9px;border-radius:999px;font-size:0.82rem;font-weight:800;color:#663F00;">
                    {cur_icon} {stats['coins']}
                </span>
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-top:4px;font-size:0.76rem;font-weight:800;">
                <span style="color:#404943;">{hearts}/{MAX_HEARTS} Cœurs</span>
                <span style="color:#865400;">🔥 COMBO x{st.session_state.boss_combo}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# ==========================================
# 3. 战败界面
# ==========================================
if st.session_state.boss_defeat:
    with st.container(border=True):
        st.markdown(
            f"""
            <div style="text-align:center;padding:1.4rem 1rem;">
                <div style="font-size:3.2rem;">🛡️🌿</div>
                <h2 style="color:#865400;font-weight:800;">{'Retraite stratégique !' if is_fr else 'Strategischer Rückzug!'}</h2>
                <p style="color:#404943;">
                    {'Plus de cœurs pour ce tour, mais le Prof. Hibou croit en toi ! Réessaie tout de suite !' if is_fr else 'Keine Herzen mehr für diese Runde — versuch es gleich noch einmal!'}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        dc1, dc2 = st.columns(2)
        if dc1.button("🔄 Recommencer le Combat" if is_fr else "🔄 Kampf neu starten", type="primary", use_container_width=True):
            _init_boss_state()
            st.rerun()
        if dc2.button("🌳 Réviser dans l'Arbre" if is_fr else "🌳 Im Baum üben", use_container_width=True):
            _init_boss_state()
            st.switch_page("views/skill_tree.py")
    st.stop()


# ==========================================
# 4. BATTLE ARENA
# ==========================================
arena_l, arena_r = st.columns([1.85, 1])

with arena_l:
    with st.container(border=True):
        st.markdown(
            f"""
            <div style="display:flex;align-items:flex-start;gap:14px;background:#FFF1E9;padding:0.9rem 1.1rem;border-radius:16px;margin-bottom:1rem;">
                <div style="width:48px;height:48px;border-radius:50%;background:#2D6A4F;color:#A8E7C5;display:flex;align-items:center;justify-content:center;font-size:1.6rem;flex-shrink:0;">
                    🌲
                </div>
                <div>
                    <div style="font-size:0.84rem;font-weight:800;color:#0F5238;margin-bottom:2px;">
                        {'Le Gardien Sylvestre parle :' if is_fr else 'Der Wald-Wächter spricht:'}
                    </div>
                    <div style="font-size:1.02rem;font-weight:700;color:#2E1502;line-height:1.35;">
                        {q['prompt']}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        b_art, b_scale = st.columns([1, 1.35])
        with b_art:
            st.markdown(
                f"""
                <div style="background:linear-gradient(180deg,#FFE3D1 0%,#92F7C3 100%);border-radius:20px;padding:1rem;text-align:center;border:2px solid #FFDCC5;">
                    <svg viewBox="0 0 180 170" style="width:160px;height:150px;margin:0 auto;display:block;">
                        <circle cx="90" cy="70" r="56" fill="#2D6A4F"/>
                        <circle cx="52" cy="60" r="34" fill="#0F5238"/>
                        <circle cx="128" cy="60" r="34" fill="#0F5238"/>
                        <circle cx="90" cy="40" r="36" fill="#52B788"/>
                        <rect x="64" y="88" width="52" height="66" rx="14" fill="#663F00"/>
                        <circle cx="78" cy="110" r="7" fill="#92F7C3"/>
                        <circle cx="102" cy="110" r="7" fill="#92F7C3"/>
                        <circle cx="78" cy="110" r="3" fill="#0F5238"/>
                        <circle cx="102" cy="110" r="3" fill="#0F5238"/>
                        <path d="M80 128 Q90 135 100 128" stroke="#FFDDB8" stroke-width="3" fill="none" stroke-linecap="round"/>
                        <circle cx="42" cy="36" r="4" fill="#FFB95F"/>
                        <circle cx="142" cy="44" r="5" fill="#FFB95F"/>
                        <circle cx="130" cy="24" r="3" fill="#FFFFFF"/>
                    </svg>
                    <div style="background:rgba(255,255,255,0.92);border-radius:12px;padding:4px 10px;margin-top:6px;display:flex;justify-content:space-between;font-size:0.78rem;font-weight:800;color:#0F5238;">
                        <span>🛡️ Bouclier Végétal</span>
                        <span style="color:#865400;">Phase {phase}/3</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with b_scale:
            st.markdown(
                """
                <div style="background:#FFF1E9;border-radius:18px;padding:0.9rem 1rem;border:1px solid #FFDCC5;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                        <span style="font-size:0.86rem;font-weight:800;color:#2E1502;">⚖️ Balance des Branches / Ast-Waage</span>
                        <span class="lfa-pill lfa-pill-mint">Équation</span>
                    </div>
                """,
                unsafe_allow_html=True,
            )
            st.latex(q["latex"])
            frac_m = re.search(r"\\frac\{(\d+)\}\{(\d+)\}", q["latex"])
            if frac_m:
                fn, fd = int(frac_m.group(1)), max(1, int(frac_m.group(2)))
                pct_fill = min(100, round((fn / fd) * 100))
                st.markdown(
                    f"""
                    <div style="display:flex;align-items:center;justify-content:space-around;background:#FFFFFF;border-radius:14px;padding:0.7rem;margin-top:4px;">
                        <div style="text-align:center;">
                            <div style="width:62px;height:62px;border-radius:50%;background:conic-gradient(#0F5238 {pct_fill}%, #FFE3D1 0);display:flex;align-items:center;justify-content:center;margin:0 auto;">
                                <div style="width:42px;height:42px;border-radius:50%;background:#FFFFFF;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:0.85rem;color:#0F5238;">
                                    {fn}/{fd}
                                </div>
                            </div>
                            <div style="font-size:0.72rem;font-weight:700;color:#404943;margin-top:4px;">Branche A</div>
                        </div>
                        <div style="font-size:1.5rem;font-weight:900;color:#865400;">=</div>
                        <div style="text-align:center;">
                            <div style="width:62px;height:62px;border-radius:50%;background:#FFDDb844;border:2px dashed #FFB95F;display:flex;align-items:center;justify-content:center;margin:0 auto;font-weight:900;font-size:1.1rem;color:#663F00;">
                                ?
                            </div>
                            <div style="font-size:0.72rem;font-weight:700;color:#404943;margin-top:4px;">Attaque</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            st.markdown("</div>", unsafe_allow_html=True)

with arena_r:
    with st.container(border=True):
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
                <div style="width:44px;height:44px;border-radius:50%;background:#92F7C3;display:flex;align-items:center;justify-content:center;font-size:1.6rem;">🦉</div>
                <div>
                    <div style="font-size:1.05rem;font-weight:800;color:#2E1502;">Prof. Hibou</div>
                    <div style="font-size:0.75rem;font-weight:700;color:#006C48;">Eulen-Gelehrter • Conseiller</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        hint1, hint2 = get_progressive_hints(q, FICHES_METHODES[q["topic"]][lang], lang)
        st.info("💡 " + hint1)
        if st.session_state.boss_reveal_hint:
            st.warning(hint2)

    with st.container(border=True):
        st.markdown("**🎒 Sacoche Sylvestre / Vorräte**")
        bg1, bg2 = st.columns(2)
        if bg1.button(
            f"🧪 50/50 (15 {cur_icon})",
            disabled=bool(st.session_state.boss_eliminated) or stats["coins"] < 15,
            use_container_width=True,
        ):
            if spend_coins(sid, 15):
                wrong_opts = [c for c in choices if not check_answer(c, q["answer"])[0]]
                st.session_state.boss_eliminated = random.sample(wrong_opts, min(2, len(wrong_opts)))
                st.toast("🧪 Potion utilisée ! 2 mauvais sorts éliminés !")
                st.rerun()

        if bg2.button(
            f"📜 Indice (10 {cur_icon})",
            disabled=st.session_state.boss_reveal_hint or stats["coins"] < 10,
            use_container_width=True,
        ):
            if spend_coins(sid, 10):
                st.session_state.boss_reveal_hint = True
                st.toast("📜 Prof. Hibou révèle la piste !")
                st.rerun()

        bg3, bg4 = st.columns(2)
        if bg3.button(
            f"🛡️ +1 ❤️ (20 {cur_icon})",
            disabled=hearts >= MAX_HEARTS or stats["coins"] < 20,
            use_container_width=True,
        ):
            if spend_coins(sid, 20):
                st.session_state.boss_hearts = min(MAX_HEARTS, hearts + 1)
                st.toast("🛡️ Sève protectrice ! +1 ❤️ !")
                st.rerun()

        if bg4.button("✏️ Ardoise Stylus", use_container_width=True):
            st.session_state.boss_show_pad = not st.session_state.boss_show_pad
            st.rerun()

if st.session_state.boss_show_pad:
    with st.container(border=True):
        st.markdown("**✏️ Ardoise de Calcul / Notizblock (Stylet iPad / Doigt / Souris)**")
        components.html(
            """
            <div style="font-family:sans-serif;">
              <canvas id="pad" width="760" height="190" style="width:100%;height:190px;background:#FFF8F5;border:2px dashed #FFB95F;border-radius:14px;touch-action:none;cursor:crosshair;"></canvas>
              <div style="margin-top:6px;display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:12px;color:#404943;">Astuce : utilise l'ardoise pour tes multiplications croisées !</span>
                <button onclick="ctx.clearRect(0,0,c.width,c.height)" style="padding:5px 12px;border-radius:999px;border:1px solid #BFC9C1;background:#FFEADD;font-weight:700;cursor:pointer;">Effacer / Löschen</button>
              </div>
            </div>
            <script>
              const c = document.getElementById('pad');
              const ctx = c.getContext('2d');
              ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.strokeStyle = '#0F5238';
              let drawing = false;
              const pos = (e) => {
                const r = c.getBoundingClientRect();
                const t = e.touches ? e.touches[0] : e;
                return { x: (t.clientX - r.left) * (c.width / r.width), y: (t.clientY - r.top) * (c.height / r.height) };
              };
              const start = (e) => { drawing = true; const p = pos(e); ctx.beginPath(); ctx.moveTo(p.x, p.y); e.preventDefault(); };
              const move = (e) => { if (!drawing) return; const p = pos(e); ctx.lineTo(p.x, p.y); ctx.stroke(); e.preventDefault(); };
              const stop = () => { drawing = false; };
              c.addEventListener('mousedown', start); c.addEventListener('mousemove', move); window.addEventListener('mouseup', stop);
              c.addEventListener('touchstart', start, {passive:false}); c.addEventListener('touchmove', move, {passive:false}); c.addEventListener('touchend', stop);
            </script>
            """,
            height=245,
        )

# ==========================================
# 5. ACTION COMMAND CONSOLE
# ==========================================
with st.container(border=True):
    st.markdown(
        """
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;">
            <span style="font-size:1.12rem;font-weight:800;color:#2E1502;">⚔️ Choisis ton Attaque Mathématique <span style="color:#404943;font-weight:500;">/ Wähle deine Attacke</span></span>
            <span class="lfa-pill lfa-pill-mint">👆 Tactile iPad optimisé</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    spell_styles = [
        ("🔮", "Sort de Sève" if is_fr else "Saft-Zauber"),
        ("⚡", "Coup Critique" if is_fr else "Kritischer Treffer"),
        ("🍃", "Lame de Feuille" if is_fr else "Blattklinge"),
        ("✨", "Éclat Solaire" if is_fr else "Sonnenstrahl"),
    ]

    c1, c2 = st.columns(2)
    for idx, ch in enumerate(choices):
        s_icon, s_name = spell_styles[idx % len(spell_styles)]
        is_elim = ch in st.session_state.boss_eliminated
        with (c1 if idx % 2 == 0 else c2):
            btn_txt = f"💨 ({ch})" if is_elim else f"{s_icon} {s_name} :  {ch}"
            if st.button(
                btn_txt,
                key=f"boss_atk_{phase}_{boss_hp}_{idx}_{ch}",
                disabled=is_elim,
                use_container_width=True,
            ):
                ok, _ = check_answer(ch, q["answer"])
                st.session_state.boss_shots = st.session_state.get("boss_shots", 0) + 1
                st.session_state.boss_history.append((phase, q, ch, ok))
                record_topic_attempt(q["topic"], ok, student_id=sid)
                record_skill_attempt("frac_boss", ok, student_id=sid)

                if ok:
                    st.session_state.boss_hits = st.session_state.get("boss_hits", 0) + 1
                    st.session_state.boss_combo += 1
                    st.session_state.boss_max_combo = max(st.session_state.get("boss_max_combo", 0), st.session_state.boss_combo)
                    update_best_combo(st.session_state.boss_combo, student_id=sid)
                    dmg = 1700 if phase < 3 else boss_hp
                    new_hp = max(0, boss_hp - dmg)
                    st.session_state.boss_hp = new_hp

                    if new_hp <= 0:
                        st.session_state.boss_victory = True
                        st.session_state.boss_elapsed_sec = int(time.time() - st.session_state.get("boss_start_time", time.time()))
                        add_xp(300, coins=80, student_id=sid)
                        record_skill_attempt("frac_boss", True, student_id=sid)
                        record_skill_attempt("frac_boss", True, student_id=sid)
                        log_activity(sid, "boss", "n5_fractions_ops", "Boss Vaincu : Gardien des Chênes", "Victoire 3/3 (+300 XP)", minutes=6)
                        st.rerun()
                    else:
                        st.session_state.boss_phase = min(3, phase + 1)
                        st.session_state.boss_feedback = (
                            "success",
                            f"💥 COUP CRITIQUE ! -{dmg:,} PV ! {q['explanation']}",
                        )
                        nq = _generate_boss_phase_q(st.session_state.boss_phase, lang)
                        st.session_state.boss_q = nq
                        st.session_state.boss_choices = generate_mcq_choices(nq["answer"])
                        st.session_state.boss_eliminated = []
                        st.session_state.boss_reveal_hint = False
                        st.rerun()
                else:
                    st.session_state.boss_combo = 0
                    new_hearts = max(0, hearts - 1)
                    st.session_state.boss_hearts = new_hearts
                    if new_hearts <= 0:
                        st.session_state.boss_defeat = True
                        st.rerun()
                    else:
                        st.session_state.boss_feedback = (
                            "error",
                            f"🛡️ Le Bouclier d'Écorce a bloqué l'attaque (-1 ❤️) ! Astuce : {q['explanation']}",
                        )
                        st.rerun()

    if st.session_state.get("boss_feedback"):
        kind, msg = st.session_state.boss_feedback
        if kind == "success":
            st.success(msg)
        else:
            st.error(msg)

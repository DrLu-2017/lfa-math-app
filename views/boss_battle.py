import random
import re
import streamlit as st
import streamlit.components.v1 as components
from curriculum import generate_question, check_answer, FICHES_METHODES
from db import add_xp, spend_coins, get_stats, record_topic_attempt, record_skill_attempt, log_activity, update_best_combo
from gamification import generate_mcq_choices, get_progressive_hints
from themes import get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)
theme_key = stats.get("theme", "nook")
t_meta = get_theme_meta(theme_key)
cur_icon = t_meta["currency_icon"]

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
    st.session_state.boss_feedback = None
    st.session_state.boss_victory = False
    st.session_state.boss_defeat = False
    st.session_state.boss_eliminated = []
    st.session_state.boss_reveal_hint = False
    st.session_state.boss_show_pad = False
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
# 1. TOP COMBAT STATUS HUD (对齐 Stitch Boss HTML)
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
# 2. 胜利 / 战败结算界面
# ==========================================
if st.session_state.boss_victory:
    st.balloons()
    with st.container(border=True):
        st.markdown(
            f"""
            <div style="text-align:center;padding:1.5rem 1rem;">
                <div style="font-size:3.8rem;">🏆🌲✨</div>
                <h2 style="color:#0F5238;font-weight:800;">{'VICTOIRE ! Le Gardien des Chênes s\'incline !' if is_fr else 'SIEG! Der Eichen-Boss ist besiegt!'}</h2>
                <p style="color:#404943;font-size:1.05rem;">
                    {'Tu maîtrises maintenant les fractions comme un vrai champion de 6e !' if is_fr else 'Du beherrschst die Brüche jetzt wie ein echter Mathe-Champion!'}
                </p>
                <div style="margin:1rem 0;">
                    <span class="lfa-pill lfa-pill-amber" style="font-size:1rem;">+300 XP</span>
                    <span class="lfa-pill lfa-pill-mint" style="font-size:1rem;">{cur_icon} +80 {t_meta['currency_FR'] if is_fr else t_meta['currency_DE']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        vc1, vc2 = st.columns(2)
        if vc1.button("🌳 Retour à l'Arbre des Compétences" if is_fr else "🌳 Zurück zum Kompetenzbaum", type="primary", use_container_width=True):
            _init_boss_state()
            st.switch_page("views/skill_tree.py")
        if vc2.button("🔄 Rejouer le Boss" if is_fr else "🔄 Boss nochmal spielen", use_container_width=True):
            _init_boss_state()
            st.rerun()
    st.stop()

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
# 3. BATTLE ARENA (左/中：Boss 互动舞台 + 树枝天平 | 右：猫头鹰教授 + 战备背包)
# ==========================================
arena_l, arena_r = st.columns([1.85, 1])

with arena_l:
    with st.container(border=True):
        # Boss 对话气泡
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

        # Boss 形象插画 + Balance des Branches 天平
        b_art, b_scale = st.columns([1, 1.35])
        with b_art:
            # 100% 离线原生 SVG 森林橡树守护者插画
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
            # 若存在分式，用 SVG 直观绘制两根树枝的对比圆环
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
    # Prof. Hibou 策略建议卡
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

    # 战备背包 (Sacoche Sylvestre — 真实消耗金币触发技能!)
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

# iPad 手写草稿板 (纯原生 HTML5 Canvas，零外网依赖)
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
# 4. ACTION COMMAND CONSOLE (2x2 攻击魔法卡)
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
                record_topic_attempt(q["topic"], ok, student_id=sid)
                record_skill_attempt("frac_boss", ok, student_id=sid)

                if ok:
                    st.session_state.boss_combo += 1
                    update_best_combo(st.session_state.boss_combo, student_id=sid)
                    dmg = 1700 if phase < 3 else boss_hp
                    new_hp = max(0, boss_hp - dmg)
                    st.session_state.boss_hp = new_hp

                    if new_hp <= 0:
                        st.session_state.boss_victory = True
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

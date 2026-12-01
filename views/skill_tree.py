import streamlit as st
from curriculum import DOMAINS, TOPICS
from db import get_stats, get_skill_progress, get_topic_progress
from gamification import TOPIC_ICONS, topic_stars
from themes import get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)
theme_key = stats.get("theme", "nook")
t_meta = get_theme_meta(theme_key)
cur_icon = t_meta["currency_icon"]

skill_prog = get_skill_progress(sid)
topic_prog = get_topic_progress(sid)

# ==========================================
# 分数森林 4阶 8节点技能树定义 (对齐 Stitch Screen 5)
# ==========================================
FRACTION_TIERS = [
    {
        "tier": "01 // Fondations · Grundlagen",
        "pill_cls": "lfa-pill-mint",
        "nodes": [
            {
                "id": "frac_partage",
                "topic": "n2_fractions",
                "icon": "🍰",
                "FR": "Partage Équitable",
                "DE": "Gerechtes Teilen",
                "desc_FR": "Partage une unité en parts égales et écris la fraction correspondante.",
                "desc_DE": "Teile ein Ganzes in gleiche Teile und schreibe den Bruch auf.",
                "xp": 80,
                "coins": 20,
                "ex_label": "3 / 8",
                "bar1": (3, 8, "#135D3E"),
                "bar2": None,
            },
            {
                "id": "frac_num_den",
                "topic": "n2_fractions",
                "icon": "🔢",
                "FR": "Numérateur & Dénominateur",
                "DE": "Zähler & Nenner",
                "desc_FR": "Distingue le numérateur (parts prises) du dénominateur (total de parts).",
                "desc_DE": "Unterscheide sicher zwischen Zähler (oben) und Nenner (unten).",
                "xp": 90,
                "coins": 25,
                "ex_label": "5 / 6",
                "bar1": (5, 6, "#135D3E"),
                "bar2": None,
            },
        ],
    },
    {
        "tier": "02 // Équivalences · Gleichwertige Brüche",
        "pill_cls": "lfa-pill-mint",
        "nodes": [
            {
                "id": "frac_equiv",
                "topic": "n2_fractions",
                "icon": "⚖️",
                "FR": "Fractions Équivalentes",
                "DE": "Erweitern & Kürzen",
                "desc_FR": "Trouve des fractions qui représentent exactement la même quantité.",
                "desc_DE": "Finde Brüche mit gleichem Wert durch Erweitern.",
                "xp": 100,
                "coins": 30,
                "ex_label": "1/2 = 3/6",
                "bar1": (1, 2, "#135D3E"),
                "bar2": (3, 6, "#F59E0B"),
            },
            {
                "id": "frac_simplif",
                "topic": "n5_fractions_ops",
                "icon": "✂️",
                "FR": "Simplification",
                "DE": "Brüche kürzen",
                "desc_FR": "Divise le numérateur et le dénominateur par un même nombre pour simplifier.",
                "desc_DE": "Kürze Brüche bis zur kleinsten Form.",
                "xp": 100,
                "coins": 30,
                "ex_label": "4/8 = 1/2",
                "bar1": (4, 8, "#135D3E"),
                "bar2": (1, 2, "#10B981"),
            },
        ],
    },
    {
        "tier": "03 // Opérations · Rechnen mit Brüchen",
        "pill_cls": "lfa-pill-amber",
        "nodes": [
            {
                "id": "frac_meme_den",
                "topic": "n5_fractions_ops",
                "icon": "🔀",
                "FR": "Même Dénominateur",
                "DE": "Gleichnamig machen",
                "desc_FR": "Transforme deux fractions pour qu'elles aient le même dénominateur avant d'additionner.",
                "desc_DE": "Bringe zwei Brüche auf denselben Nenner, bevor du rechnest.",
                "xp": 120,
                "coins": 35,
                "ex_label": "1/4 = 2/8",
                "bar1": (1, 4, "#135D3E"),
                "bar2": (2, 8, "#F59E0B"),
            },
            {
                "id": "frac_add_sub",
                "topic": "n5_fractions_ops",
                "icon": "➕",
                "FR": "Addition & Soustraction",
                "DE": "Plus & Minus",
                "desc_FR": "Additionne et soustrais des fractions avec précision.",
                "desc_DE": "Addiere und subtrahiere Brüche sicher.",
                "xp": 140,
                "coins": 40,
                "ex_label": "2/5 + 1/5 = 3/5",
                "bar1": (3, 5, "#135D3E"),
                "bar2": None,
            },
        ],
    },
    {
        "tier": "04 // Maîtrise · Meisterprüfung",
        "pill_cls": "lfa-pill-amber",
        "nodes": [
            {
                "id": "frac_quantite",
                "topic": "n2_fractions",
                "icon": "🍎",
                "FR": "Problèmes du Verger",
                "DE": "Sachaufgaben",
                "desc_FR": "Calcule une fraction d'une quantité (pommes, euros, kilomètres...).",
                "desc_DE": "Berechne den Bruchteil einer Größe in Textaufgaben.",
                "xp": 180,
                "coins": 50,
                "ex_label": "3/4 de 20 = 15",
                "bar1": (3, 4, "#135D3E"),
                "bar2": None,
            },
            {
                "id": "frac_boss",
                "topic": "n5_fractions_ops",
                "icon": "👑",
                "FR": "Gardien des Fractions",
                "DE": "Bruch-Boss",
                "desc_FR": "Épreuve finale : combine équivalence, addition et reste sur une récolte !",
                "desc_DE": "Endboss: Kombiniere Erweitern, Addieren und Restberechnung!",
                "xp": 300,
                "coins": 80,
                "ex_label": "1 − (3/8 + 1/4) = 3/8",
                "bar1": (5, 8, "#F59E0B"),
                "bar2": (3, 8, "#135D3E"),
            },
        ],
    },
]

all_nodes = [n for t in FRACTION_TIERS for n in t["nodes"]]
node_map = {n["id"]: n for n in all_nodes}

if "selected_skill_id" not in st.session_state or st.session_state.selected_skill_id not in node_map:
    st.session_state.selected_skill_id = "frac_meme_den"


def _node_status(node_id: str, idx_global: int) -> tuple[str, str, int]:
    """返回 (status_key, badge_text, correct_count)"""
    corr = skill_prog.get(node_id, {"correct": 0})["correct"]
    if corr >= 3:
        return "mastered", ("Maîtrisé / Gemeistert" if is_fr else "Gemeistert"), corr
    if corr >= 1:
        return "active", ("En cours / Aktiv" if is_fr else "Aktiv"), corr
    # 第一阶默认解锁，或前一阶至少有1题答对
    return "open", ("Débloqué / Frei" if is_fr else "Frei"), corr


def _launch_node(node: dict):
    if node["id"] == "frac_boss":
        st.switch_page("views/boss_battle.py")
        return
    st.session_state.selected_topic = node["topic"]
    st.session_state.selected_subskill = node["id"]
    st.session_state.selected_subskill_label = f"{node['icon']} {node[lang]}"
    st.session_state.practice_feedback = None
    st.session_state.practice_answered = False
    st.session_state.hint_step = 0
    # 清除旧题目缓存以确保立刻生成该技能节点专属题
    for k in list(st.session_state.keys()):
        if k.startswith("current_q_"):
            del st.session_state[k]
    st.switch_page("views/practice.py")


# 总体分数森林进度统计
total_nodes_mastered = sum(1 for n in all_nodes if skill_prog.get(n["id"], {"correct": 0})["correct"] >= 3)
total_frac_corr = sum(skill_prog.get(n["id"], {"correct": 0})["correct"] for n in all_nodes)
pct_tree = min(100, round((total_frac_corr / (len(all_nodes) * 3)) * 100))

# 找到下一个推荐挑战的未满星节点
next_node = next(
    (n for n in all_nodes if skill_prog.get(n["id"], {"correct": 0})["correct"] < 3),
    all_nodes[-1],
)

# ==========================================
# 1. Stitch 顶部技能树英雄栏
# ==========================================
with st.container(border=True):
    h1, h2, h3 = st.columns([2.1, 1.3, 1.4])
    with h1:
        st.markdown(
            f"""
            <div style="margin-bottom:4px;">
                <span class="lfa-pill lfa-pill-mint">🌲 iParcours 6e · N2 & N5</span>
            </div>
            <div style="font-size:1.55rem;font-weight:800;color:#1E293B;">
                {'Bois des Fractions' if is_fr else 'Bruch-Wald'}
            </div>
            <div style="font-size:0.86rem;color:#64748B;">
                {'Explore les clairières et maîtrise les fractions pas à pas.' if is_fr else 'Entdecke die Lichtungen und meistere Brüche Schritt für Schritt.'}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h2:
        st.markdown(
            f"""
            <div style="background:#FAF3EB;border-radius:16px;padding:0.75rem 1rem;margin-top:4px;">
                <div style="display:flex;justify-content:space-between;font-size:0.78rem;font-weight:800;color:#1E293B;margin-bottom:6px;">
                    <span>MAÎTRISE / FORTSCHRITT</span>
                    <span>{pct_tree}% · {total_nodes_mastered}/{len(all_nodes)} ⭐</span>
                </div>
                <div style="background:#E5D9C8;height:9px;border-radius:999px;overflow:hidden;">
                    <div style="width:{max(6, pct_tree)}%;height:100%;background:linear-gradient(90deg,#135D3E,#52B788);border-radius:999px;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h3:
        st.write("")
        if st.button(
            f"▶ {'Démarrer le prochain défi' if is_fr else 'Nächste Aufgabe'}",
            type="primary",
            use_container_width=True,
        ):
            _launch_node(next_node)

tab_frac, tab_other = st.tabs(
    [
        "🌲 " + ("Arbre des Fractions (8 niveaux)" if is_fr else "Bruch-Kompetenzbaum (8 Level)"),
        "🗺️ " + ("Tous les autres chapitres (N, G, M, D)" if is_fr else "Alle anderen Kapitel (N, G, M, D)"),
    ]
)

# ==========================================
# Tab 1: Stitch Screen 5 分数森林 4阶技能树 + 右侧详情面板
# ==========================================
with tab_frac:
    left_tree, right_det = st.columns([1.65, 1])

    with left_tree:
        with st.container(border=True):
            st.markdown(
                """
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:0.8rem;">
                    <div>
                        <div style="font-size:0.74rem;font-weight:800;color:#64748B;letter-spacing:0.5px;">CARTE D'AVENTURE / LERNPFAD</div>
                        <div style="font-size:1.2rem;font-weight:800;color:#1E293B;">Arbre des Compétences / Kompetenzbaum</div>
                    </div>
                    <div>
                        <span class="lfa-pill lfa-pill-mint">● Maîtrisé (3✅)</span>
                        <span class="lfa-pill lfa-pill-amber">● En cours</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            global_idx = 0
            for t_idx, tier in enumerate(FRACTION_TIERS):
                st.markdown(
                    f'<div style="margin:0.3rem 0 0.5rem 0;"><span class="lfa-pill {tier["pill_cls"]}">{tier["tier"]}</span></div>',
                    unsafe_allow_html=True,
                )
                nc1, nc2 = st.columns(2)
                for n_idx, node in enumerate(tier["nodes"]):
                    st_key, st_badge, corr = _node_status(node["id"], global_idx)
                    global_idx += 1
                    is_sel = st.session_state.selected_skill_id == node["id"]
                    star_str = "⭐" * min(3, corr) + "☆" * max(0, 3 - corr)
                    card_bg = "#FDF0E0" if is_sel else ("#FFFFFF" if st_key == "mastered" else "#FAF6EE")
                    border_col = "#D97706" if is_sel else ("#10B981" if st_key == "mastered" else "#E5D9C8")
                    pill_cls = "lfa-pill-amber" if st_key == "active" or is_sel else "lfa-pill-mint"

                    with (nc1 if n_idx == 0 else nc2):
                        st.markdown(
                            f"""
                            <div style="background:{card_bg};border:2px solid {border_col};border-radius:18px;padding:0.75rem 0.9rem;margin-bottom:4px;box-shadow:0 3px 10px rgba(15,45,30,0.05);">
                                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
                                    <span class="lfa-pill {pill_cls}">{node['icon']} {st_badge}</span>
                                    <span style="font-size:0.85rem;">{star_str}</span>
                                </div>
                                <div style="font-size:1.02rem;font-weight:800;color:#1E293B;">{node['FR']}</div>
                                <div style="font-size:0.78rem;color:#64748B;margin-bottom:6px;">{node['DE']} · {corr}/3 ✅</div>
                                <div>
                                    <span class="lfa-pill lfa-pill-amber">+{node['xp']} XP</span>
                                    <span class="lfa-pill lfa-pill-sky">{cur_icon} {node['coins']}</span>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        if st.button(
                            ("🔎 Sélectionné" if is_sel else ("Voir / Choisir" if is_fr else "Details")),
                            key=f"tree_sel_{node['id']}",
                            type="primary" if is_sel else "secondary",
                            use_container_width=True,
                        ):
                            st.session_state.selected_skill_id = node["id"]
                            st.rerun()

                if t_idx < len(FRACTION_TIERS) - 1:
                    st.markdown(
                        "<div style='display:flex;justify-content:space-around;color:#10B981;font-weight:900;font-size:1.1rem;margin:2px 0;'><span>│</span><span>│</span></div>",
                        unsafe_allow_html=True,
                    )

    # 右侧：Stitch DÉTAILS 详情与直接开练面板
    with right_det:
        sel_node = node_map[st.session_state.selected_skill_id]
        s_key, s_badge, s_corr = _node_status(sel_node["id"], 0)

        def _render_fraction_bar(num: int, den: int, color_hex: str) -> str:
            cells = "".join(
                f'<div style="flex:1;height:20px;border-radius:5px;background:{color_hex if i < num else "#FFFFFF"};border:1px solid #E5D9C8;"></div>'
                for i in range(den)
            )
            return f'<div style="display:flex;gap:4px;margin:4px 0;">{cells}</div>'

        bar_html = _render_fraction_bar(*sel_node["bar1"])
        if sel_node["bar2"]:
            bar_html += _render_fraction_bar(*sel_node["bar2"])

        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                    <span style="font-size:0.75rem;font-weight:800;color:#64748B;">DÉTAILS / DETAILS</span>
                    <span class="lfa-pill lfa-pill-amber">{s_badge}</span>
                </div>
                <div style="font-size:1.3rem;font-weight:800;color:#1E293B;">{sel_node['icon']} {sel_node['FR']}</div>
                <div style="font-size:0.86rem;font-weight:700;color:#135D3E;margin-bottom:8px;">{sel_node['DE']}</div>
                <p style="font-size:0.88rem;color:#475569;margin-bottom:10px;">{sel_node[f'desc_{lang}']}</p>
                <div style="background:#FAF3EB;border-radius:16px;padding:0.75rem 0.9rem;margin-bottom:12px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                        <span style="font-size:0.78rem;color:#64748B;font-weight:700;">Exemple visuel / Beispiel</span>
                        <strong style="font-size:0.95rem;color:#1E293B;">{sel_node['ex_label']}</strong>
                    </div>
                    {bar_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("**MISSIONS / AUFGABEN**")
            m1_ok = s_corr >= 1
            m2_ok = s_corr >= 2
            m3_ok = s_corr >= 3
            st.markdown(f"{'✅' if m1_ok else '⭕'} {'Découvrir la notion (1 réussite)' if is_fr else 'Grundlage verstehen (1x richtig)'}")
            st.markdown(f"{'✅' if m2_ok else '⭕'} {'Valider la méthode (2 réussites)' if is_fr else 'Methode festigen (2x richtig)'}")
            st.markdown(f"{'✅' if m3_ok else '⭕'} {'Maîtrise complète (3 réussites)' if is_fr else 'Meister-Rang (3x richtig)'}")

            st.markdown(
                f"""
                <div style="background:#FAF3EB;border-radius:14px;padding:0.65rem 0.9rem;margin:10px 0;display:flex;justify-content:space-between;align-items:center;">
                    <span style="font-size:0.82rem;color:#64748B;font-weight:700;">Récompenses / Belohnung</span>
                    <span>
                        <span class="lfa-pill lfa-pill-amber">+{sel_node['xp']} XP</span>
                        <span class="lfa-pill lfa-pill-sky">{cur_icon} +{sel_node['coins']}</span>
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button("🎮 Jouer ce niveau / Level starten", type="primary", use_container_width=True):
                _launch_node(sel_node)

# ==========================================
# Tab 2: 其他领域的技能地图总览
# ==========================================
with tab_other:
    with st.container(border=True):
        t_left, t_right = st.columns([3.0, 1.4], gap="medium")
        with t_left:
            st.markdown(
                "### 🏛️ " + ("Royaume #2 : Le Temple des Pourcentages" if is_fr else "Reich #2: Der Prozent-Tempel")
            )
            st.caption(
                "50%, 25%, 10%, Grille des 100 Pierres Dorées (Hunderterfeld) et le Sphinx des Rabais."
                if is_fr
                else "50 %, 25 %, 10 %, Hunderterfeld und der Rabatt-Sphinx."
            )
        with t_right:
            if st.button(
                "🏛️ " + ("Explorer le Temple (%)" if is_fr else "Prozent-Tempel öffnen"),
                key="tree_open_temple_pct",
                type="primary",
                use_container_width=True,
            ):
                st.switch_page("views/temple_percent.py")

    for d_key, d_meta in DOMAINS.items():
        st.markdown(f"### {d_meta['badge']} {d_meta[lang]}")
        d_keys = [k for k, v in TOPICS.items() if v["domain"] == d_key]
        d_cols = st.columns(min(3, len(d_keys)))
        for idx, tk in enumerate(d_keys):
            tp = topic_prog.get(tk, {"correct": 0, "attempts": 0})
            stars_s, _ = topic_stars(tp["correct"])
            with d_cols[idx % len(d_cols)]:
                with st.container(border=True):
                    st.markdown(f"**{TOPIC_ICONS.get(tk, '📘')} {TOPICS[tk][lang]}**")
                    st.caption(f"{stars_s} · {tp['correct']} ✅")
                    st.progress(min(1.0, tp["correct"] / 10))
                    if st.button("▶ " + ("S'entraîner" if is_fr else "Üben"), key=f"go_top_{tk}", use_container_width=True):
                        st.session_state.selected_topic = tk
                        st.session_state.selected_subskill = None
                        st.session_state.selected_subskill_label = None
                        st.session_state.practice_feedback = None
                        st.session_state.practice_answered = False
                        for k in list(st.session_state.keys()):
                            if k.startswith("current_q_"):
                                del st.session_state[k]
                        st.switch_page("views/practice.py")

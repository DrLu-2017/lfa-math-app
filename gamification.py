from __future__ import annotations
import random
import re
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import streamlit as st
from themes import (
    THEMES,
    get_theme_meta,
    compute_world_stars,
    render_world_html,
    get_theme_companion_greeting,
)

AVATARS = ["🦊", "🦉", "🐼", "🐰", "🐻", "🐸", "🦄", "🐧"]

LEVELS = THEMES["nook"]["levels"]

TOPIC_ICONS = {
    "n1_entiers": "🔢",
    "n2_fractions": "🍕",
    "n3_decimaux": "📏",
    "n4_ops_decimaux": "🔟",
    "n5_fractions_ops": "🍰",
    "n6_algebre": "🧩",
    "g1_g3_angles": "🧭",
    "g6_triangles": "📐",
    "g7_espace": "🧊",
    "m1_aires": "🖼️",
    "m2_durees": "⏱️",
    "d2_d3_probas_prop": "🎲",
}

ISLAND_ITEMS = THEMES["nook"]["items"]


def compute_island_stars(inventory: list[str], theme_key: str = "nook") -> int:
    return compute_world_stars(theme_key, inventory)


def render_island_html(
    island_grid: list[str],
    island_name: str,
    owner_name: str,
    owner_avatar: str,
    inventory: list[str],
    theme_key: str = "nook",
    lang: str = "FR",
) -> str:
    return render_world_html(theme_key, island_grid, island_name, owner_name, owner_avatar, inventory, lang)


def get_villager_greeting(inventory: list[str], lang: str = "FR", theme_key: str = "nook") -> tuple[str, str]:
    return get_theme_companion_greeting(theme_key, inventory, lang)


def get_level_info(xp: int, lang: str = "FR", theme_key: str = "nook") -> dict:
    levels = get_theme_meta(theme_key)["levels"]
    current = levels[0]
    next_lvl = None
    for idx, lvl in enumerate(levels):
        if xp >= lvl["min_xp"]:
            current = lvl
            next_lvl = levels[idx + 1] if idx + 1 < len(levels) else None

    if next_lvl is None:
        progress = 1.0
        xp_to_next = 0
    else:
        span = next_lvl["min_xp"] - current["min_xp"]
        progress = min(1.0, max(0.0, (xp - current["min_xp"]) / span))
        xp_to_next = max(0, next_lvl["min_xp"] - xp)

    return {
        "level": current["level"],
        "icon": current["icon"],
        "title": current[lang],
        "progress": progress,
        "xp_to_next": xp_to_next,
        "next_title": next_lvl[lang] if next_lvl else current[lang],
    }


def topic_stars(correct_count: int) -> tuple[str, int]:
    if correct_count >= 10:
        return "⭐⭐⭐", 3
    if correct_count >= 4:
        return "⭐⭐☆", 2
    if correct_count >= 1:
        return "⭐☆☆", 1
    return "☆☆☆", 0


def topic_mastery(correct_count: int, lang: str = "FR") -> str:
    is_fr = lang == "FR"
    if correct_count >= 15:
        return "💎 Maître" if is_fr else "💎 Meister"
    if correct_count >= 8:
        return "🥇 Or" if is_fr else "🥇 Gold"
    if correct_count >= 4:
        return "🥈 Argent" if is_fr else "🥈 Silber"
    if correct_count >= 1:
        return "🥉 Bronze"
    return "⚪ Nouveau" if is_fr else "⚪ Neu"


def get_progressive_hints(q: dict, fiche_text: str, lang: str = "FR") -> tuple[str, str]:
    hint1 = fiche_text
    masked_exp = re.sub(r"`[^`]+`", "**❓**", q.get("explanation", ""))
    if masked_exp == q.get("explanation", ""):
        ans = str(q.get("answer", ""))
        if ans:
            masked_exp = masked_exp.replace(ans, "❓").replace(ans.replace(".", ","), "❓")
    prefix = "🔍 **Piste de calcul** : " if lang == "FR" else "🔍 **Rechenweg-Tipp** : "
    return hint1, prefix + masked_exp


def get_badges(stats: dict, topic_progress: dict, lang: str = "FR") -> list[dict]:
    total_correct = sum(v["correct"] for v in topic_progress.values())
    topics_tried = sum(1 for v in topic_progress.values() if v["correct"] >= 1)
    gold_topics = sum(1 for v in topic_progress.values() if v["correct"] >= 8)
    theme_key = stats.get("theme", "nook")
    world_stars = compute_world_stars(theme_key, stats.get("inventory", []))
    t_meta = get_theme_meta(theme_key)

    defs = [
        {
            "icon": "⛺",
            "unlocked": total_correct >= 1,
            "FR": "Premier Campement",
            "DE": "Erster Schritt",
            "desc_FR": "1 bonne réponse",
            "desc_DE": "1 richtige Antwort",
        },
        {
            "icon": "🔥",
            "unlocked": stats.get("best_combo", 0) >= 3,
            "FR": "Série x3",
            "DE": "3er-Kombo",
            "desc_FR": "3 bonnes réponses d'affilée",
            "desc_DE": "3 Richtige in Folge",
        },
        {
            "icon": "💥",
            "unlocked": stats.get("best_combo", 0) >= 5,
            "FR": "Super Combo x5",
            "DE": "Super-Kombo x5",
            "desc_FR": "5 bonnes réponses d'affilée",
            "desc_DE": "5 Richtige in Folge",
        },
        {
            "icon": "🌍",
            "unlocked": topics_tried >= 6,
            "FR": "Explorateur iParcours",
            "DE": "Allrounder",
            "desc_FR": "6 chapitres débloqués",
            "desc_DE": "6 Kapitel gestartet",
        },
        {
            "icon": "🥇",
            "unlocked": gold_topics >= 1,
            "FR": "Rang Or",
            "DE": "Gold-Rang",
            "desc_FR": "1 chapitre au rang Or (8+)",
            "desc_DE": "1 Kapitel auf Gold (8+)",
        },
        {
            "icon": "⚡",
            "unlocked": stats.get("blitz_best", 0) >= 5,
            "FR": "Éclair Blitz",
            "DE": "Blitz-Profi",
            "desc_FR": "Score ≥ 5 en mode Blitz",
            "desc_DE": "≥ 5 Punkte im Blitz-Modus",
        },
        {
            "icon": t_meta["icon"],
            "unlocked": world_stars >= 3,
            "FR": "Base 3 Étoiles",
            "DE": "3-Sterne-Basis",
            "desc_FR": "Débloquer 3 objets du thème",
            "desc_DE": "3 Themen-Items freischalten",
        },
        {
            "icon": t_meta["currency_icon"],
            "unlocked": stats.get("coins", 0) >= 50,
            "FR": f"50 {t_meta['currency_FR']}",
            "DE": f"50 {t_meta['currency_DE']}",
            "desc_FR": f"Avoir 50 {t_meta['currency_FR']}",
            "desc_DE": f"50 {t_meta['currency_DE']} besitzen",
        },
    ]

    return [
        {
            "icon": b["icon"],
            "name": b[lang],
            "desc": b[f"desc_{lang}"],
            "unlocked": b["unlocked"],
        }
        for b in defs
    ]


def _fmt_choice(val: Decimal) -> str:
    s = format(val.normalize(), "f")
    return s.replace(".", ",")


def generate_mcq_choices(answer_str: str) -> list[str]:
    clean = answer_str.strip().replace(",", ".")

    if "/" in clean:
        try:
            target = Fraction(clean)
            correct_fmt = f"{target.numerator}/{target.denominator}" if target.denominator != 1 else str(target.numerator)
            p, q = target.numerator, target.denominator
            raw_pairs = [
                (p + 1, q),
                (max(1, p - 1), q),
                (p, q + 1),
                (p, max(2, q - 1)),
                (p + 1, q + 1),
                (p + 2, q + 1),
                (q - p if q > p else p + 2, q),
            ]
            distractors = []
            seen_vals = {target}
            random.shuffle(raw_pairs)
            for np, nq in raw_pairs:
                if np > 0 and nq > 1:
                    f_cand = Fraction(np, nq)
                    if f_cand not in seen_vals:
                        seen_vals.add(f_cand)
                        distractors.append(f"{f_cand.numerator}/{f_cand.denominator}")
                if len(distractors) == 3:
                    break
            step = 1
            while len(distractors) < 3:
                f_cand = Fraction(p + step, q + step + 1)
                if f_cand not in seen_vals:
                    seen_vals.add(f_cand)
                    distractors.append(f"{f_cand.numerator}/{f_cand.denominator}")
                step += 1
            choices = [correct_fmt] + distractors
            random.shuffle(choices)
            return choices
        except (ValueError, ZeroDivisionError):
            return [answer_str]

    try:
        correct_dec = Decimal(clean)
    except InvalidOperation:
        return [answer_str]

    correct_fmt = _fmt_choice(correct_dec)
    candidates = set()
    is_int = correct_dec == correct_dec.to_integral_value()

    if not is_int:
        for factor in [Decimal("10"), Decimal("0.1"), Decimal("100"), Decimal("0.01")]:
            cand = correct_dec * factor
            if cand >= 0:
                candidates.add(_fmt_choice(cand))
        for delta in [Decimal("0.1"), Decimal("-0.1"), Decimal("1"), Decimal("-1"), Decimal("0.25")]:
            cand = correct_dec + delta
            if cand > 0:
                candidates.add(_fmt_choice(cand))
    else:
        for off in [-10, -3, -2, -1, 1, 2, 3, 4, 10]:
            cand = correct_dec + Decimal(off)
            if cand >= 0:
                candidates.add(_fmt_choice(cand))
        if correct_dec >= 2:
            candidates.add(_fmt_choice(correct_dec * Decimal("2")))
        if correct_dec >= 4:
            candidates.add(_fmt_choice(correct_dec // Decimal("2")))

    candidates.discard(correct_fmt)
    pool = list(candidates)
    random.shuffle(pool)
    distractors = pool[:3]

    step = 1
    while len(distractors) < 3:
        fallback = _fmt_choice(correct_dec + Decimal(step))
        if fallback != correct_fmt and fallback not in distractors:
            distractors.append(fallback)
        step += 1

    choices = [correct_fmt] + distractors
    random.shuffle(choices)
    return choices


@st.cache_data(show_spinner=False)
def _build_custom_css(theme_key: str = "nook") -> str:
    t = get_theme_meta(theme_key)
    is_light_hero = theme_key == "nook"
    hero_title_col = "#135D3E" if is_light_hero else "#FFFFFF"
    hero_sub_col = "#475569" if is_light_hero else "rgba(255,255,255,0.92)"

    return f"""
        <style>
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}

        .stApp {{
            background-color: {t['app_bg']};
            color: #1E293B;
        }}
        header[data-testid="stHeader"] {{
            background-color: transparent;
        }}
        .stApp [data-testid="stCaptionContainer"] p {{
            color: #64748B !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {t['sidebar_bg']};
            border-right: 1px solid {t['sidebar_border']};
            color: #1E293B;
        }}

        /* Stitch 风格纯白圆角卡片容器 */
        div[data-testid="stVerticalBlockBorderWrapper"] > div {{
            background-color: #FFFFFF;
            border-radius: 20px !important;
            border: 1px solid #EFE4D6 !important;
            box-shadow: 0 4px 16px rgba(15, 45, 30, 0.05);
        }}

        /* 按钮高对比度 Stitch 风格 */
        .stButton > button {{
            min-height: 48px;
            border-radius: 16px !important;
            font-weight: 700 !important;
            font-size: 1.0rem !important;
            border: 1px solid #E5D9C8 !important;
            transition: transform 0.14s ease, box-shadow 0.14s ease;
        }}
        .stButton > button[kind="secondary"] {{
            background-color: #FFFDF9 !important;
            color: #1E293B !important;
        }}
        .stButton > button[kind="secondary"] p,
        .stButton > button[kind="secondary"] span {{
            color: #1E293B !important;
        }}
        .stButton > button[kind="primary"] {{
            background-color: {t['accent']} !important;
            color: #FFFFFF !important;
            border-color: {t['accent']} !important;
            box-shadow: 0 4px 12px rgba(19, 93, 62, 0.22);
        }}
        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span {{
            color: #FFFFFF !important;
        }}
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(15, 23, 42, 0.12);
        }}

        /* Stitch 欢迎横幅与英雄横幅 */
        .lfa-hero {{
            background: {t['hero_grad']};
            color: {hero_title_col} !important;
            padding: 1.35rem 1.6rem;
            border-radius: 24px;
            border: 1px solid {t['hero_border']};
            margin-bottom: 1rem;
            box-shadow: 0 8px 24px rgba(15, 45, 30, 0.08);
        }}
        .lfa-hero h2 {{
            margin: 0 0 0.3rem 0;
            color: {hero_title_col} !important;
            font-size: 1.6rem;
            font-weight: 800;
        }}
        .lfa-hero p {{
            margin: 0;
            color: {hero_sub_col} !important;
            font-size: 0.98rem;
        }}
        .lfa-hero strong {{
            color: {hero_title_col} !important;
        }}

        /* Stitch 胶囊标签与数值卡片 */
        .lfa-pill {{
            display: inline-block;
            padding: 0.22rem 0.72rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            margin-right: 6px;
        }}
        .lfa-pill-mint {{
            background: #D1FAE5;
            color: #065F46;
        }}
        .lfa-pill-amber {{
            background: #FEF3C7;
            color: #92400E;
        }}
        .lfa-pill-sky {{
            background: #E0F2FE;
            color: #075985;
        }}
        .lfa-stat-stack {{
            display: flex;
            flex-direction: column;
            gap: 8px;
        }}
        .lfa-stat-pill {{
            border-radius: 16px;
            padding: 0.55rem 0.9rem;
            font-weight: 700;
            font-size: 0.92rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border: 1px solid rgba(0,0,0,0.05);
        }}

        /* Stitch 4x2 世界地图容器 */
        .lfa-island-board {{
            background: {t['board_grad']};
            border: 2px solid {t['board_border']};
            border-radius: 24px;
            padding: 1.1rem 1.25rem;
            margin-bottom: 1rem;
            box-shadow: 0 8px 22px rgba(15, 45, 30, 0.08);
            color: {t['board_ink']};
        }}
        .lfa-island-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(255, 255, 255, 0.94);
            color: #1E293B;
            padding: 0.5rem 1rem;
            border-radius: 999px;
            margin-bottom: 0.95rem;
            font-size: 0.98rem;
            border: 1px solid #E2E8F0;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }}
        .lfa-star-badge {{
            background: #FEF3C7;
            color: #92400E;
            padding: 0.18rem 0.65rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.85rem;
        }}
        .lfa-island-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
        }}
        .lfa-island-tile {{
            border-radius: 18px;
            padding: 0.75rem 0.6rem;
            text-align: left;
            transition: transform 0.15s ease;
        }}
        .lfa-tile-filled {{
            background: {t['tile_bg']};
            border: 2px solid {t['tile_border']};
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
        }}
        .lfa-tile-empty {{
            background: {t['tile_empty_bg']};
            border: 2px dashed {t['tile_border']}88;
            opacity: 0.88;
        }}
        .lfa-tile-top {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
        }}
        .lfa-tile-emoji {{
            font-size: 1.9rem;
            line-height: 1.1;
        }}
        .lfa-tile-pill {{
            font-size: 0.7rem;
            font-weight: 700;
            padding: 0.15rem 0.5rem;
            border-radius: 999px;
        }}
        .lfa-tile-name {{
            font-size: 0.86rem;
            font-weight: 800;
            line-height: 1.25;
        }}
        .lfa-tile-slot {{
            font-size: 0.72rem;
            margin-top: 2px;
        }}

        /* 同伴建议气泡 (类似 Stitch Conseil de Tom Nook) */
        .lfa-villager-bubble {{
            background: #FDF4EA;
            border: 1px solid #F3D9BF;
            border-radius: 18px;
            padding: 0.8rem 1.1rem;
            margin-bottom: 0.9rem;
            color: #451A03;
            font-weight: 600;
            box-shadow: 0 2px 8px rgba(146, 64, 14, 0.05);
        }}

        /* 连击胶囊 & 顶部任务栏 */
        .lfa-combo-pill {{
            display: inline-block;
            background: linear-gradient(90deg, #F59E0B, #EA580C);
            color: white;
            padding: 0.35rem 0.95rem;
            border-radius: 999px;
            font-weight: 800;
            font-size: 0.92rem;
            box-shadow: 0 3px 10px rgba(234, 88, 12, 0.25);
        }}
        .lfa-mission-bar {{
            background: #FFFFFF;
            border: 1px solid #EFE4D6;
            border-radius: 999px;
            padding: 0.65rem 1.2rem;
            margin-bottom: 1rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 4px 14px rgba(15, 45, 30, 0.05);
        }}

        /* 徽章卡片 */
        .lfa-badge {{
            border-radius: 16px;
            padding: 0.75rem 0.85rem;
            text-align: center;
            border: 1px solid #EFE4D6;
            background: #FFFFFF;
            color: #1E293B;
            margin-bottom: 0.5rem;
        }}
        .lfa-badge.unlocked {{
            background: linear-gradient(135deg, #FEF9C3, #DCFCE7);
            border-color: #10B981;
        }}
        .lfa-badge.locked {{
            opacity: 0.52;
        }}

        /* 趣味数学积木 */
        .lfa-pyramid-row {{
            display: flex;
            justify-content: center;
            gap: 8px;
            margin: 6px 0;
        }}
        .lfa-brick {{
            min-width: 72px;
            padding: 12px 14px;
            border-radius: 14px;
            background: linear-gradient(180deg, #FFFFFF, #F5ECE0);
            border: 2px solid #C8B69E;
            color: #3E2723;
            font-weight: 800;
            font-size: 1.2rem;
            text-align: center;
            box-shadow: 0 3px 6px rgba(62, 39, 35, 0.08);
        }}
        .lfa-brick-q {{
            background: linear-gradient(135deg, #FEF08A, #FDE047);
            border: 2px dashed #CA8A04;
            color: #854D0E;
        }}

        /* 底部 Stitch 页脚 */
        .lfa-footer {{
            margin-top: 2rem;
            padding: 0.85rem 1.2rem;
            border-top: 1px solid #EFE4D6;
            display: flex;
            justify-content: space-between;
            font-size: 0.82rem;
            color: #64748B;
        }}
        </style>
        """


def inject_custom_css(theme_key: str = "nook"):
    st.markdown(_build_custom_css(theme_key), unsafe_allow_html=True)

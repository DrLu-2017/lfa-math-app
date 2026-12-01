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


def inject_custom_css(theme_key: str = "nook"):
    t = get_theme_meta(theme_key)
    st.markdown(
        f"""
        <style>
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}

        .stApp {{
            background-color: {t['app_bg']};
            color: #1F2937;
        }}
        header[data-testid="stHeader"] {{
            background-color: transparent;
        }}
        .stApp [data-testid="stCaptionContainer"] p {{
            color: #4B5563 !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {t['sidebar_bg']};
            border-right: 2px solid {t['sidebar_border']};
            color: #1F2937;
        }}

        /* 按钮高对比度样式（兼容浅色/深色系统） */
        .stButton > button {{
            min-height: 48px;
            border-radius: 16px !important;
            font-weight: 700 !important;
            font-size: 1.02rem !important;
            border: 2px solid {t['tile_border']}55 !important;
            transition: transform 0.12s ease, box-shadow 0.12s ease;
        }}
        .stButton > button[kind="secondary"] {{
            background-color: #FFFDF7 !important;
            color: #1F2937 !important;
        }}
        .stButton > button[kind="secondary"] p,
        .stButton > button[kind="secondary"] span {{
            color: #1F2937 !important;
        }}
        .stButton > button[kind="primary"] {{
            background-color: {t['accent']} !important;
            color: #FFFFFF !important;
            border-color: {t['accent']} !important;
        }}
        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span {{
            color: #FFFFFF !important;
        }}
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 5px 14px rgba(15, 23, 42, 0.15);
        }}

        /* 英雄横幅始终白字深底 */
        .lfa-hero {{
            background: {t['hero_grad']};
            color: #FFFFFF !important;
            padding: 1.3rem 1.5rem;
            border-radius: 22px;
            border: 3px solid {t['hero_border']};
            margin-bottom: 1rem;
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.18);
        }}
        .lfa-hero h2, .lfa-hero p, .lfa-hero strong {{
            color: #FFFFFF !important;
        }}
        .lfa-hero h2 {{
            margin: 0 0 0.25rem 0;
            font-size: 1.55rem;
        }}
        .lfa-hero p {{
            margin: 0;
            opacity: 0.96;
            font-size: 0.98rem;
        }}

        .lfa-island-board {{
            background: {t['board_grad']};
            border: 3px solid {t['board_border']};
            border-radius: 22px;
            padding: 1rem 1.2rem;
            margin-bottom: 1rem;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.14);
            color: {t['board_ink']};
        }}
        .lfa-island-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(255, 253, 247, 0.92);
            color: #1F2937;
            padding: 0.45rem 0.9rem;
            border-radius: 999px;
            margin-bottom: 0.85rem;
            font-size: 1rem;
            border: 2px solid {t['tile_border']};
        }}
        .lfa-island-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 10px;
        }}
        .lfa-island-tile {{
            border-radius: 16px;
            padding: 0.65rem 0.35rem;
            text-align: center;
            transition: transform 0.15s ease;
        }}
        .lfa-tile-filled {{
            background: {t['tile_bg']};
            border: 2px solid {t['tile_border']};
            box-shadow: 0 3px 8px rgba(15, 23, 42, 0.12);
        }}
        .lfa-tile-empty {{
            background: {t['tile_empty_bg']};
            border: 2px dashed {t['tile_border']};
            opacity: 0.85;
        }}
        .lfa-tile-emoji {{
            font-size: 2.1rem;
            line-height: 1.2;
        }}
        .lfa-tile-name {{
            font-size: 0.78rem;
            font-weight: 700;
            margin-top: 2px;
        }}

        .lfa-villager-bubble {{
            background: #FFFDF7;
            border: 2px solid {t['board_border']};
            border-radius: 18px;
            padding: 0.7rem 1rem;
            margin-bottom: 0.85rem;
            color: #1F2937;
            font-weight: 600;
            box-shadow: 0 3px 10px rgba(15, 23, 42, 0.08);
        }}

        .lfa-combo-pill {{
            display: inline-block;
            background: linear-gradient(90deg, #F59E0B, #EA580C);
            color: white;
            padding: 0.35rem 0.95rem;
            border-radius: 999px;
            font-weight: 800;
            font-size: 0.95rem;
            margin-bottom: 0.5rem;
            box-shadow: 0 3px 10px rgba(234, 88, 12, 0.28);
        }}

        .lfa-badge {{
            border-radius: 16px;
            padding: 0.7rem 0.85rem;
            text-align: center;
            border: 2px solid {t['sidebar_border']};
            background: #FFFDF7;
            color: #1F2937;
            margin-bottom: 0.5rem;
        }}
        .lfa-badge.unlocked {{
            background: linear-gradient(135deg, #FEF9C3, #DCFCE7);
            border-color: #EAB308;
        }}
        .lfa-badge.locked {{
            opacity: 0.52;
        }}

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
            background: linear-gradient(180deg, #FFFDF7, #EFE6CE);
            border: 2px solid #B09B71;
            color: #3E2723;
            font-weight: 800;
            font-size: 1.2rem;
            text-align: center;
            box-shadow: 0 3px 6px rgba(62, 39, 35, 0.1);
        }}
        .lfa-brick-q {{
            background: linear-gradient(135deg, #FEF08A, #FDE047);
            border: 2px dashed #CA8A04;
            color: #854D0E;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

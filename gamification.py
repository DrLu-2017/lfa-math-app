from __future__ import annotations
import random
import re
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import streamlit as st

AVATARS = ["🦊", "🦉", "🐼", "🐉", "🚀", "🦄", "⚡", "🧙"]

LEVELS = [
    {"level": 1, "min_xp": 0, "icon": "🌱", "FR": "Apprenti 6e", "DE": "Lehrling"},
    {"level": 2, "min_xp": 60, "icon": "🧭", "FR": "Éclaireur iParcours", "DE": "Späher"},
    {"level": 3, "min_xp": 150, "icon": "⚡", "FR": "Calculateur Agile", "DE": "Rechenkünstler"},
    {"level": 4, "min_xp": 280, "icon": "🛡️", "FR": "Chevalier des Nombres", "DE": "Zahlen-Ritter"},
    {"level": 5, "min_xp": 450, "icon": "🦉", "FR": "Stratège Géomètre", "DE": "Geometrie-Stratege"},
    {"level": 6, "min_xp": 680, "icon": "🔮", "FR": "Mage de l'Algèbre", "DE": "Algebra-Magier"},
    {"level": 7, "min_xp": 980, "icon": "🐉", "FR": "Champion LFA", "DE": "LFA-Champion"},
    {"level": 8, "min_xp": 1400, "icon": "👑", "FR": "Grand Maître 6ème", "DE": "Großmeister 6. Klasse"},
]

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


def get_level_info(xp: int, lang: str = "FR") -> dict:
    current = LEVELS[0]
    next_lvl = None
    for idx, lvl in enumerate(LEVELS):
        if xp >= lvl["min_xp"]:
            current = lvl
            next_lvl = LEVELS[idx + 1] if idx + 1 < len(LEVELS) else None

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
    """根据答对题数计算星级 (0-3星)"""
    if correct_count >= 10:
        return "⭐⭐⭐", 3
    if correct_count >= 4:
        return "⭐⭐☆", 2
    if correct_count >= 1:
        return "⭐☆☆", 1
    return "☆☆☆", 0


def topic_mastery(correct_count: int, lang: str = "FR") -> str:
    """RPG 章节段位：未探索 -> 青铜 -> 白银 -> 黄金 -> 大师"""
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
    """生成两级锦囊提示：第1级给章节法则，第2级给遮住最终答案的算式思路"""
    hint1 = fiche_text
    # 将解析中反引号包裹的答案(如 `24`)以及末尾数字替换为 ❓ 防止直接剧透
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

    defs = [
        {
            "icon": "🎯",
            "unlocked": total_correct >= 1,
            "FR": "Premier pas",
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
            "FR": "Inarrêtable x5",
            "DE": "Unaufhaltbar x5",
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
            "icon": "🪙",
            "unlocked": stats.get("coins", 0) >= 30,
            "FR": "Chasseur de Trésors",
            "DE": "Schatzjäger",
            "desc_FR": "Accumuler 30 pièces d'or",
            "desc_DE": "30 Goldmünzen sammeln",
        },
        {
            "icon": "🏆",
            "unlocked": stats.get("xp", 0) >= 280,
            "FR": "Chevalier des Nombres",
            "DE": "Zahlen-Ritter",
            "desc_FR": "Atteindre le Niveau 4 (280 XP)",
            "desc_DE": "Level 4 erreichen (280 XP)",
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
    """为整数、小数或分数答案(a/b)生成 4 个数值不等价的选择题选项"""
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


def inject_custom_css():
    st.markdown(
        """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        .stButton > button {
            min-height: 48px;
            border-radius: 14px !important;
            font-weight: 600 !important;
            font-size: 1.02rem !important;
            transition: transform 0.12s ease, box-shadow 0.12s ease;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.18);
        }

        .lfa-hero {
            background: linear-gradient(135deg, #ea580c 0%, #4f46e5 55%, #06b6d4 100%);
            color: white;
            padding: 1.35rem 1.5rem;
            border-radius: 20px;
            margin-bottom: 1rem;
            box-shadow: 0 8px 24px rgba(79, 70, 229, 0.22);
        }
        .lfa-hero h2 {
            margin: 0 0 0.25rem 0;
            color: white !important;
            font-size: 1.55rem;
        }
        .lfa-hero p {
            margin: 0;
            opacity: 0.94;
            font-size: 0.98rem;
        }

        .lfa-combo-pill {
            display: inline-block;
            background: linear-gradient(90deg, #f97316, #ef4444);
            color: white;
            padding: 0.35rem 0.9rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.95rem;
            margin-bottom: 0.5rem;
            box-shadow: 0 3px 10px rgba(239, 68, 68, 0.28);
        }

        .lfa-badge {
            border-radius: 14px;
            padding: 0.7rem 0.85rem;
            text-align: center;
            border: 1px solid rgba(148, 163, 184, 0.35);
            margin-bottom: 0.5rem;
        }
        .lfa-badge.unlocked {
            background: linear-gradient(135deg, rgba(250, 204, 21, 0.18), rgba(34, 197, 94, 0.12));
            border-color: rgba(234, 179, 8, 0.65);
        }
        .lfa-badge.locked {
            opacity: 0.52;
            background: rgba(148, 163, 184, 0.08);
        }

        /* 趣味数学：数字金字塔与幻方积木 */
        .lfa-pyramid-row {
            display: flex;
            justify-content: center;
            gap: 8px;
            margin: 6px 0;
        }
        .lfa-brick {
            min-width: 72px;
            padding: 12px 14px;
            border-radius: 12px;
            background: linear-gradient(180deg, #f8fafc, #e2e8f0);
            border: 2px solid #94a3b8;
            color: #0f172a;
            font-weight: 800;
            font-size: 1.2rem;
            text-align: center;
            box-shadow: 0 3px 6px rgba(15, 23, 42, 0.08);
        }
        .lfa-brick-q {
            background: linear-gradient(135deg, #fef08a, #fde047);
            border: 2px dashed #ca8a04;
            color: #854d0e;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

from __future__ import annotations
import random
import re
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import streamlit as st

AVATARS = ["🦊", "🦉", "🐼", "🐰", "🐻", "🐸", "🦄", "🐧"]

LEVELS = [
    {"level": 1, "min_xp": 0, "icon": "⛺", "FR": "Campeur 6e", "DE": "Insel-Neuling"},
    {"level": 2, "min_xp": 60, "icon": "🌱", "FR": "Jardinier des Nombres", "DE": "Zahlen-Gärtner"},
    {"level": 3, "min_xp": 150, "icon": "🎣", "FR": "Explorateur du Lagon", "DE": "Lagunen-Entdecker"},
    {"level": 4, "min_xp": 280, "icon": "🏡", "FR": "Bâtisseur Nook", "DE": "Insel-Baumeister"},
    {"level": 5, "min_xp": 450, "icon": "🦉", "FR": "Conservateur Thibou", "DE": "Museums-Profi"},
    {"level": 6, "min_xp": 680, "icon": "🎸", "FR": "Vedette Kéké", "DE": "K.K.-Star"},
    {"level": 7, "min_xp": 980, "icon": "🏝️", "FR": "Délégué 5 Étoiles", "DE": "5-Sterne-Profi"},
    {"level": 8, "min_xp": 1400, "icon": "👑", "FR": "Légende de l'Île", "DE": "Insel-Legende"},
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

# ==========================================
# 动森小岛商店目录 (Nook's Cranny Catalog)
# ==========================================
ISLAND_ITEMS = {
    "empty": {
        "emoji": "🌿",
        "price": 0,
        "cat": "terrain",
        "FR": "Herbe sauvage",
        "DE": "Wiese",
        "quote_FR": "",
        "quote_DE": "",
    },
    "tent": {
        "emoji": "⛺",
        "price": 0,
        "cat": "building",
        "FR": "Tente d'accueil",
        "DE": "Start-Zelt",
        "quote_FR": "Bienvenue sur ton île de maths !",
        "quote_DE": "Willkommen auf deiner Mathe-Insel!",
    },
    "pine": {
        "emoji": "🌲",
        "price": 0,
        "cat": "nature",
        "FR": "Sapin parfumé",
        "DE": "Tannenbaum",
        "quote_FR": "L'air de l'île est si frais !",
        "quote_DE": "Die Inselluft ist so frisch!",
    },
    "flower": {
        "emoji": "🌼",
        "price": 0,
        "cat": "nature",
        "FR": "Fleurs jaunes",
        "DE": "Wiesenblumen",
        "quote_FR": "Des fleurs pour fêter chaque bonne réponse !",
        "quote_DE": "Blumen für jede richtige Antwort!",
    },
    "sakura": {
        "emoji": "🌸",
        "price": 15,
        "cat": "nature",
        "FR": "Cerisier en fleurs",
        "DE": "Kirschblütenbaum",
        "quote_FR": "Les pétales de sakura portent chance en contrôle !",
        "quote_DE": "Kirschblüten bringen Glück bei der Klassenarbeit!",
    },
    "apple_tree": {
        "emoji": "🍎",
        "price": 20,
        "cat": "nature",
        "FR": "Pommier fruitier",
        "DE": "Apfelbaum",
        "quote_FR": "Des pommes bien rondes pour compter les fractions !",
        "quote_DE": "Perfekt zum Bruchrechnen!",
    },
    "pond": {
        "emoji": "🪷",
        "price": 30,
        "cat": "nature",
        "FR": "Étang aux nénuphars",
        "DE": "Seerosenteich",
        "quote_FR": "Chut... le nénuphar double de taille chaque jour !",
        "quote_DE": "Die Seerose verdoppelt sich jeden Tag!",
    },
    "nook": {
        "emoji": "🦝",
        "price": 35,
        "cat": "villager",
        "FR": "Tom Nook (Boutique)",
        "DE": "Tom Nook",
        "quote_FR": "Oui oui ! Chaque exercice réussi rapporte des Clochettes !",
        "quote_DE": "Ja, ja! Jede gelöste Aufgabe bringt Sternis!",
    },
    "isabelle": {
        "emoji": "🐶",
        "price": 40,
        "cat": "villager",
        "FR": "Marie (Mairie)",
        "DE": "Melinda (Rathaus)",
        "quote_FR": "Bonjour ! N'oublie pas ta Quête du Jour pour avoir 5 étoiles !",
        "quote_DE": "Hallo! Vergiss deine heutige Insel-Quest nicht!",
    },
    "cottage": {
        "emoji": "🏡",
        "price": 50,
        "cat": "building",
        "FR": "Maison douillette",
        "DE": "Gemütliches Haus",
        "quote_FR": "Ta grande maison est prête ! Quel bel abri !",
        "quote_DE": "Dein eigenes Inselhaus steht bereit!",
    },
    "celeste": {
        "emoji": "🦉",
        "price": 60,
        "cat": "villager",
        "FR": "Céleste (Astronomie)",
        "DE": "Eufemia",
        "quote_FR": "Les angles et les triangles dessinent des constellations dans le ciel !",
        "quote_DE": "Dreiecke und Winkel bilden Sternbilder am Himmel!",
    },
    "kk": {
        "emoji": "🎸",
        "price": 75,
        "cat": "villager",
        "FR": "Kéké Laglisse",
        "DE": "K.K. Slider",
        "quote_FR": "Cool ! Enchaîne un Combo x5 et je te joue un concert !",
        "quote_DE": "Cool! Bei einer 5er-Kombo gibt's ein Konzert!",
    },
    "lighthouse": {
        "emoji": "🗼",
        "price": 85,
        "cat": "building",
        "FR": "Phare du cap",
        "DE": "Leuchtturm",
        "quote_FR": "Le phare éclaire tous les défis de géométrie !",
        "quote_DE": "Der Leuchtturm zeigt dir den Weg!",
    },
    "museum": {
        "emoji": "🏛️",
        "price": 100,
        "cat": "building",
        "FR": "Musée des Maths",
        "DE": "Mathe-Museum",
        "quote_FR": "Thibou expose toutes tes découvertes iParcours !",
        "quote_DE": "Eugen sammelt hier alle deine Erfolge!",
    },
    "ferris": {
        "emoji": "🎡",
        "price": 120,
        "cat": "building",
        "FR": "Grande Roue",
        "DE": "Riesenrad",
        "quote_FR": "La fête foraine est ouverte sur ton île !",
        "quote_DE": "Riesenrad-Spaß auf deiner Mathe-Insel!",
    },
}


def compute_island_stars(inventory: list[str]) -> int:
    owned_paid = [k for k in inventory if ISLAND_ITEMS.get(k, {}).get("price", 0) > 0]
    if len(owned_paid) >= 8:
        return 5
    if len(owned_paid) >= 5:
        return 4
    if len(owned_paid) >= 3:
        return 3
    if len(owned_paid) >= 1:
        return 2
    return 1


def render_island_html(island_grid: list[str], island_name: str, owner_name: str, owner_avatar: str, inventory: list[str]) -> str:
    stars = compute_island_stars(inventory)
    star_icons = "⭐" * stars + "☆" * (5 - stars)
    tiles_html = ""
    for item_id in island_grid[:8]:
        meta = ISLAND_ITEMS.get(item_id, ISLAND_ITEMS["empty"])
        cls = "lfa-tile-empty" if item_id == "empty" else "lfa-tile-filled"
        tiles_html += (
            f'<div class="lfa-island-tile {cls}">'
            f'<div class="lfa-tile-emoji">{meta["emoji"]}</div>'
            f'<div class="lfa-tile-name">{meta["FR"]}</div>'
            f'</div>'
        )
    return f"""
    <div class="lfa-island-board">
        <div class="lfa-island-header">
            <span>🏝️ <strong>{island_name}</strong> · {owner_avatar} {owner_name}</span>
            <span>{star_icons}</span>
        </div>
        <div class="lfa-island-grid">
            {tiles_html}
        </div>
    </div>
    """


def get_villager_greeting(inventory: list[str], lang: str = "FR") -> tuple[str, str]:
    villagers = [k for k in inventory if ISLAND_ITEMS.get(k, {}).get("cat") == "villager"]
    if not villagers:
        villagers = ["tent"]
    pick = random.choice(villagers)
    meta = ISLAND_ITEMS[pick]
    return f"{meta['emoji']} {meta[lang]}", meta[f"quote_{lang}"]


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
    island_stars = compute_island_stars(stats.get("inventory", []))

    defs = [
        {
            "icon": "⛺",
            "unlocked": total_correct >= 1,
            "FR": "Premier Campement",
            "DE": "Erstes Zelt",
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
            "FR": "Concert de Kéké",
            "DE": "K.K.-Konzert (x5)",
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
            "icon": "🏝️",
            "unlocked": island_stars >= 3,
            "FR": "Île 3 Étoiles",
            "DE": "3-Sterne-Insel",
            "desc_FR": "Acheter 3 décors Nook",
            "desc_DE": "3 Insel-Items kaufen",
        },
        {
            "icon": "🔔",
            "unlocked": stats.get("coins", 0) >= 50,
            "FR": "Plein de Clochettes",
            "DE": "Sterni-Sammler",
            "desc_FR": "Avoir 50 Clochettes en poche",
            "desc_DE": "50 Sternis besitzen",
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


def inject_custom_css():
    st.markdown(
        """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        /* 动森风整体浅奶油底 + 柔和木纹绿点缀 */
        .stApp {
            background-color: #FCF8EC;
        }
        section[data-testid="stSidebar"] {
            background-color: #F2EAD3;
            border-right: 2px solid #DFD3B4;
        }

        /* iPad 友好大圆角 Nook 按钮 */
        .stButton > button {
            min-height: 48px;
            border-radius: 16px !important;
            font-weight: 700 !important;
            font-size: 1.02rem !important;
            border: 2px solid rgba(45, 106, 79, 0.2) !important;
            transition: transform 0.12s ease, box-shadow 0.12s ease;
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 14px rgba(45, 106, 79, 0.18);
        }

        /* 动森 NookPhone 英雄横幅 */
        .lfa-hero {
            background: linear-gradient(135deg, #2D6A4F 0%, #52B788 60%, #74C69D 100%);
            color: #FFFFFF;
            padding: 1.3rem 1.5rem;
            border-radius: 22px;
            border: 3px solid #D8F3DC;
            margin-bottom: 1rem;
            box-shadow: 0 8px 22px rgba(45, 106, 79, 0.22);
        }
        .lfa-hero h2 {
            margin: 0 0 0.25rem 0;
            color: #FFFFFF !important;
            font-size: 1.55rem;
        }
        .lfa-hero p {
            margin: 0;
            opacity: 0.96;
            font-size: 0.98rem;
        }

        /* 岛屿全景卡片 (Animal Crossing Island Diorama) */
        .lfa-island-board {
            background: linear-gradient(180deg, #90E0EF 0%, #ADE8F4 26%, #B7E4C7 27%, #95D5B2 100%);
            border: 3px solid #52B788;
            border-radius: 22px;
            padding: 1rem 1.2rem;
            margin-bottom: 1rem;
            box-shadow: 0 6px 18px rgba(45, 106, 79, 0.15);
            color: #1B4332;
        }
        .lfa-island-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(255, 252, 242, 0.9);
            padding: 0.45rem 0.9rem;
            border-radius: 999px;
            margin-bottom: 0.85rem;
            font-size: 1rem;
            border: 2px solid #74C69D;
        }
        .lfa-island-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 10px;
        }
        .lfa-island-tile {
            border-radius: 16px;
            padding: 0.65rem 0.35rem;
            text-align: center;
            transition: transform 0.15s ease;
        }
        .lfa-tile-filled {
            background: rgba(255, 253, 247, 0.88);
            border: 2px solid #74C69D;
            box-shadow: 0 3px 8px rgba(27, 67, 50, 0.1);
        }
        .lfa-tile-empty {
            background: rgba(216, 243, 220, 0.48);
            border: 2px dashed #74C69D;
            opacity: 0.8;
        }
        .lfa-tile-emoji {
            font-size: 2.1rem;
            line-height: 1.2;
        }
        .lfa-tile-name {
            font-size: 0.78rem;
            font-weight: 700;
            color: #1B4332;
            margin-top: 2px;
        }

        /* 居民气泡对话 */
        .lfa-villager-bubble {
            background: #FFFDF7;
            border: 2px solid #F59E0B;
            border-radius: 18px;
            padding: 0.7rem 1rem;
            margin-bottom: 0.85rem;
            color: #451A03;
            font-weight: 600;
            box-shadow: 0 3px 10px rgba(245, 158, 11, 0.12);
        }

        /* 连击胶囊 */
        .lfa-combo-pill {
            display: inline-block;
            background: linear-gradient(90deg, #F59E0B, #EA580C);
            color: white;
            padding: 0.35rem 0.95rem;
            border-radius: 999px;
            font-weight: 800;
            font-size: 0.95rem;
            margin-bottom: 0.5rem;
            box-shadow: 0 3px 10px rgba(234, 88, 12, 0.28);
        }

        /* 徽章卡片 */
        .lfa-badge {
            border-radius: 16px;
            padding: 0.7rem 0.85rem;
            text-align: center;
            border: 2px solid #DFD3B4;
            background: #FFFDF7;
            color: #1F2937;
            margin-bottom: 0.5rem;
        }
        .lfa-badge.unlocked {
            background: linear-gradient(135deg, #FEF9C3, #DCFCE7);
            border-color: #EAB308;
        }
        .lfa-badge.locked {
            opacity: 0.52;
        }

        /* 趣味数学积木 */
        .lfa-pyramid-row {
            display: flex;
            justify-content: center;
            gap: 8px;
            margin: 6px 0;
        }
        .lfa-brick {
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
        }
        .lfa-brick-q {
            background: linear-gradient(135deg, #FEF08A, #FDE047);
            border: 2px dashed #CA8A04;
            color: #854D0E;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

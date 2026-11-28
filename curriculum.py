import random
from decimal import Decimal
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
)

# ==========================================
# 1. LFA Buc 6ème 法德数学核心术语对照表
# ==========================================
GLOSSARY = {
    "Opérations & Nombres / Grundrechenarten": {
        "la somme / additionner": "die Summe / addieren",
        "la différence / soustraire": "die Differenz / subtrahieren",
        "le produit / multiplier": "das Produkt / multiplizieren",
        "le quotient / diviser": "der Quotient / dividieren",
        "le reste (division euclidienne)": "der Rest (Division mit Rest)",
        "les parenthèses": "die Klammern",
        "la priorité des opérations": "Punkt-vor-Strich-Regel",
        "un nombre décimal": "eine Dezimalzahl",
        "la virgule": "das Komma",
    },
    "Fractions / Bruchrechnung": {
        "la fraction": "der Bruch",
        "le numérateur": "der Zähler",
        "le dénominateur": "der Nenner",
        "simplifier une fraction": "einen Bruch kürzen",
        "une fraction irréductible": "ein vollständig gekürzter Bruch",
        "prendre une fraction d'une quantité": "einen Bruchteil einer Größe berechnen",
    },
    "Proportionnalité / Proportionalität": {
        "la proportionnalité": "die Proportionalität",
        "le tableau de proportionnalité": "die Zuordnungstabelle",
        "le passage à l'unité (règle de trois)": "der Dreisatz",
        "un pourcentage (%)": "ein Prozentsatz (%)",
    },
    "Géométrie & Mesures / Geometrie & Größen": {
        "le périmètre": "der Umfang",
        "l'aire (la surface)": "der Flächeninhalt",
        "la longueur / la largeur": "die Länge / die Breite",
        "le triangle rectangle": "das rechtwinklige Dreieck",
        "l'angle droit / aigu / obtus": "der rechte / spitze / stumpfe Winkel",
        "la médiatrice": "die Mittelsenkrechte",
        "la symétrie axiale": "die Achsensymmetrie",
    },
}

# ==========================================
# 2. 6ème 章节目录（自动同步到练习与模拟考下拉框）
# ==========================================
TOPICS = {
    "priorites": {
        "FR": "1. Priorités opératoires",
        "DE": "1. Punkt-vor-Strich & Klammern",
    },
    "decimaux_10": {
        "FR": "2. Décimaux (× et ÷ par 10, 100, 1000)",
        "DE": "2. Dezimalzahlen (× und ÷ mit 10, 100, 1000)",
    },
    "division_eucl": {
        "FR": "3. Division euclidienne (Quotient & Reste)",
        "DE": "3. Division mit Rest",
    },
    "fractions_quantite": {
        "FR": "4. Fraction d'une quantité",
        "DE": "4. Bruchteil einer Größe",
    },
    "proportionnalite": {
        "FR": "5. Proportionnalité & Pourcentages",
        "DE": "5. Dreisatz & Prozentrechnung",
    },
    "aires_perimetres": {
        "FR": "6. Périmètres & Aires (Rectangle / Triangle)",
        "DE": "6. Umfang & Flächeninhalt",
    },
}


def _fmt_dec(val: Decimal) -> str:
    """将 Decimal 格式化为法德习惯的逗号小数，去除多余尾随 0"""
    s = format(val.normalize(), "f")
    return s.replace(".", ",")


# ==========================================
# 3. 动态出题引擎
# ==========================================
def generate_question(topic: str, lang: str = "FR") -> dict:
    # --- 1. 运算优先级 (Priorités opératoires / Punkt-vor-Strich) ---
    if topic == "priorites":
        a = random.randint(2, 15)
        b = random.randint(2, 9)
        c = random.randint(2, 9)
        pattern = random.choice(["add_mul", "sub_mul", "paren_mul"])

        if pattern == "add_mul":
            ans = a + b * c
            latex_expr = rf"{a} + {b} \times {c}"
            exp_fr = f"La multiplication est prioritaire : {b} × {c} = {b*c}, puis {a} + {b*c} = `{ans}`."
            exp_de = f"Punkt vor Strich: Zuerst {b} · {c} = {b*c}, dann {a} + {b*c} = `{ans}`."
        elif pattern == "sub_mul":
            # 保证结果为正数，符合 6ème 尚未深入学负数的进度
            a = b * c + random.randint(1, 20)
            ans = a - b * c
            latex_expr = rf"{a} - {b} \times {c}"
            exp_fr = f"La multiplication est prioritaire : {b} × {c} = {b*c}, puis {a} - {b*c} = `{ans}`."
            exp_de = f"Punkt vor Strich: Zuerst {b} · {c} = {b*c}, dann {a} - {b*c} = `{ans}`."
        else:
            ans = (a + b) * c
            latex_expr = rf"({a} + {b}) \times {c}"
            exp_fr = f"Les parenthèses d'abord : {a} + {b} = {a+b}, puis {a+b} × {c} = `{ans}`."
            exp_de = f"Klammern zuerst: {a} + {b} = {a+b}, dann {a+b} · {c} = `{ans}`."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": "Calcule en respectant les priorités opératoires :" if lang == "FR" else "Berechne unter Beachtung der Rechenregeln:",
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp_fr if lang == "FR" else exp_de,
            "terms": GLOSSARY["Opérations & Nombres / Grundrechenarten"],
            "placeholder": "ex: 24" if lang == "FR" else "z.B. 24",
        }

    # --- 2. 小数乘除 10, 100, 1000 ---
    elif topic == "decimaux_10":
        base = Decimal(random.randint(12, 985)) / Decimal(random.choice([10, 100]))
        factor = Decimal(random.choice([10, 100, 1000]))
        op = random.choice(["mul", "div"])

        if op == "mul":
            ans = base * factor
            latex_expr = rf"{_fmt_dec(base)} \times {int(factor)}"
            exp_fr = f"Multiplier par {int(factor)} décale la virgule vers la droite : `{_fmt_dec(ans)}`."
            exp_de = f"Multiplizieren mit {int(factor)} verschiebt das Komma nach rechts: `{_fmt_dec(ans)}`."
        else:
            ans = base / factor
            latex_expr = rf"{_fmt_dec(base)} \div {int(factor)}"
            exp_fr = f"Diviser par {int(factor)} décale la virgule vers la gauche : `{_fmt_dec(ans)}`."
            exp_de = f"Dividieren durch {int(factor)} verschiebt das Komma nach links: `{_fmt_dec(ans)}`."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": "Calcule mentalement :" if lang == "FR" else "Rechne im Kopf:",
            "latex": latex_expr,
            "answer": format(ans.normalize(), "f"),
            "explanation": exp_fr if lang == "FR" else exp_de,
            "terms": GLOSSARY["Opérations & Nombres / Grundrechenarten"],
            "placeholder": "ex: 34,5" if lang == "FR" else "z.B. 34,5",
        }

    # --- 3. 带余除法 (Division euclidienne / Division mit Rest) ---
    elif topic == "division_eucl":
        divisor = random.randint(4, 12)
        quotient = random.randint(3, 15)
        remainder = random.randint(1, divisor - 1)
        dividend = divisor * quotient + remainder
        ask_for = random.choice(["quotient", "reste"])

        if ask_for == "quotient":
            ans = quotient
            prompt_fr = f"Dans la division euclidienne de {dividend} par {divisor}, quel est le **quotient** entier ?"
            prompt_de = f"Berechne die Division mit Rest von {dividend} durch {divisor}. Wie groß ist der ganzzahlige **Quotient**?"
        else:
            ans = remainder
            prompt_fr = f"Dans la division euclidienne de {dividend} par {divisor}, quel est le **reste** ?"
            prompt_de = f"Berechne die Division mit Rest von {dividend} durch {divisor}. Wie groß ist der **Rest**?"

        exp_fr = f"{dividend} = {divisor} × {quotient} + {remainder} (Quotient = {quotient}, Reste = {remainder})."
        exp_de = f"{dividend} : {divisor} = {quotient} Rest {remainder} (denn {divisor} · {quotient} + {remainder} = {dividend})."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt_fr if lang == "FR" else prompt_de,
            "latex": rf"{dividend} \div {divisor}",
            "answer": str(ans),
            "explanation": exp_fr if lang == "FR" else exp_de,
            "terms": GLOSSARY["Opérations & Nombres / Grundrechenarten"],
            "placeholder": "ex: 5" if lang == "FR" else "z.B. 5",
        }

    # --- 4. 分数求部分量 (Fraction d'une quantité / Bruchteil einer Größe) ---
    elif topic == "fractions_quantite":
        den = random.choice([2, 3, 4, 5, 6, 8, 10])
        num = random.randint(1, den - 1)
        # 约分保证题目规范
        frac = sp.Rational(num, den)
        num, den = frac.p, frac.q
        unit_val = random.randint(3, 15)
        total = den * unit_val
        ans = num * unit_val
        unit_label = random.choice(["€", "km", "g", "L"])

        prompt_fr = f"Calcule la quantité suivante (donne uniquement le nombre, sans l'unité {unit_label}) :"
        prompt_de = f"Berechne den folgenden Bruchteil (gib nur die Zahl ohne Einheit {unit_label} an):"
        latex_expr = rf"\frac{{{num}}}{{{den}}} \text{{ de }} {total}\text{{ {unit_label}}}" if lang == "FR" else rf"\frac{{{num}}}{{{den}}} \text{{ von }} {total}\text{{ {unit_label}}}"

        exp_fr = f"On divise par le dénominateur : {total} ÷ {den} = {unit_val}, puis on multiplie par le numérateur : {unit_val} × {num} = `{ans}`."
        exp_de = f"Durch den Nenner teilen: {total} : {den} = {unit_val}, dann mit dem Zähler multiplizieren: {unit_val} · {num} = `{ans}`."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt_fr if lang == "FR" else prompt_de,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp_fr if lang == "FR" else exp_de,
            "terms": GLOSSARY["Fractions / Bruchrechnung"],
            "placeholder": "ex: 18" if lang == "FR" else "z.B. 18",
        }

    # --- 5. 比例与百分数 (Proportionnalité & Pourcentages / Dreisatz) ---
    elif topic == "proportionnalite":
        mode = random.choice(["dreisatz", "percent"])
        if mode == "dreisatz":
            unit_price = random.randint(2, 7)
            q1 = random.randint(2, 5)
            q2 = random.randint(6, 12)
            p1 = q1 * unit_price
            ans = q2 * unit_price

            prompt_fr = f"{q1} cahiers identiques coûtent {p1} €. Combien coûtent {q2} cahiers ? (nombre uniquement)"
            prompt_de = f"{q1} gleiche Hefte kosten {p1} €. Wie viel kosten {q2} Hefte? (nur die Zahl)"
            latex_expr = rf"{q1} \longrightarrow {p1}\text{{ €}} \quad\Longrightarrow\quad {q2} \longrightarrow \; ?"
            exp_fr = f"Prix d'un cahier : {p1} ÷ {q1} = {unit_price} €. Pour {q2} cahiers : {q2} × {unit_price} = `{ans}` €."
            exp_de = f"Dreisatz: 1 Heft kostet {p1} : {q1} = {unit_price} €. {q2} Hefte kosten {q2} · {unit_price} = `{ans}` €."
        else:
            pct = random.choice([10, 20, 25, 50, 75])
            base = random.choice([40, 60, 80, 120, 200, 400])
            ans = (base * pct) // 100

            prompt_fr = f"Calcule {pct} % de {base} :"
            prompt_de = f"Berechne {pct} % von {base}:"
            latex_expr = rf"{pct}\% \text{{ de }} {base}" if lang == "FR" else rf"{pct}\% \text{{ von }} {base}"
            exp_fr = f"{pct} % = {pct}/100. Donc ({base} × {pct}) ÷ 100 = `{ans}`."
            exp_de = f"{pct} % entspricht {pct}/100. Also ({base} · {pct}) : 100 = `{ans}`."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt_fr if lang == "FR" else prompt_de,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp_fr if lang == "FR" else exp_de,
            "terms": GLOSSARY["Proportionnalité / Proportionalität"],
            "placeholder": "ex: 30" if lang == "FR" else "z.B. 30",
        }

    # --- 6. 周长与面积 (Périmètres & Aires / Umfang & Flächeninhalt) ---
    elif topic == "aires_perimetres":
        shape = random.choice(["rect_perim", "rect_aire", "tri_aire"])
        L = random.randint(5, 14)
        l = random.randint(2, L - 1)

        if shape == "rect_perim":
            ans = 2 * (L + l)
            prompt_fr = f"Un rectangle a une longueur de {L} cm et une largeur de {l} cm. Calcule son **périmètre** (en cm, nombre uniquement) :"
            prompt_de = f"Ein Rechteck ist {L} cm lang und {l} cm breit. Berechne seinen **Umfang** (in cm, nur die Zahl):"
            latex_expr = rf"L = {L}\text{{ cm}}, \quad l = {l}\text{{ cm}} \quad \Rightarrow \quad P = ?"
            exp_fr = f"P = 2 × (L + l) = 2 × ({L} + {l}) = `{ans}` cm."
            exp_de = f"U = 2 · (a + b) = 2 · ({L} + {l}) = `{ans}` cm."
        elif shape == "rect_aire":
            ans = L * l
            prompt_fr = f"Un rectangle a une longueur de {L} cm et une largeur de {l} cm. Calcule son **aire** (en cm², nombre uniquement) :"
            prompt_de = f"Ein Rechteck ist {L} cm lang und {l} cm breit. Berechne seinen **Flächeninhalt** (in cm², nur die Zahl):"
            latex_expr = rf"L = {L}\text{{ cm}}, \quad l = {l}\text{{ cm}} \quad \Rightarrow \quad \mathcal{{A}} = ?"
            exp_fr = f"Aire = L × l = {L} × {l} = `{ans}` cm²."
            exp_de = f"A = a · b = {L} · {l} = `{ans}` cm²."
        else:
            # 保证直角三角形面积为整数
            if (L * l) % 2 != 0:
                L += 1
            ans = (L * l) // 2
            prompt_fr = f"Un triangle rectangle a des côtés de l'angle droit de {L} cm et {l} cm. Calcule son **aire** (en cm², nombre uniquement) :"
            prompt_de = f"Ein rechtwinkliges Dreieck hat die Katheten a = {L} cm und b = {l} cm. Berechne den **Flächeninhalt** (in cm², nur die Zahl):"
            latex_expr = rf"a = {L}\text{{ cm}}, \quad b = {l}\text{{ cm}} \quad \Rightarrow \quad \mathcal{{A}} = ?"
            exp_fr = f"Aire d'un triangle rectangle = (a × b) ÷ 2 = ({L} × {l}) ÷ 2 = `{ans}` cm²."
            exp_de = f"A = (a · b) : 2 = ({L} · {l}) : 2 = `{ans}` cm²."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt_fr if lang == "FR" else prompt_de,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp_fr if lang == "FR" else exp_de,
            "terms": GLOSSARY["Géométrie & Mesures / Geometrie & Größen"],
            "placeholder": "ex: 24" if lang == "FR" else "z.B. 24",
        }

    raise ValueError(f"Unknown topic: {topic}")


# ==========================================
# 4. SymPy 智能判题引擎
# ==========================================
def check_answer(user_input: str, correct_str: str) -> tuple[bool, str]:
    """自动兼容法德小数逗号(0,5)、空格、等号前缀以及等价分数/小数"""
    if not user_input or not user_input.strip():
        return False, "empty"

    cleaned = user_input.strip().replace(",", ".").replace(" ", "")
    if "=" in cleaned:
        cleaned = cleaned.split("=")[-1]

    transformations = standard_transformations + (implicit_multiplication_application,)
    try:
        user_expr = parse_expr(cleaned, transformations=transformations)
        correct_expr = parse_expr(correct_str, transformations=transformations)
        is_correct = sp.simplify(user_expr - correct_expr) == 0
        return bool(is_correct), "ok"
    except Exception:
        return False, "parse_error"

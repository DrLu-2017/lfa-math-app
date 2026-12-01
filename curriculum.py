import random
from decimal import Decimal
from fractions import Fraction

# ==========================================
# 0. iParcours Maths 6e (Édition 2025) 四大领域
# ==========================================
DOMAINS = {
    "nombres": {
        "color": "#EA580C",
        "badge": "🟠",
        "FR": "Nombres et calculs (N1–N6)",
        "DE": "Zahlen & Rechnen (N1–N6)",
    },
    "geometrie": {
        "color": "#16A34A",
        "badge": "🟢",
        "FR": "Espace et géométrie (G1–G7)",
        "DE": "Raum & Geometrie (G1–G7)",
    },
    "mesures": {
        "color": "#DB2777",
        "badge": "🟣",
        "FR": "Grandeurs et mesures (M1–M2)",
        "DE": "Größen & Messen (M1–M2)",
    },
    "donnees": {
        "color": "#2563EB",
        "badge": "🔵",
        "FR": "Données & Probabilités (D1–D3)",
        "DE": "Daten & Wahrscheinlichkeit (D1–D3)",
    },
}

# ==========================================
# 1. 法德数学核心术语对照表 (对齐 iParcours 6e 2025)
# ==========================================
GLOSSARY = {
    "🟠 Nombres entiers & Décimaux (N1, N3, N4)": {
        "un nombre entier": "eine natürliche / ganze Zahl",
        "la division euclidienne": "die Division mit Rest",
        "le dividende / le diviseur": "der Dividend / der Divisor",
        "le quotient / le reste": "der Quotient / der Rest",
        "un multiple / un diviseur": "ein Vielfaches / ein Teiler",
        "divisible par 2, 3, 5, 9": "teilbar durch 2, 3, 5, 9",
        "un nombre décimal / la virgule": "eine Dezimalzahl / das Komma",
        "les dixièmes / centièmes / millièmes": "die Zehntel / Hundertstel / Tausendstel",
        "encadrer / intercaler": "eingrenzen / dazwischen einfügen",
    },
    "🟠 Fractions & Algèbre (N2, N5, N6)": {
        "la fraction (numérateur / dénominateur)": "der Bruch (Zähler / Nenner)",
        "la demi-droite graduée": "der Zahlenstrahl",
        "réduire au même dénominateur": "auf den gleichen Nenner bringen (erweitern)",
        "simplifier une fraction": "einen Bruch kürzen",
        "prendre une fraction d'une quantité": "einen Bruchteil einer Größe berechnen",
        "un motif évolutif (étape n)": "ein wachsendes Muster (Schritt n)",
        "l'inconnue / la pensée algébrique": "die Unbekannte / algebraisches Denken",
    },
    "🟢 Espace & Géométrie (G1–G7)": {
        "le cercle / le rayon / le diamètre": "der Kreis / der Radius / der Durchmesser",
        "droites parallèles (//) / perpendiculaires (⊥)": "parallele / senkrechte Geraden",
        "la médiatrice d'un segment": "die Mittelsenkrechte einer Strecke",
        "angle aigu (<90°) / droit (90°) / obtus (>90°) / plat (180°)": "spitzer / rechter / stumpfer / gestreckter Winkel",
        "la bissectrice d'un angle": "die Winkelhalbierende",
        "la symétrie axiale": "die Achsensymmetrie",
        "triangle isocèle / équilatéral / rectangle": "gleichschenkliges / gleichseitiges / rechtwinkliges Dreieck",
        "la somme des angles d'un triangle (180°)": "die Winkelsumme im Dreieck (180°)",
        "un pavé droit / un assemblage de cubes": "ein Quader / ein Würfelgebäude",
    },
    "🟣 Grandeurs, Durées & 🔵 Données/Probas (M1–M2, D1–D3)": {
        "le périmètre / l'aire": "der Umfang / der Flächeninhalt",
        "horaire / durée (h, min, s)": "Uhrzeit / Zeitspanne (Std., Min., Sek.)",
        "écriture sexagésimale (1 h 30 min)": "Zeitangabe in Stunden und Minuten",
        "la probabilité / une issue": "die Wahrscheinlichkeit / ein Ergebnis",
        "événement certain / impossible / équiprobable": "sicheres / unmögliches / gleichwahrscheinliches Ereignis",
        "la proportionnalité / l'échelle": "die Proportionalität (Dreisatz) / der Maßstab",
    },
}

# ==========================================
# 2. iParcours 6e (2025) 章节目录
# ==========================================
TOPICS = {
    "n1_entiers": {
        "domain": "nombres",
        "code": "N1",
        "FR": "N1. Nombres entiers, Division euclidienne & Divisibilité",
        "DE": "N1. Natürliche Zahlen, Division mit Rest & Teilbarkeit",
    },
    "n2_fractions": {
        "domain": "nombres",
        "code": "N2",
        "FR": "N2. Fractions : partage, quotient & proportions",
        "DE": "N2. Brüche: Anteile, Quotient & Prozente",
    },
    "n3_decimaux": {
        "domain": "nombres",
        "code": "N3",
        "FR": "N3. Nombres décimaux & Fractions décimales",
        "DE": "N3. Dezimalzahlen & Zehnerbrüche",
    },
    "n4_ops_decimaux": {
        "domain": "nombres",
        "code": "N4",
        "FR": "N4. Opérations sur les décimaux (×/÷ 10, 100...)",
        "DE": "N4. Rechnen mit Dezimalzahlen (×/÷ 10, 100...)",
    },
    "n5_fractions_ops": {
        "domain": "nombres",
        "code": "N5",
        "FR": "N5. Fractions : comparaison, + / − & pourcentages",
        "DE": "N5. Brüche vergleichen, addieren & Prozente",
    },
    "n6_algebre": {
        "domain": "nombres",
        "code": "N6",
        "FR": "N6. Algèbre & Motifs évolutifs (Nouveau 2025)",
        "DE": "N6. Algebraisches Denken & Muster (Neu 2025)",
    },
    "g1_g3_angles": {
        "domain": "geometrie",
        "code": "G1–G3",
        "FR": "G1–G3. Cercles, Droites & Angles (bissectrice)",
        "DE": "G1–G3. Kreise, Geraden & Winkel",
    },
    "g6_triangles": {
        "domain": "geometrie",
        "code": "G5–G6",
        "FR": "G5–G6. Triangles & Somme des angles (180°)",
        "DE": "G5–G6. Dreiecke & Winkelsumme (180°)",
    },
    "g7_espace": {
        "domain": "geometrie",
        "code": "G7",
        "FR": "G7. Espace : Assemblages de cubes & Volumes",
        "DE": "G7. Raumgeometrie: Würfelgebäude & Volumen",
    },
    "m1_aires": {
        "domain": "mesures",
        "code": "M1",
        "FR": "M1. Périmètres & Aires (Carré, Rectangle, Figures)",
        "DE": "M1. Umfang & Flächeninhalt",
    },
    "m2_durees": {
        "domain": "mesures",
        "code": "M2",
        "FR": "M2. Heures & Durées (Calculs d'horaires)",
        "DE": "M2. Uhrzeiten & Zeitspannen",
    },
    "d2_d3_probas_prop": {
        "domain": "donnees",
        "code": "D2–D3",
        "FR": "D2–D3. Probabilités & Proportionnalité",
        "DE": "D2–D3. Wahrscheinlichkeit & Dreisatz",
    },
}

# ==========================================
# 3. Fiches Méthodes (对应老师要求的 B. Fiches méthodes)
# ==========================================
FICHES_METHODES = {
    "n1_entiers": {
        "FR": (
            "**Division euclidienne** : $\\text{Dividende} = \\text{Diviseur} \\times \\text{Quotient} + \\text{Reste}$ avec $\\text{Reste} < \\text{Diviseur}$.\n"
            "- **Divisibilité** : par **2** (pair : 0,2,4,6,8) · par **5** (finit par 0 ou 5) · par **10** (finit par 0) · par **3** ou **9** (la **somme des chiffres** est dans la table de 3 ou de 9)."
        ),
        "DE": (
            "**Division mit Rest** : $\\text{Dividend} = \\text{Divisor} \\cdot \\text{Quotient} + \\text{Rest}$ mit $\\text{Rest} < \\text{Divisor}$.\n"
            "- **Teilbarkeitsregeln** : durch **2** (Endziffer gerade) · durch **5** (0 oder 5) · durch **3** / **9** (**Quersumme** durch 3 bzw. 9 teilbar)."
        ),
    },
    "n2_fractions": {
        "FR": (
            "**Sens quotient** : $\\frac{a}{b}$ est le nombre qui, multiplié par $b$, donne $a$ ($b \\times \\frac{a}{b} = a$).\n"
            "- **Fraction d'une quantité** : pour calculer $\\frac{a}{b}$ d'un total, on fait $(\\text{total} \\div b) \\times a$."
        ),
        "DE": (
            "**Bruch als Quotient** : $\\frac{a}{b} = a : b$, also $b \\cdot \\frac{a}{b} = a$.\n"
            "- **Bruchteil einer Größe** : $\\frac{a}{b}$ von $G$ berechnet man durch $(G : b) \\cdot a$."
        ),
    },
    "n3_decimaux": {
        "FR": (
            "**Écriture décimale** : $1 = \\frac{10}{10} = \\frac{100}{100}$.\n"
            "- Après la virgule : 1er chiffre = **dixièmes** ($0,1$), 2e = **centièmes** ($0,01$), 3e = **millièmes** ($0,001$).\n"
            "- Exemple : $4 + \\frac{3}{10} + \\frac{7}{100} = 4,37$."
        ),
        "DE": (
            "**Stellenwerttafel** : Nach dem Komma stehen **Zehntel** ($0{,}1$), **Hundertstel** ($0{,}01$), **Tausendstel** ($0{,}001$).\n"
            "- Beispiel: $4 + \\frac{3}{10} + \\frac{7}{100} = 4{,}37$."
        ),
    },
    "n4_ops_decimaux": {
        "FR": (
            "- **× 10, 100, 1000** : on décale la virgule de 1, 2 ou 3 rangs vers la **droite**.\n"
            "- **÷ 10, 100, 1000** : on décale la virgule de 1, 2 ou 3 rangs vers la **gauche**.\n"
            "- **Addition / Soustraction** : on aligne toujours les **virgules** !"
        ),
        "DE": (
            "- **· 10, 100, 1000** : Komma um 1, 2 oder 3 Stellen nach **rechts** verschieben.\n"
            "- **: 10, 100, 1000** : Komma um 1, 2 oder 3 Stellen nach **links** verschieben.\n"
            "- **Addition / Subtraktion** : Komma unter Komma schreiben!"
        ),
    },
    "n5_fractions_ops": {
        "FR": (
            "- **Même dénominateur** : $\\frac{a}{d} + \\frac{b}{d} = \\frac{a+b}{d}$ (on garde le dénominateur !).\n"
            "- **Dénominateurs multiples** : on transforme d'abord (ex. $\\frac{1}{3} = \\frac{2}{6}$) avant d'additionner.\n"
            "- **Pourcentage** : $p\\%$ de $N = \\frac{p}{100} \\times N$."
        ),
        "DE": (
            "- **Gleicher Nenner** : $\\frac{a}{d} + \\frac{b}{d} = \\frac{a+b}{d}$ (Zähler addieren, Nenner bleibt!).\n"
            "- **Verschiedene Nenner** : Zuerst erweitern (z.B. $\\frac{1}{3} = \\frac{2}{6}$).\n"
            "- **Prozentsatz** : $p\\%$ von $N = \\frac{p}{100} \\cdot N$."
        ),
    },
    "n6_algebre": {
        "FR": (
            "**Motif évolutif** : repère ce qui est **fixe** (étape 0 / départ) et ce qu'on **ajoute à chaque étape**.\n"
            "- Exemple : départ $1$ carré + $3$ carrés par étape $\\Rightarrow$ à l'étape $n$, il y a $1 + 3 \\times n$ carrés."
        ),
        "DE": (
            "**Wachsende Muster** : Suche den **Startwert** und den **Zuwachs pro Schritt**.\n"
            "- Beispiel: Start $1$ + jeweils $3$ dazu $\\Rightarrow$ bei Schritt $n$ sind es $1 + 3 \\cdot n$."
        ),
    },
    "g1_g3_angles": {
        "FR": (
            "- **Cercle** : $\\text{Diamètre} = 2 \\times \\text{Rayon}$.\n"
            "- **Angles** : droit $= 90^\\circ$, plat $= 180^\\circ$, aigu $< 90^\\circ$, obtus entre $90^\\circ$ et $180^\\circ$.\n"
            "- **Bissectrice** : demi-droite qui partage un angle en **deux angles égaux**."
        ),
        "DE": (
            "- **Kreis** : $\\text{Durchmesser } d = 2 \\cdot r$.\n"
            "- **Winkel** : rechter $= 90^\\circ$, gestreckter $= 180^\\circ$, spitzer $< 90^\\circ$, stumpfer $90^\\circ$ bis $180^\\circ$.\n"
            "- **Winkelhalbierende** : teilt einen Winkel in **zwei gleich große Winkel**."
        ),
    },
    "g6_triangles": {
        "FR": (
            "**Propriété fondamentale** : Dans tout triangle, la **somme des 3 angles vaut toujours $180^\\circ$**.\n"
            "- Triangle **équilatéral** : 3 angles de $60^\\circ$.\n"
            "- Triangle **isocèle** : les 2 angles à la base sont égaux.\n"
            "- Triangle **rectangle** : un angle de $90^\\circ$."
        ),
        "DE": (
            "**Winkelsummensatz** : In jedem Dreieck beträgt die **Summe der 3 Innenwinkel $180^\\circ$**.\n"
            "- **Gleichseitig** : $3 \\times 60^\\circ$. **Gleichschenklig** : 2 gleiche Basiswinkel. **Rechtwinklig** : ein $90^\\circ$-Winkel."
        ),
    },
    "g7_espace": {
        "FR": (
            "**Volume d'un pavé droit** : $V = \\text{Longueur} \\times \\text{largeur} \\times \\text{hauteur}$ (en cubes unités ou $\\text{cm}^3$).\n"
            "- Pour un assemblage de cubes, compte étage par étage sans oublier les cubes cachés en dessous !"
        ),
        "DE": (
            "**Volumen eines Quaders** : $V = a \\cdot b \\cdot c$ (Länge · Breite · Höhe).\n"
            "- Bei Würfelgebäuden Schicht für Schicht zählen (verdeckte Würfel unten mitzählen!)."
        ),
    },
    "m1_aires": {
        "FR": (
            "- **Rectangle** : $P = 2 \\times (L + l)$ et $\\mathcal{A} = L \\times l$.\n"
            "- **Carré** (côté $c$) : $P = 4 \\times c$ et $\\mathcal{A} = c \\times c$.\n"
            "- **Triangle rectangle** : $\\mathcal{A} = (a \\times b) \\div 2$."
        ),
        "DE": (
            "- **Rechteck** : $U = 2 \\cdot (a + b)$ und $A = a \\cdot b$.\n"
            "- **Quadrat** : $U = 4 \\cdot a$ und $A = a \\cdot a$.\n"
            "- **Rechtwinkliges Dreieck** : $A = (a \\cdot b) : 2$."
        ),
    },
    "m2_durees": {
        "FR": (
            "**Attention : $1\\text{ h} = 60\\text{ min}$** (et pas 100 !).\n"
            "- $15\\text{ min} = \\frac{1}{4}\\text{ h} = 0,25\\text{ h}$ · $30\\text{ min} = 0,5\\text{ h}$ · $45\\text{ min} = 0,75\\text{ h}$.\n"
            "- Pour calculer une durée, passe par l'heure pleine (méthode des bonds)."
        ),
        "DE": (
            "**Achtung: $1\\text{ Std.} = 60\\text{ Min.}$** (nicht 100!).\n"
            "- $15\\text{ Min.} = 0{,}25\\text{ h}$ · $30\\text{ Min.} = 0{,}5\\text{ h}$ · $45\\text{ Min.} = 0{,}75\\text{ h}$.\n"
            "- Zeitspannen schrittweise bis zur nächsten vollen Stunde ergänzen."
        ),
    },
    "d2_d3_probas_prop": {
        "FR": (
            "- **Probabilité** (équiprobabilité) : $P = \\frac{\\text{nombre d'issues favorables}}{\\text{nombre total d'issues}}$ (entre $0$ et $1$).\n"
            "- **Proportionnalité** : passage à l'unité (retour à $1$) ou coefficient multiplicateur."
        ),
        "DE": (
            "- **Wahrscheinlichkeit** : $P = \\frac{\\text{günstige Ergebnisse}}{\\text{mögliche Ergebnisse}}$ (Bruch zwischen $0$ und $1$).\n"
            "- **Dreisatz** : erst auf $1$ Einheit zurückrechnen, dann multiplizieren."
        ),
    },
}


def _fmt_dec(val: Decimal) -> str:
    """将 Decimal 格式化为法德习惯的逗号小数，去除多余尾随 0"""
    s = format(val.normalize(), "f")
    return s.replace(".", ",")


# ==========================================
# 4. 动态出题引擎 (iParcours 6e - 2025)
# ==========================================
def generate_fraction_subskill(subskill: str, lang: str = "FR") -> dict:
    """专门针对 Stitch 分数技能树 8 个节点的精准出题器"""
    is_fr = lang == "FR"
    terms = GLOSSARY["🟠 Fractions & Algèbre (N2, N5, N6)"]

    if subskill == "frac_partage":
        den = random.choice([4, 5, 6, 8, 10])
        taken = random.randint(1, den - 1)
        left = den - taken
        frac = Fraction(left, den)
        ans = f"{frac.numerator}/{frac.denominator}" if frac.denominator != 1 else str(frac.numerator)
        prompt = (
            f"Un gâteau est coupé en **{den} parts égales**. On mange **{taken} part(s)**. Quelle **fraction** du gâteau reste-t-il ? (ex: `3/8`)"
            if is_fr
            else f"Ein Kuchen ist in **{den} gleiche Stücke** geteilt. **{taken} Stück(e)** werden gegessen. Welcher **Bruch** bleibt übrig? (z.B. `3/8`)"
        )
        latex = rf"\frac{{{den}}}{{{den}}} - \frac{{{taken}}}{{{den}}} = \; ?"
        exp = f"Il reste {den} − {taken} = {left} parts sur {den} : `{left}/{den}`" + (f" (soit `{ans}`)." if ans != f"{left}/{den}" else ".")
        topic = "n2_fractions"

    elif subskill == "frac_num_den":
        den = random.choice([3, 4, 5, 7, 8, 9, 11])
        num = random.randint(1, den - 1)
        if num == den:
            num = 1
        ask_num = random.choice([True, False])
        ans = str(num if ask_num else den)
        if ask_num:
            prompt = (
                "Dans cette fraction, quel est le **numérateur** (le nombre de parts prises) ?"
                if is_fr
                else "Wie heißt der **Zähler** dieses Bruchs?"
            )
        else:
            prompt = (
                "Dans cette fraction, quel est le **dénominateur** (en combien de parts l'unité est partagée) ?"
                if is_fr
                else "Wie heißt der **Nenner** dieses Bruchs?"
            )
        latex = rf"\frac{{{num}}}{{{den}}}"
        exp = (
            f"En haut = numérateur (`{num}`), en bas = dénominateur (`{den}`)."
            if is_fr
            else f"Oben = Zähler (`{num}`), unten = Nenner (`{den}`)."
        )
        topic = "n2_fractions"

    elif subskill == "frac_equiv":
        den1 = random.choice([2, 3, 4, 5, 7])
        num1 = random.randint(1, den1 - 1)
        k = random.choice([2, 3, 4, 5])
        den2 = den1 * k
        ans = str(num1 * k)
        prompt = (
            "Complète pour obtenir deux **fractions équivalentes** (trouve le nombre manquant) :"
            if is_fr
            else "Ergänze die fehlende Zahl für **gleichwertige Brüche**:"
        )
        latex = rf"\frac{{{num1}}}{{{den1}}} = \frac{{\square}}{{{den2}}}"
        exp = f"On multiplie haut et bas par {k} : {num1} × {k} = `{ans}`."
        topic = "n2_fractions"

    elif subskill == "frac_simplif":
        base = Fraction(random.randint(1, 5), random.choice([2, 3, 4, 5, 7]))
        while base.denominator == 1:
            base = Fraction(random.randint(1, 5), random.choice([2, 3, 4, 5, 7]))
        k = random.choice([2, 3, 4, 5])
        big_n, big_d = base.numerator * k, base.denominator * k
        ans = f"{base.numerator}/{base.denominator}"
        prompt = (
            "Simplifie cette fraction au maximum (forme irréductible `a/b`) :"
            if is_fr
            else "Kürze diesen Bruch vollständig (Antwort als `a/b`):"
        )
        latex = rf"\frac{{{big_n}}}{{{big_d}}} = \frac{{\square}}{{\square}}"
        exp = f"On divise le numérateur et le dénominateur par {k} : `{big_n} ÷ {k} = {base.numerator}` et `{big_d} ÷ {k} = {base.denominator}` → `{ans}`."
        topic = "n5_fractions_ops"

    elif subskill == "frac_meme_den":
        d1 = random.choice([2, 3, 4])
        k = random.choice([2, 3])
        d2 = d1 * k
        a = random.randint(1, d1 - 1)
        b = random.randint(1, d2 - a * k) if d2 - a * k >= 1 else 1
        frac = Fraction(a, d1) + Fraction(b, d2)
        ans = f"{frac.numerator}/{frac.denominator}" if frac.denominator != 1 else str(frac.numerator)
        prompt = (
            f"Mets les deux fractions au **même dénominateur ({d2})** puis additionne (réponse `a/b`) :"
            if is_fr
            else f"Bringe beide Brüche auf den **gleichen Nenner ({d2})** und addiere (`a/b`):"
        )
        latex = rf"\frac{{{a}}}{{{d1}}} + \frac{{{b}}}{{{d2}}}"
        exp = f"$\\frac{{{a}}}{{{d1}}} = \\frac{{{a*k}}}{{{d2}}}$, puis $\\frac{{{a*k}}}{{{d2}}} + \\frac{{{b}}}{{{d2}}} = \\frac{{{a*k+b}}}{{{d2}}}$ (`{ans}`)."
        topic = "n5_fractions_ops"

    elif subskill == "frac_add_sub":
        den = random.choice([5, 7, 8, 9, 10])
        is_add = random.choice([True, False])
        if is_add:
            a = random.randint(1, den - 2)
            b = random.randint(1, den - a)
            frac = Fraction(a + b, den)
            latex = rf"\frac{{{a}}}{{{den}}} + \frac{{{b}}}{{{den}}}"
            raw_top = a + b
        else:
            a = random.randint(3, den - 1)
            b = random.randint(1, a - 1)
            frac = Fraction(a - b, den)
            latex = rf"\frac{{{a}}}{{{den}}} - \frac{{{b}}}{{{den}}}"
            raw_top = a - b
        ans = f"{frac.numerator}/{frac.denominator}" if frac.denominator != 1 else str(frac.numerator)
        prompt = (
            "Calcule cette somme ou différence de fractions (réponse `a/b`) :"
            if is_fr
            else "Berechne diese Bruch-Aufgabe (Antwort als `a/b`):"
        )
        exp = f"Même dénominateur {den} → `{raw_top}/{den}`" + (f" = `{ans}`." if ans != f"{raw_top}/{den}" else ".")
        topic = "n5_fractions_ops"

    elif subskill == "frac_quantite":
        den = random.choice([3, 4, 5, 6, 8])
        num = random.randint(1, den - 1)
        frac = Fraction(num, den)
        num, den = frac.numerator, frac.denominator
        unit_val = random.randint(3, 12)
        total = den * unit_val
        ans = str(num * unit_val)
        prompt = (
            f"🍎 **Problème du verger** : Tom a récolté **{total} pommes**. Il vend $\\frac{{{num}}}{{{den}}}$ de sa récolte. Combien de pommes a-t-il vendues ?"
            if is_fr
            else f"🍎 **Obstgarten-Aufgabe**: Tom erntet **{total} Äpfel** und verkauft $\\frac{{{num}}}{{{den}}}$ davon. Wie viele Äpfel verkauft er?"
        )
        latex = rf"\frac{{{num}}}{{{den}}} \text{{ de }} {total}\text{{ pommes}}" if is_fr else rf"\frac{{{num}}}{{{den}}} \text{{ von }} {total}\text{{ Äpfeln}}"
        exp = f"({total} ÷ {den}) × {num} = {unit_val} × {num} = `{ans}` pommes."
        topic = "n2_fractions"

    else:  # frac_boss
        # Gardien des Fractions: 2 parts données, quelle fraction reste-t-il ?
        den_big = random.choice([8, 10, 12])
        den_small = den_big // 2
        a = random.randint(1, den_big // 2 - 1)
        b = random.randint(1, den_small - 1)
        while a + 2 * b >= den_big:
            b = max(1, b - 1)
            a = max(1, a - 1)
        rem_frac = 1 - Fraction(a, den_big) - Fraction(b, den_small)
        ans = f"{rem_frac.numerator}/{rem_frac.denominator}" if rem_frac.denominator != 1 else str(rem_frac.numerator)
        prompt = (
            f"👑 **Défi du Gardien** : Un panier contient {den_big} pêches. On en donne $\\frac{{{a}}}{{{den_big}}}$ à Méli et $\\frac{{{b}}}{{{den_small}}}$ à Mélo. Quelle **fraction** reste-t-il ? (`a/b`)"
            if is_fr
            else f"👑 **Boss-Rätsel**: Ein Korb hat {den_big} Pfirsiche. Méli bekommt $\\frac{{{a}}}{{{den_big}}}$ und Mélo $\\frac{{{b}}}{{{den_small}}}$. Welcher **Bruch** bleibt übrig? (`a/b`)"
        )
        latex = rf"1 - \left(\frac{{{a}}}{{{den_big}}} + \frac{{{b}}}{{{den_small}}}\right) = \; ?"
        exp = (
            f"$\\frac{{{b}}}{{{den_small}}} = \\frac{{{2*b}}}{{{den_big}}}$. Donné : $\\frac{{{a + 2*b}}}{{{den_big}}}$. Reste : $\\frac{{{den_big - a - 2*b}}}{{{den_big}}}$ = `{ans}`."
            if is_fr
            else f"$\\frac{{{b}}}{{{den_small}}} = \\frac{{{2*b}}}{{{den_big}}}$. Übrig bleibt `{ans}`."
        )
        topic = "n5_fractions_ops"

    return {
        "topic": topic,
        "subskill": subskill,
        "lang": lang,
        "prompt": prompt,
        "latex": latex,
        "answer": ans,
        "explanation": exp,
        "terms": terms,
        "placeholder": "ex: 3/8 ou 12" if is_fr else "z.B. 3/8 oder 12",
    }


def generate_percent_subskill(subskill: str, lang: str = "FR") -> dict:
    """专门针对 Temple des Pourcentages 3个圣殿的精准出题器"""
    is_fr = lang == "FR"
    terms = GLOSSARY["🟣 Grandeurs, Durées & 🔵 Données/Probas (M1–M2, D1–D3)"]

    if subskill == "pct_atrium":
        # 50% (moitié), 25% (quart), 75% (3 quarts)
        pct = random.choice([25, 50, 75])
        base = random.choice([12, 16, 20, 24, 32, 40, 60, 80, 100, 120])
        ans = str((base * pct) // 100)
        trick_fr = "÷ 2" if pct == 50 else ("÷ 4" if pct == 25 else "(÷ 4) × 3")
        trick_de = ": 2" if pct == 50 else (": 4" if pct == 25 else "(: 4) · 3")
        prompt = (
            f"🏛️ **Atrium des Moitiés & Quarts** : Calcule **{pct} %** de **{base}** :"
            if is_fr
            else f"🏛️ **Atrium der Hälften & Viertel**: Berechne **{pct} %** von **{base}**:"
        )
        latex = rf"{pct}\% \text{{ de }} {base} = \; ?" if is_fr else rf"{pct}\% \text{{ von }} {base} = \; ?"
        exp = (
            f"Astuce : {pct} % revient à faire {base} {trick_fr} = `{ans}`."
            if is_fr
            else f"Trick: {pct} % bedeutet {base} {trick_de} = `{ans}`."
        )
        topic = "d2_d3_probas_prop"

    elif subskill == "pct_nef":
        # 10%, 20%, centièmes -> pourcentage
        if random.choice([True, False]):
            pct = random.choice([10, 20, 30, 40])
            base = random.choice([30, 50, 70, 90, 110, 150, 200])
            ans = str((base * pct) // 100)
            prompt = (
                f"🔢 **Nef des Centièmes** : Calcule **{pct} %** de **{base}** :"
                if is_fr
                else f"🔢 **Dezimal-Schiff**: Berechne **{pct} %** von **{base}**:"
            )
            latex = rf"\frac{{{pct}}}{{100}} \times {base} = \; ?"
            exp = f"10 % de {base} = {base // 10}, donc {pct} % = {pct // 10} × {base // 10} = `{ans}`."
        else:
            p = random.choice([10, 20, 25, 50, 75])
            k = random.choice([1, 2, 4])
            # ex: 1/4 = ? %, 2/10 = ? %
            frac = Fraction(p, 100)
            ans = str(p)
            prompt = (
                f"🔢 **Nef des Centièmes** : À quel **pourcentage (%)** correspond la fraction suivante ? (nombre sans %)"
                if is_fr
                else f"🔢 **Dezimal-Schiff**: Welchem **Prozentsatz (%)** entspricht dieser Bruch? (nur die Zahl)"
            )
            latex = rf"\frac{{{frac.numerator}}}{{{frac.denominator}}} = \frac{{\square}}{{100}} \quad (\text{{en }}\%)"
            exp = f"$\\frac{{{frac.numerator}}}{{{frac.denominator}}} = \\frac{{{p}}}{{100}}$ = `{p}` %."
        topic = "n5_fractions_ops"

    else:  # pct_sphinx: Rabais & Soldes (折扣后价格或折扣金额)
        price = random.choice([20, 40, 60, 80, 100, 120, 200])
        disc = random.choice([10, 20, 25, 50])
        reduction = (price * disc) // 100
        ans = str(price - reduction)
        prompt = (
            f"🦁 **Sphinx des Soldes** : Un jeu coûte **{price} €**. Il y a une **réduction de {disc} %**. Quel est le **nouveau prix soldé** (en €, nombre uniquement) ?"
            if is_fr
            else f"🦁 **Rabatt-Sphinx**: Ein Spiel kostet **{price} €** mit **{disc} % Rabatt**. Was ist der **neue Preis** (nur die Zahl)?"
        )
        latex = rf"{price}\text{{ €}} - {disc}\% = \; ?"
        exp = (
            f"Réduction : {disc} % de {price} € = {reduction} €. Nouveau prix : {price} − {reduction} = `{ans}` €."
            if is_fr
            else f"Rabatt: {disc} % von {price} € = {reduction} €. Neuer Preis: {price} − {reduction} = `{ans}` €."
        )
        topic = "d2_d3_probas_prop"

    return {
        "topic": topic,
        "subskill": subskill,
        "lang": lang,
        "prompt": prompt,
        "latex": latex,
        "answer": ans,
        "explanation": exp,
        "terms": terms,
        "placeholder": "ex: 45" if is_fr else "z.B. 45",
    }


def generate_question(topic: str, lang: str = "FR", subskill: str | None = None) -> dict:
    if subskill and subskill.startswith("frac_"):
        return generate_fraction_subskill(subskill, lang)
    if subskill and subskill.startswith("pct_"):
        return generate_percent_subskill(subskill, lang)
    # 兼容旧存档 topic key
    legacy_map = {
        "priorites": "n6_algebre",
        "decimaux_10": "n4_ops_decimaux",
        "division_eucl": "n1_entiers",
        "fractions_quantite": "n2_fractions",
        "proportionnalite": "d2_d3_probas_prop",
        "aires_perimetres": "m1_aires",
    }
    topic = legacy_map.get(topic, topic)
    is_fr = lang == "FR"

    # --- N1. Nombres entiers, division euclidienne & divisibilité ---
    if topic == "n1_entiers":
        sub = random.choice(["div_eucl", "divisibilite", "numeration"])
        if sub == "div_eucl":
            divisor = random.randint(4, 12)
            quotient = random.randint(4, 16)
            remainder = random.randint(1, divisor - 1)
            dividend = divisor * quotient + remainder
            ask_q = random.choice([True, False])
            ans = quotient if ask_q else remainder
            if ask_q:
                prompt = (
                    f"Dans la division euclidienne de {dividend} par {divisor}, quel est le **quotient** entier ?"
                    if is_fr
                    else f"Division mit Rest von {dividend} durch {divisor}: Wie groß ist der ganzzahlige **Quotient**?"
                )
            else:
                prompt = (
                    f"Dans la division euclidienne de {dividend} par {divisor}, quel est le **reste** ?"
                    if is_fr
                    else f"Division mit Rest von {dividend} durch {divisor}: Wie groß ist der **Rest**?"
                )
            latex_expr = rf"{dividend} = {divisor} \times q + r \quad (0 \le r < {divisor})"
            exp = (
                f"{dividend} = {divisor} × {quotient} + {remainder} → Quotient = `{quotient}`, Reste = `{remainder}`."
                if is_fr
                else f"{dividend} = {divisor} · {quotient} + {remainder} → Quotient = `{quotient}`, Rest = `{remainder}`."
            )
        elif sub == "divisibilite":
            crit = random.choice([3, 9])
            mult = crit * random.randint(12, 45)
            # 构造如 2_4 使数字和整除 crit (求最小缺失数字 0..9)
            a = random.randint(1, 8)
            b = random.randint(1, 8)
            rem = (a + b) % crit
            missing = (crit - rem) % crit
            ans = missing
            prompt = (
                f"Quel est le **plus petit chiffre** à placer à la place de $\\square$ pour que le nombre soit **divisible par {crit}** ?"
                if is_fr
                else f"Welche **kleinste Ziffer** muss für $\\square$ eingesetzt werden, damit die Zahl **durch {crit} teilbar** ist?"
            )
            latex_expr = rf"\overline{{{a}\,\square\,{b}}} \quad (\text{{divisible par }} {crit})" if is_fr else rf"\overline{{{a}\,\square\,{b}}} \quad (\text{{teilbar durch }} {crit})"
            s = a + b + missing
            exp = (
                f"Somme des chiffres : {a} + {missing} + {b} = {s}, qui est divisible par {crit}. Donc $\\square = $ `{missing}`."
                if is_fr
                else f"Quersumme: {a} + {missing} + {b} = {s} (durch {crit} teilbar). Also $\\square = $ `{missing}`."
            )
        else:
            thousands = random.randint(2, 19)
            hundreds = random.randint(1, 9)
            units = random.randint(1, 9)
            ans = thousands * 1000 + hundreds * 100 + units
            prompt = (
                "Écris ce nombre en chiffres (sans espace) :"
                if is_fr
                else "Schreibe diese Zahl in Ziffern:"
            )
            latex_expr = (
                rf"{thousands}\text{{ milliers}} + {hundreds}\text{{ centaines}} + {units}\text{{ unités}}"
                if is_fr
                else rf"{thousands}\text{{ Tausender}} + {hundreds}\text{{ Hunderter}} + {units}\text{{ Einer}}"
            )
            exp = f"{thousands} × 1000 + {hundreds} × 100 + {units} = `{ans}`."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp,
            "terms": GLOSSARY["🟠 Nombres entiers & Décimaux (N1, N3, N4)"],
            "placeholder": "ex: 7" if is_fr else "z.B. 7",
        }

    # --- N2. Fractions : partage, quotient & proportions ---
    elif topic == "n2_fractions":
        sub = random.choice(["quantite", "egalite", "proportion_pct"])
        if sub == "quantite":
            den = random.choice([2, 3, 4, 5, 6, 8, 10])
            num = random.randint(1, den - 1)
            frac = Fraction(num, den)
            num, den = frac.numerator, frac.denominator
            unit_val = random.randint(3, 14)
            total = den * unit_val
            ans = num * unit_val
            unit = random.choice(["€", "m", "L", "g"])
            prompt = (
                f"Calcule cette fraction d'une quantité (nombre sans l'unité {unit}) :"
                if is_fr
                else f"Berechne den Bruchteil (nur die Zahl ohne {unit}):"
            )
            latex_expr = rf"\frac{{{num}}}{{{den}}} \text{{ de }} {total}\text{{ {unit}}}" if is_fr else rf"\frac{{{num}}}{{{den}}} \text{{ von }} {total}\text{{ {unit}}}"
            exp = (
                f"({total} ÷ {den}) × {num} = {unit_val} × {num} = `{ans}`."
                if is_fr
                else f"({total} : {den}) · {num} = {unit_val} · {num} = `{ans}`."
            )
        elif sub == "egalite":
            den1 = random.choice([2, 3, 4, 5, 7])
            num1 = random.randint(1, den1 + 2)
            k = random.randint(2, 6)
            den2 = den1 * k
            ans = num1 * k
            prompt = (
                "Complète l'égalité de fractions (trouve le nombre manquant) :"
                if is_fr
                else "Ergänze den fehlenden Zähler beim Erweitern:"
            )
            latex_expr = rf"\frac{{{num1}}}{{{den1}}} = \frac{{\square}}{{{den2}}}"
            exp = (
                f"On multiplie le numérateur et le dénominateur par {k} : {num1} × {k} = `{ans}`."
                if is_fr
                else f"Mit {k} erweitern: {num1} · {k} = `{ans}`."
            )
        else:
            total = random.choice([20, 25, 50])
            part = random.randint(3, total - 3)
            ans = (part * 100) // total
            prompt = (
                f"Dans un groupe de {total} élèves, {part} font de l'allemand. Quelle est cette proportion en **pourcentage (%)** ? (nombre uniquement)"
                if is_fr
                else f"Von {total} Schülern lernen {part} Französisch. Wie viel **Prozent (%)** sind das? (nur die Zahl)"
            )
            latex_expr = rf"\frac{{{part}}}{{{total}}} = \frac{{\square}}{{100}} \quad (\text{{en }}\%)"
            exp = f"On multiplie par {100 // total} : {part} × {100 // total} = `{ans}` %."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp,
            "terms": GLOSSARY["🟠 Fractions & Algèbre (N2, N5, N6)"],
            "placeholder": "ex: 15" if is_fr else "z.B. 15",
        }

    # --- N3. Nombres décimaux & fractions décimales ---
    elif topic == "n3_decimaux":
        sub = random.choice(["frac_to_dec", "decomp", "droite"])
        if sub == "frac_to_dec":
            den = random.choice([10, 100, 1000])
            num = random.randint(12, 945)
            ans_dec = Decimal(num) / Decimal(den)
            prompt = (
                "Donne l'**écriture décimale** de cette fraction décimale :"
                if is_fr
                else "Schreibe diesen Zehnerbruch als **Dezimalzahl**:"
            )
            latex_expr = rf"\frac{{{num}}}{{{den}}}"
            exp = f"$\\frac{{{num}}}{{{den}}} = {_fmt_dec(ans_dec)}$."
        elif sub == "decomp":
            entier = random.randint(2, 35)
            dix = random.randint(0, 9)
            cent = random.randint(1, 9)
            ans_dec = Decimal(entier) + Decimal(dix) / Decimal(10) + Decimal(cent) / Decimal(100)
            prompt = (
                "Écris sous forme décimale :"
                if is_fr
                else "Schreibe als Dezimalzahl:"
            )
            latex_expr = rf"{entier} + \frac{{{dix}}}{{10}} + \frac{{{cent}}}{{100}}"
            exp = (
                f"{entier} unités, {dix} dixièmes et {cent} centièmes = `{_fmt_dec(ans_dec)}`."
                if is_fr
                else f"{entier} Einer, {dix} Zehntel und {cent} Hundertstel = `{_fmt_dec(ans_dec)}`."
            )
        else:
            start = random.randint(1, 9)
            step_tenth = random.randint(1, 9)
            ans_dec = Decimal(start) + Decimal(step_tenth) / Decimal(10)
            prompt = (
                f"Sur une demi-droite graduée où l'unité entre {start} et {start+1} est partagée en **10 parts égales**, quelle est l'abscisse du **{step_tenth}e trait** après {start} ?"
                if is_fr
                else f"Auf dem Zahlenstrahl ist der Abschnitt zwischen {start} und {start+1} in **10 gleiche Teile** geteilt. Welche Zahl liegt beim **{step_tenth}. Strich** nach {start}?"
            )
            latex_expr = rf"{start} + {step_tenth} \times 0,1 = \; ?"
            exp = f"Chaque graduation vaut 0,1 : {start} + 0,{step_tenth} = `{_fmt_dec(ans_dec)}`."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": format(ans_dec.normalize(), "f"),
            "explanation": exp,
            "terms": GLOSSARY["🟠 Nombres entiers & Décimaux (N1, N3, N4)"],
            "placeholder": "ex: 4,37" if is_fr else "z.B. 4,37",
        }

    # --- N4. Opérations sur les nombres décimaux ---
    elif topic == "n4_ops_decimaux":
        sub = random.choice(["pow10", "add_sub"])
        if sub == "pow10":
            base = Decimal(random.randint(12, 985)) / Decimal(random.choice([10, 100]))
            factor = Decimal(random.choice([10, 100, 1000]))
            op = random.choice(["mul", "div"])
            if op == "mul":
                ans = base * factor
                latex_expr = rf"{_fmt_dec(base)} \times {int(factor)}"
                exp = (
                    f"Multiplier par {int(factor)} décale la virgule vers la droite : `{_fmt_dec(ans)}`."
                    if is_fr
                    else f"Multiplizieren mit {int(factor)} verschiebt das Komma nach rechts: `{_fmt_dec(ans)}`."
                )
            else:
                ans = base / factor
                latex_expr = rf"{_fmt_dec(base)} \div {int(factor)}"
                exp = (
                    f"Diviser par {int(factor)} décale la virgule vers la gauche : `{_fmt_dec(ans)}`."
                    if is_fr
                    else f"Dividieren durch {int(factor)} verschiebt das Komma nach links: `{_fmt_dec(ans)}`."
                )
        else:
            a = Decimal(random.randint(25, 150)) / Decimal(10)
            b = Decimal(random.randint(12, 89)) / Decimal(100)
            if random.choice([True, False]):
                ans = a + b
                latex_expr = rf"{_fmt_dec(a)} + {_fmt_dec(b)}"
                exp = f"En alignant les virgules : {_fmt_dec(a)}0 + {_fmt_dec(b)} = `{_fmt_dec(ans)}`."
            else:
                ans = a - b
                latex_expr = rf"{_fmt_dec(a)} - {_fmt_dec(b)}"
                exp = f"En alignant les virgules : {_fmt_dec(a)}0 - {_fmt_dec(b)} = `{_fmt_dec(ans)}`."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": "Calcule mentalement :" if is_fr else "Rechne im Kopf:",
            "latex": latex_expr,
            "answer": format(ans.normalize(), "f"),
            "explanation": exp,
            "terms": GLOSSARY["🟠 Nombres entiers & Décimaux (N1, N3, N4)"],
            "placeholder": "ex: 12,45" if is_fr else "z.B. 12,45",
        }

    # --- N5. Fractions : comparaison, + / − & pourcentages ---
    elif topic == "n5_fractions_ops":
        sub = random.choice(["same_den", "mult_den", "pct"])
        if sub == "same_den":
            den = random.choice([5, 7, 8, 9, 11])
            a = random.randint(1, den - 2)
            b = random.randint(1, den - a)
            frac = Fraction(a + b, den)
            ans_str = f"{frac.numerator}/{frac.denominator}" if frac.denominator != 1 else str(frac.numerator)
            prompt = (
                "Calcule et donne le résultat sous forme de fraction (ex: `5/7`) ou d'entier :"
                if is_fr
                else "Berechne das Ergebnis als Bruch (z.B. `5/7`) oder ganze Zahl:"
            )
            latex_expr = rf"\frac{{{a}}}{{{den}}} + \frac{{{b}}}{{{den}}}"
            exp = (
                f"Même dénominateur : ({a} + {b}) / {den} = `{a+b}/{den}`" + (f" = `{ans_str}`." if ans_str != f"{a+b}/{den}" else ".")
                if is_fr
                else f"Gleicher Nenner: ({a} + {b}) / {den} = `{ans_str}`."
            )
        elif sub == "mult_den":
            d1 = random.choice([2, 3, 4, 5])
            k = random.choice([2, 3])
            d2 = d1 * k
            a = 1
            b = random.randint(1, d2 - k - 1) if d2 - k - 1 >= 1 else 1
            frac = Fraction(a, d1) + Fraction(b, d2)
            ans_str = f"{frac.numerator}/{frac.denominator}" if frac.denominator != 1 else str(frac.numerator)
            prompt = (
                "Réduis au même dénominateur puis additionne (réponse sous forme `a/b`) :"
                if is_fr
                else "Bringe auf den gleichen Nenner und addiere (Antwort als `a/b`):"
            )
            latex_expr = rf"\frac{{{a}}}{{{d1}}} + \frac{{{b}}}{{{d2}}}"
            exp = (
                f"$\\frac{{{a}}}{{{d1}}} = \\frac{{{a*k}}}{{{d2}}}$, puis $\\frac{{{a*k}}}{{{d2}}} + \\frac{{{b}}}{{{d2}}} = \\frac{{{a*k+b}}}{{{d2}}}$ (`{ans_str}`)."
                if is_fr
                else f"$\\frac{{{a}}}{{{d1}}} = \\frac{{{a*k}}}{{{d2}}}$, also $\\frac{{{a*k+b}}}{{{d2}}}$ (`{ans_str}`)."
            )
        else:
            pct = random.choice([10, 20, 25, 50, 75])
            base = random.choice([40, 60, 80, 120, 200])
            ans_str = str((base * pct) // 100)
            prompt = f"Applique le pourcentage : calcule {pct} % de {base}" if is_fr else f"Berechne {pct} % von {base}:"
            latex_expr = rf"{pct}\% \text{{ de }} {base}" if is_fr else rf"{pct}\% \text{{ von }} {base}"
            exp = f"({base} × {pct}) ÷ 100 = `{ans_str}`."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": ans_str,
            "explanation": exp,
            "terms": GLOSSARY["🟠 Fractions & Algèbre (N2, N5, N6)"],
            "placeholder": "ex: 5/6 ou 30" if is_fr else "z.B. 5/6 oder 30",
        }

    # --- N6. Algèbre & Motifs évolutifs (Nouveau programme 2025) ---
    elif topic == "n6_algebre":
        sub = random.choice(["motif", "balance"])
        if sub == "motif":
            start = random.randint(1, 4)
            step_add = random.randint(2, 5)
            target_n = random.randint(6, 15)
            m1 = start + step_add * 1
            m2 = start + step_add * 2
            m3 = start + step_add * 3
            ans = start + step_add * target_n
            prompt = (
                f"Un **motif évolutif** compte {m1} carrés à l'étape 1, {m2} carrés à l'étape 2, et {m3} carrés à l'étape 3. Combien de carrés y aura-t-il à l'**étape {target_n}** ?"
                if is_fr
                else f"Ein **wachsendes Muster** hat {m1} Quadrate in Schritt 1, {m2} in Schritt 2 und {m3} in Schritt 3. Wie viele Quadrate sind es in **Schritt {target_n}**?"
            )
            latex_expr = rf"\text{{Étape 1 : }}{m1} \;\longrightarrow\; \text{{Étape 2 : }}{m2} \;\longrightarrow\; \text{{Étape 3 : }}{m3} \;\longrightarrow\; \text{{Étape {target_n} : }}\; ?"
            exp = (
                f"On ajoute {step_add} à chaque étape en partant de {start} : {start} + {step_add} × {target_n} = `{ans}`."
                if is_fr
                else f"Pro Schritt kommen {step_add} dazu (Startwert {start}): {start} + {step_add} · {target_n} = `{ans}`."
            )
        else:
            k = random.randint(2, 6)
            x_val = random.randint(3, 14)
            b = random.randint(2, 15)
            total = k * x_val + b
            ans = x_val
            prompt = (
                "Trouve la valeur du nombre caché $\\bigstar$ pour que l'égalité soit vraie :"
                if is_fr
                else "Finde den Wert für $\\bigstar$, damit die Gleichung stimmt:"
            )
            latex_expr = rf"{k} \times \bigstar + {b} = {total}"
            exp = (
                f"D'abord {total} − {b} = {total - b}, puis {total - b} ÷ {k} = `{ans}`."
                if is_fr
                else f"Zuerst {total} − {b} = {total - b}, dann {total - b} : {k} = `{ans}`."
            )

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp,
            "terms": GLOSSARY["🟠 Fractions & Algèbre (N2, N5, N6)"],
            "placeholder": "ex: 25" if is_fr else "z.B. 25",
        }

    # --- G1–G3. Cercles, Droites & Angles ---
    elif topic == "g1_g3_angles":
        sub = random.choice(["cercle", "plat", "bissectrice"])
        if sub == "cercle":
            r = Decimal(random.randint(25, 95)) / Decimal(10)
            ask_diam = random.choice([True, False])
            if ask_diam:
                ans = r * 2
                prompt = (
                    f"Un cercle a un **rayon** de {_fmt_dec(r)} cm. Quel est son **diamètre** (en cm) ?"
                    if is_fr
                    else f"Ein Kreis hat den **Radius** r = {_fmt_dec(r)} cm. Wie groß ist sein **Durchmesser** (in cm)?"
                )
                latex_expr = rf"R = {_fmt_dec(r)}\text{{ cm}} \quad\Rightarrow\quad D = \text{{?}}"
                exp = f"Diamètre = 2 × Rayon = 2 × {_fmt_dec(r)} = `{_fmt_dec(ans)}` cm."
            else:
                d = r * 2
                ans = r
                prompt = (
                    f"Un cercle a un **diamètre** de {_fmt_dec(d)} cm. Quel est son **rayon** (en cm) ?"
                    if is_fr
                    else f"Ein Kreis hat den **Durchmesser** d = {_fmt_dec(d)} cm. Wie groß ist sein **Radius** (in cm)?"
                )
                latex_expr = rf"D = {_fmt_dec(d)}\text{{ cm}} \quad\Rightarrow\quad R = \text{{?}}"
                exp = f"Rayon = Diamètre ÷ 2 = {_fmt_dec(d)} ÷ 2 = `{_fmt_dec(ans)}` cm."
            ans_str = format(ans.normalize(), "f")
        elif sub == "plat":
            a = random.randint(25, 145)
            ans_str = str(180 - a)
            prompt = (
                f"Les points A, O, B sont alignés (angle plat = $180^\\circ$). Si $\\widehat{{AOC}} = {a}^\\circ$, combien mesure $\\widehat{{COB}}$ (en degrés) ?"
                if is_fr
                else f"A, O, B liegen auf einer Geraden (gestreckter Winkel = $180^\\circ$). Wenn $\\widehat{{AOC}} = {a}^\\circ$, wie groß ist $\\widehat{{COB}}$ (in Grad)?"
            )
            latex_expr = rf"\widehat{{AOB}} = 180^\circ, \quad \widehat{{AOC}} = {a}^\circ \quad\Rightarrow\quad \widehat{{COB}} = \; ?"
            exp = f"180° − {a}° = `{ans_str}`°."
        else:
            half = random.randint(18, 68)
            full = half * 2
            ans_str = str(half)
            prompt = (
                f"La demi-droite $[Oz)$ est la **bissectrice** d'un angle $\\widehat{{xOy}}$ de ${full}^\\circ$. Combien mesure l'angle $\\widehat{{xOz}}$ (en degrés) ?"
                if is_fr
                else f"Der Strahl $[Oz)$ ist die **Winkelhalbierende** von $\\widehat{{xOy}} = {full}^\\circ$. Wie groß ist $\\widehat{{xOz}}$ (in Grad)?"
            )
            latex_expr = rf"\widehat{{xOy}} = {full}^\circ \quad\Rightarrow\quad \widehat{{xOz}} = \frac{{{full}^\circ}}{{2}} = \; ?"
            exp = f"La bissectrice partage l'angle en 2 parts égales : {full}° ÷ 2 = `{ans_str}`°."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": ans_str,
            "explanation": exp,
            "terms": GLOSSARY["🟢 Espace & Géométrie (G1–G7)"],
            "placeholder": "ex: 54" if is_fr else "z.B. 54",
        }

    # --- G5–G6. Triangles & Somme des angles (180°) ---
    elif topic == "g6_triangles":
        sub = random.choice(["quelconque", "isocele", "rectangle"])
        if sub == "quelconque":
            a = random.randint(30, 85)
            b = random.randint(30, 75)
            ans = 180 - a - b
            prompt = (
                f"Dans un triangle $ABC$, on sait que $\\widehat{{A}} = {a}^\\circ$ et $\\widehat{{B}} = {b}^\\circ$. Calcule la mesure de $\\widehat{{C}}$ (en degrés) :"
                if is_fr
                else f"Im Dreieck $ABC$ gilt $\\alpha = {a}^\\circ$ und $\\beta = {b}^\\circ$. Berechne den Winkel $\\gamma$ (in Grad):"
            )
            latex_expr = rf"\widehat{{A}} + \widehat{{B}} + \widehat{{C}} = 180^\circ \quad ({a}^\circ + {b}^\circ + \; ? = 180^\circ)"
            exp = f"Somme des angles = 180° : 180° − ({a}° + {b}°) = 180° − {a+b}° = `{ans}`°."
        elif sub == "isocele":
            base_ang = random.randint(35, 75)
            sommet = 180 - 2 * base_ang
            ans = sommet
            prompt = (
                f"Un triangle $ABC$ est **isocèle en $A$** (donc $\\widehat{{B}} = \\widehat{{C}}$). Si $\\widehat{{B}} = {base_ang}^\\circ$, combien mesure l'angle au sommet $\\widehat{{A}}$ ?"
                if is_fr
                else f"Das Dreieck $ABC$ ist **gleichschenklig** mit Spitze $A$ ($\\beta = \\gamma$). Wenn $\\beta = {base_ang}^\\circ$, wie groß ist $\\alpha$?"
            )
            latex_expr = rf"\widehat{{B}} = \widehat{{C}} = {base_ang}^\circ \quad\Rightarrow\quad \widehat{{A}} = \; ?"
            exp = f"Les deux angles à la base valent {base_ang}° chacun : 180° − 2 × {base_ang}° = `{ans}`°."
        else:
            b = random.randint(22, 68)
            ans = 90 - b
            prompt = (
                f"Un triangle $ABC$ est **rectangle en $A$** ($\\widehat{{A}} = 90^\\circ$). Si $\\widehat{{B}} = {b}^\\circ$, combien mesure $\\widehat{{C}}$ ?"
                if is_fr
                else f"Das Dreieck $ABC$ ist **rechtwinklig** bei $A$ ($90^\\circ$). Wenn $\\beta = {b}^\\circ$, wie groß ist $\\gamma$?"
            )
            latex_expr = rf"\widehat{{A}} = 90^\circ, \quad \widehat{{B}} = {b}^\circ \quad\Rightarrow\quad \widehat{{C}} = \; ?"
            exp = f"180° − 90° − {b}° = 90° − {b}° = `{ans}`°."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp,
            "terms": GLOSSARY["🟢 Espace & Géométrie (G1–G7)"],
            "placeholder": "ex: 65" if is_fr else "z.B. 65",
        }

    # --- G7. Espace : Assemblages de cubes & Volumes ---
    elif topic == "g7_espace":
        sub = random.choice(["pave", "etages"])
        if sub == "pave":
            L = random.randint(3, 8)
            l = random.randint(2, 6)
            h = random.randint(2, 5)
            ans = L * l * h
            prompt = (
                f"Un pavé droit est constitué de petits cubes de $1\\text{{ cm}}^3$. Il mesure {L} cubes de long, {l} de large et {h} de haut. Quel est son **volume** (nombre total de cubes) ?"
                if is_fr
                else f"Ein Quader besteht aus $1\\text{{ cm}}^3$-Würfeln ({L} lang, {l} breit, {h} hoch). Wie groß ist sein **Volumen** (Anzahl der Würfel)?"
            )
            latex_expr = rf"V = {L} \times {l} \times {h}"
            exp = f"V = {L} × {l} × {h} = `{ans}` cm³."
        else:
            c1 = random.randint(6, 12)
            c2 = random.randint(3, c1 - 1)
            c3 = random.randint(1, c2 - 1)
            ans = c1 + c2 + c3
            prompt = (
                f"Un assemblage de cubes possède 3 étages : {c1} cubes au 1er étage (en bas), {c2} cubes au 2e étage et {c3} cube(s) au 3e étage. Combien de cubes contient-il au total ?"
                if is_fr
                else f"Ein Würfelgebäude hat 3 Schichten: unten {c1} Würfel, in der Mitte {c2} Würfel und oben {c3} Würfel. Wie viele Würfel sind es insgesamt?"
            )
            latex_expr = rf"\text{{Total}} = {c1} + {c2} + {c3}"
            exp = f"En additionnant chaque étage : {c1} + {c2} + {c3} = `{ans}` cubes."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp,
            "terms": GLOSSARY["🟢 Espace & Géométrie (G1–G7)"],
            "placeholder": "ex: 36" if is_fr else "z.B. 36",
        }

    # --- M1. Périmètres & Aires ---
    elif topic == "m1_aires":
        shape = random.choice(["rect_perim", "rect_aire", "carre_aire", "tri_aire"])
        L = random.randint(5, 14)
        l = random.randint(2, L - 1)

        if shape == "rect_perim":
            ans = 2 * (L + l)
            prompt = (
                f"Un rectangle a une longueur de {L} cm et une largeur de {l} cm. Calcule son **périmètre** (en cm) :"
                if is_fr
                else f"Ein Rechteck ist {L} cm lang und {l} cm breit. Berechne seinen **Umfang** (in cm):"
            )
            latex_expr = rf"L = {L}\text{{ cm}}, \quad l = {l}\text{{ cm}} \quad \Rightarrow \quad P = ?"
            exp = f"P = 2 × ({L} + {l}) = `{ans}` cm."
        elif shape == "rect_aire":
            ans = L * l
            prompt = (
                f"Un rectangle a une longueur de {L} cm et une largeur de {l} cm. Calcule son **aire** (en cm²) :"
                if is_fr
                else f"Ein Rechteck ist {L} cm lang und {l} cm breit. Berechne seinen **Flächeninhalt** (in cm²):"
            )
            latex_expr = rf"L = {L}\text{{ cm}}, \quad l = {l}\text{{ cm}} \quad \Rightarrow \quad \mathcal{{A}} = ?"
            exp = f"Aire = {L} × {l} = `{ans}` cm²."
        elif shape == "carre_aire":
            c = random.randint(4, 12)
            ans = c * c
            prompt = (
                f"Un carré a un périmètre de {4 * c} cm. Quelle est son **aire** (en cm²) ?"
                if is_fr
                else f"Ein Quadrat hat einen Umfang von {4 * c} cm. Wie groß ist sein **Flächeninhalt** (in cm²)?"
            )
            latex_expr = rf"P = {4*c}\text{{ cm}} \;\Rightarrow\; c = \text{{?}} \;\Rightarrow\; \mathcal{{A}} = \text{{?}}"
            exp = f"Côté c = {4*c} ÷ 4 = {c} cm, puis Aire = {c} × {c} = `{ans}` cm²."
        else:
            if (L * l) % 2 != 0:
                L += 1
            ans = (L * l) // 2
            prompt = (
                f"Un triangle rectangle a des côtés de l'angle droit de {L} cm et {l} cm. Calcule son **aire** (en cm²) :"
                if is_fr
                else f"Ein rechtwinkliges Dreieck hat die Katheten {L} cm und {l} cm. Berechne seinen **Flächeninhalt** (in cm²):"
            )
            latex_expr = rf"a = {L}\text{{ cm}}, \quad b = {l}\text{{ cm}} \quad \Rightarrow \quad \mathcal{{A}} = ?"
            exp = f"Aire = ({L} × {l}) ÷ 2 = `{ans}` cm²."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": str(ans),
            "explanation": exp,
            "terms": GLOSSARY["🟣 Grandeurs, Durées & 🔵 Données/Probas (M1–M2, D1–D3)"],
            "placeholder": "ex: 24" if is_fr else "z.B. 24",
        }

    # --- M2. Heures & Durées ---
    elif topic == "m2_durees":
        sub = random.choice(["to_min", "elapsed", "dec_hour"])
        if sub == "to_min":
            h = random.randint(1, 4)
            m = random.choice([15, 20, 25, 35, 40, 45, 50])
            ans = h * 60 + m
            prompt = (
                "Convertis cette durée entièrement en **minutes** (nombre uniquement) :"
                if is_fr
                else "Rechne diese Zeitspanne komplett in **Minuten** um (nur die Zahl):"
            )
            latex_expr = rf"{h}\text{{ h }}{m}\text{{ min}} = \;\square\;\text{{ min}}"
            exp = f"{h} × 60 + {m} = {h*60} + {m} = `{ans}` min."
            ans_str = str(ans)
        elif sub == "elapsed":
            h1 = random.randint(8, 15)
            m1 = random.choice([15, 20, 30, 40, 45])
            dur = random.choice([35, 45, 50, 65, 75, 80, 95])
            total_m2 = h1 * 60 + m1 + dur
            h2, m2 = total_m2 // 60, total_m2 % 60
            ans_str = str(dur)
            prompt = (
                f"Un train part à **{h1} h {m1:02d}** et arrive à **{h2} h {m2:02d}**. Quelle est la **durée du trajet en minutes** ?"
                if is_fr
                else f"Ein Zug fährt um **{h1}:{m1:02d} Uhr** ab und kommt um **{h2}:{m2:02d} Uhr** an. Wie viele **Minuten** dauert die Fahrt?"
            )
            latex_expr = rf"{h1}\text{{ h }}{m1:02d} \;\longrightarrow\; {h2}\text{{ h }}{m2:02d} \quad (\text{{en minutes}})"
            exp = (
                f"De {h1}h{m1:02d} à {h1+1}h00 il y a {60-m1} min, puis jusqu'à {h2}h{m2:02d} → total = `{dur}` min."
                if is_fr
                else f"Von {h1}:{m1:02d} bis {h1+1}:00 sind es {60-m1} Min., insgesamt `{dur}` Min."
            )
        else:
            h = random.randint(1, 5)
            m, dec_part = random.choice([(15, "25"), (30, "5"), (45, "75")])
            ans_dec = Decimal(f"{h}.{dec_part}")
            ans_str = format(ans_dec.normalize(), "f")
            prompt = (
                "Écris cette durée en **heures décimales** (ex: `1,5` pour 1 h 30 min) :"
                if is_fr
                else "Schreibe diese Zeitspanne als **Dezimalzahl in Stunden** (z.B. `1,5` für 1 Std. 30 Min.):"
            )
            latex_expr = rf"{h}\text{{ h }}{m}\text{{ min}} = \;\square\;\text{{ h}}"
            exp = f"{m} min = {m}/60 h = 0,{dec_part} h, donc `{_fmt_dec(ans_dec)}` h."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": ans_str,
            "explanation": exp,
            "terms": GLOSSARY["🟣 Grandeurs, Durées & 🔵 Données/Probas (M1–M2, D1–D3)"],
            "placeholder": "ex: 105 ou 1,5" if is_fr else "z.B. 105 oder 1,5",
        }

    # --- D2–D3. Probabilités & Proportionnalité ---
    elif topic == "d2_d3_probas_prop":
        sub = random.choice(["proba_billes", "proba_de", "proportionnalite"])
        if sub == "proba_billes":
            r = random.randint(2, 6)
            b = random.randint(2, 6)
            v = random.randint(1, 5)
            total = r + b + v
            frac = Fraction(r, total)
            ans_str = f"{frac.numerator}/{frac.denominator}" if frac.denominator != 1 else str(frac.numerator)
            prompt = (
                f"Un sac contient **{r} billes rouges**, **{b} bleues** et **{v} vertes**. On tire une bille au hasard. Quelle est la **probabilité** de tirer une bille **rouge** ? (réponse en fraction `a/b`)"
                if is_fr
                else f"In einem Beutel sind **{r} rote**, **{b} blaue** und **{v} grüne** Kugeln. Wie groß ist die **Wahrscheinlichkeit**, eine **rote** Kugel zu ziehen? (als Bruch `a/b`)"
            )
            latex_expr = rf"P(\text{{rouge}}) = \frac{{\text{{issues favorables}}}}{{\text{{total}}}}" if is_fr else rf"P(\text{{rot}}) = \frac{{\text{{günstige}}}}{{\text{{alle}}}}"
            exp = f"Il y a {r} billes rouges sur {total} au total : probabilité = `{r}/{total}`" + (f" (soit `{ans_str}`)." if ans_str != f"{r}/{total}" else ".")
        elif sub == "proba_de":
            kind = random.choice(["pair", "gt4"])
            if kind == "pair":
                ans_str = "1/2"
                prompt = (
                    "On lance un dé équilibré à 6 faces (1 à 6). Quelle est la **probabilité** d'obtenir un **nombre pair** ? (en fraction `a/b`)"
                    if is_fr
                    else "Ein fairer 6-seitiger Würfel wird geworfen. Wie groß ist die **Wahrscheinlichkeit** für eine **gerade Zahl**? (als Bruch `a/b`)"
                )
                latex_expr = r"\text{Issues paires : } \{2, 4, 6\} \text{ sur } 6"
                exp = "3 issues favorables (2, 4, 6) sur 6 : `3/6` = `1/2`."
            else:
                ans_str = "1/3"
                prompt = (
                    "On lance un dé équilibré à 6 faces (1 à 6). Quelle est la **probabilité** d'obtenir **5 ou 6** ? (en fraction `a/b`)"
                    if is_fr
                    else "Ein 6-seitiger Würfel wird geworfen. Wie groß ist die **Wahrscheinlichkeit** für **5 oder 6**? (als Bruch `a/b`)"
                )
                latex_expr = r"\text{Issues favorables : } \{5, 6\} \text{ sur } 6"
                exp = "2 issues favorables sur 6 : `2/6` = `1/3`."
        else:
            unit_price = random.randint(2, 7)
            q1 = random.randint(2, 5)
            q2 = random.randint(6, 12)
            p1 = q1 * unit_price
            ans_str = str(q2 * unit_price)
            prompt = (
                f"{q1} cahiers identiques coûtent {p1} €. Combien coûtent {q2} cahiers ? (nombre uniquement)"
                if is_fr
                else f"{q1} gleiche Hefte kosten {p1} €. Wie viel kosten {q2} Hefte? (nur die Zahl)"
            )
            latex_expr = rf"{q1} \longrightarrow {p1}\text{{ €}} \quad\Longrightarrow\quad {q2} \longrightarrow \; ?"
            exp = f"1 cahier coûte {p1} ÷ {q1} = {unit_price} €, donc {q2} × {unit_price} = `{ans_str}` €."

        return {
            "topic": topic,
            "lang": lang,
            "prompt": prompt,
            "latex": latex_expr,
            "answer": ans_str,
            "explanation": exp,
            "terms": GLOSSARY["🟣 Grandeurs, Durées & 🔵 Données/Probas (M1–M2, D1–D3)"],
            "placeholder": "ex: 1/3 ou 24" if is_fr else "z.B. 1/3 oder 24",
        }

    raise ValueError(f"Unknown topic: {topic}")


# ==========================================
# 5. SymPy 智能判题引擎
# ==========================================
def check_answer(user_input: str, correct_str: str) -> tuple[bool, str]:
    """自动兼容法德小数逗号(0,5)、百分号、空格、等号前缀以及等价分数(3/6 == 1/2)"""
    if not user_input or not user_input.strip():
        return False, "empty"

    cleaned = user_input.strip().replace(",", ".").replace("%", "").replace(" ", "")
    if "=" in cleaned:
        cleaned = cleaned.split("=")[-1]

    # Fast zero-dependency numeric/fraction comparison before lazily loading SymPy
    try:
        u_frac = Fraction(cleaned)
        c_frac = Fraction(str(correct_str).strip().replace(",", ".").replace(" ", ""))
        return bool(u_frac == c_frac), "ok"
    except ZeroDivisionError:
        return False, "parse_error"
    except ValueError:
        pass

    import sympy as sp
    from sympy.parsing.sympy_parser import (
        parse_expr,
        standard_transformations,
        implicit_multiplication_application,
    )

    transformations = standard_transformations + (implicit_multiplication_application,)
    try:
        user_expr = parse_expr(cleaned, transformations=transformations)
        correct_expr = parse_expr(correct_str, transformations=transformations)
        is_correct = sp.simplify(user_expr - correct_expr) == 0
        return bool(is_correct), "ok"
    except Exception:
        return False, "parse_error"

from __future__ import annotations
import random
import streamlit as st
from curriculum import check_answer
from db import add_xp, get_stats, record_fun_math_solved, create_help_request
from gamification import generate_mcq_choices
from themes import get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
cur_icon = get_theme_meta(get_stats(sid).get("theme", "nook"))["currency_icon"]

st.header("🎪 Maths Magiques & Défis Kangourou" if is_fr else "🎪 Mathe-Magie & Knobel-Arena")
st.caption(
    "Énigmes logiques, pyramides, carrés magiques et tours de magie pour muscler ton cerveau en t'amusant !"
    if is_fr
    else "Logikrätsel, Zahlenpyramiden, magische Quadrate und Zaubertricks!"
)


# ==========================================
# 趣味题动态生成器
# ==========================================
def gen_pyramid_puzzle(lang_code: str) -> dict:
    fr = lang_code == "FR"
    # 3层金字塔: 底层 [a, b, c], 中层 [a+b, b+c], 顶层 [a+2b+c]
    a, b, c = random.randint(3, 14), random.randint(4, 15), random.randint(3, 14)
    m1, m2 = a + b, b + c
    top = m1 + m2

    pattern = random.choice(["top_down", "find_middle", "find_base"])
    if pattern == "top_down":
        # 给出 top, m1, b -> 先算 m2 = top - m1, 再算 ? = c = m2 - b
        rows = [[str(top)], [str(m1), "·"], [str(a), str(b), "❓"]]
        ans = c
        hint = (
            f"Chaque brique est la somme des deux briques en dessous ! Commence par trouver la brique de droite au 2e étage : {top} − {m1} = {m2}."
            if fr
            else f"Jeder Stein ist die Summe der zwei Steine darunter! Rechts in der Mitte gilt: {top} − {m1} = {m2}."
        )
        exp = f"2e étage à droite : {top} − {m1} = {m2}. Puis en bas à droite : {m2} − {b} = `{c}`."
    elif pattern == "find_middle":
        # 给出 top, a, c -> 设中间底层 b: top = a + 2b + c, 直接给 top, m2, a 求 m1 或给 a,b,c 求 top
        rows = [["❓"], ["·", str(m2)], [str(a), str(b), str(c)]]
        ans = top
        hint = (
            f"Calcule d'abord la brique manquante du milieu : {a} + {b} = {m1}."
            if fr
            else f"Berechne zuerst den linken mittleren Stein: {a} + {b} = {m1}."
        )
        exp = f"Au milieu à gauche : {a} + {b} = {m1}. Au sommet : {m1} + {m2} = `{top}`."
    else:
        rows = [[str(top)], ["·", str(m2)], ["❓", str(b), str(c)]]
        ans = a
        hint = (
            f"Trouve d'abord la brique du milieu à gauche : {top} − {m2} = {m1}."
            if fr
            else f"Finde zuerst den linken Stein in der Mitte: {top} − {m2} = {m1}."
        )
        exp = f"Milieu gauche : {top} − {m2} = {m1}. Donc en bas à gauche : {m1} − {b} = `{a}`."

    return {
        "rows": rows,
        "answer": str(ans),
        "hint": hint,
        "explanation": exp,
        "prompt": (
            "Dans cette pyramide additive, chaque brique vaut la **somme des deux briques situées juste en dessous**. Quelle valeur se cache sous **❓** ?"
            if fr
            else "In dieser Zahlenmauer ist jeder Stein die **Summe der beiden Steine darunter**. Welche Zahl gehört zum **❓**?"
        ),
    }


def gen_magic_square_puzzle(lang_code: str) -> dict:
    fr = lang_code == "FR"
    base = [[8, 1, 6], [3, 5, 7], [4, 9, 2]]
    if random.choice([True, False]):
        base = [list(row) for row in zip(*base)]
    if random.choice([True, False]):
        base = base[::-1]

    k = random.choice([1, 2, 3])
    offset = random.randint(0, 8)
    grid = [[val * k + offset for val in row] for row in base]
    magic_sum = sum(grid[0])

    # 挖掉 (1,2) 作为 ❓，并额外挖掉 (2,2) 用 · 表示，保留第0行和第1行前两个数，保证一步可求！
    ans = grid[1][2]
    disp = [[str(v) for v in row] for row in grid]
    disp[1][2] = "❓"
    disp[2][2] = "·"

    hint = (
        f"Regarde la 1re ligne complète : la somme magique vaut {grid[0][0]} + {grid[0][1]} + {grid[0][2]} = **{magic_sum}** !"
        if fr
        else f"Schau dir die 1. Zeile an: Die magische Summe ist {grid[0][0]} + {grid[0][1]} + {grid[0][2]} = **{magic_sum}**!"
    )
    exp = (
        f"Somme magique = {magic_sum}. Sur la 2e ligne : {magic_sum} − ({grid[1][0]} + {grid[1][1]}) = `{ans}`."
        if fr
        else f"Magische Summe = {magic_sum}. In der 2. Zeile: {magic_sum} − ({grid[1][0]} + {grid[1][1]}) = `{ans}`."
    )
    return {
        "grid": disp,
        "answer": str(ans),
        "magic_sum": magic_sum,
        "hint": hint,
        "explanation": exp,
        "prompt": (
            "Dans un **carré magique**, toutes les lignes, colonnes et diagonales ont exactement la **même somme**. Trouve le nombre **❓** :"
            if fr
            else "In einem **magischen Quadrat** haben alle Zeilen, Spalten und Diagonalen **dieselbe Summe**. Finde **❓**:"
        ),
    }


def gen_kangourou_riddle(lang_code: str) -> dict:
    fr = lang_code == "FR"
    kind = random.choice(["snail", "handshakes", "lilypad", "farm", "fruits"])

    if kind == "snail":
        up = random.randint(4, 6)
        down = up - random.choice([2, 3])
        daily_net = up - down
        days_before = random.randint(3, 6)
        wall = days_before * daily_net + up
        ans = days_before + 1
        prompt = (
            f"🐌 **L'escargot malin** : Un escargot grimpe un mur de **{wall} mètres**. Chaque jour, il monte de **{up} m**, mais chaque nuit il glisse de **{down} m** vers le bas. Au bout de **combien de jours** atteint-il le sommet du mur ?"
            if fr
            else f"🐌 **Die schlaue Schnecke**: Eine Schnecke klettert eine **{wall} m** hohe Mauer hinauf. Tagsüber schafft sie **{up} m** nach oben, rutscht aber nachts **{down} m** zurück. Am **wievielten Tag** erreicht sie den Rand oben?"
        )
        hint = (
            f"Attention au piège ! Le dernier jour, dès qu'il touche le sommet ({wall} m), il est arrivé et ne redescend plus la nuit !"
            if fr
            else f"Achtung Falle! Am letzten Tag ist sie oben angekommen ({wall} m) und rutscht nachts nicht mehr herunter!"
        )
        exp = (
            f"Il gagne {daily_net} m par cycle jour+nuit. Après {days_before} jours et {days_before} nuits, il est à {days_before * daily_net} m. Le **{ans}e jour**, il monte de {up} m et atteint {wall} m → `{ans}` jours !"
            if fr
            else f"Nach {days_before} Tagen/Nächten ist sie bei {days_before * daily_net} m. Am **{ans}. Tag** klettert sie {up} m auf {wall} m → `{ans}`!"
        )
        latex = rf"\text{{Mur}} = {wall}\text{{ m}}, \quad +{up}\text{{ m (jour)}}, \quad -{down}\text{{ m (nuit)}}"

    elif kind == "handshakes":
        n = random.randint(5, 9)
        ans = n * (n - 1) // 2
        prompt = (
            f"🤝 **Tournoi d'échecs** : **{n} amis** participent à un tournoi où chacun joue exactement **une partie** contre chacun des autres. Combien de parties sont jouées au total ?"
            if fr
            else f"🤝 **Schachturnier**: **{n} Freunde** spielen ein Turnier, bei dem jeder genau **einmal** gegen jeden anderen spielt. Wie viele Partien gibt es insgesamt?"
        )
        hint = (
            f"Chacun des {n} joueurs affronte {n-1} adversaires, mais attention : la partie A contre B est la même que B contre A !"
            if fr
            else f"Jeder der {n} Spieler hat {n-1} Gegner, aber A gegen B ist dieselbe Partie wie B gegen A!"
        )
        exp = f"({n} × {n-1}) ÷ 2 = `{ans}` parties."
        latex = rf"n = {n} \;\text{{joueurs}}"

    elif kind == "lilypad":
        total_days = random.randint(12, 30)
        ans = total_days - 1
        prompt = (
            f"🪷 **Le nénuphar magique** : Sur un étang, un nénuphar **double de taille chaque jour**. Au bout de **{total_days} jours**, il recouvre tout l'étang. Au bout de **combien de jours** recouvrait-il exactement la **moitié** de l'étang ?"
            if fr
            else f"🪷 **Die Seerose**: Eine Seerose **verdoppelt jeden Tag** ihre Fläche. Nach **{total_days} Tagen** bedeckt sie den ganzen Teich. Nach **wie vielen Tagen** war der Teich genau **halb** bedeckt?"
        )
        hint = (
            "Ne divise surtout pas par 2 ! S'il double chaque jour, que s'est-il passé la veille du dernier jour ?"
            if fr
            else "Nicht durch 2 teilen! Wenn sie sich jeden Tag verdoppelt, wie groß war sie einen Tag vor Schluss?"
        )
        exp = (
            f"Puisqu'il double chaque jour, la veille du {total_days}e jour il occupait exactement la moitié ! Donc au **{ans}e jour** (`{ans}`)."
            if fr
            else f"Einen Tag vor Tag {total_days} war er genau halb voll → Tag `{ans}`!"
        )
        latex = rf"\text{{Jour }} {total_days} \rightarrow 100\% \quad\Longrightarrow\quad \text{{Jour }} ? \rightarrow 50\%"

    elif kind == "farm":
        rabbits = random.randint(3, 8)
        chickens = random.randint(4, 10)
        heads = rabbits + chickens
        legs = 4 * rabbits + 2 * chickens
        ans = rabbits
        prompt = (
            f"🐇 **À la ferme** : Léa compte les poules (2 pattes) et les lapins (4 pattes). Elle voit **{heads} têtes** et **{legs} pattes** en tout. Combien y a-t-il de **lapins** ?"
            if fr
            else f"🐇 **Auf dem Bauernhof**: Es gibt Hühner (2 Beine) und Kaninchen (4 Beine). Zusammen sind es **{heads} Köpfe** und **{legs} Beine**. Wie viele **Kaninchen** sind es?"
        )
        hint = (
            f"Imagine que les {heads} animaux soient tous des poules : cela ferait {2*heads} pattes. Chaque lapin apporte 2 pattes supplémentaires !"
            if fr
            else f"Wären alle {heads} Tiere Hühner, gäbe es nur {2*heads} Beine. Jedes Kaninchen bringt 2 Extra-Beine!"
        )
        exp = (
            f"Si tout le monde avait 2 pattes : {heads} × 2 = {2*heads} pattes. Il reste {legs} − {2*heads} = {legs - 2*heads} pattes en plus, soit ({legs - 2*heads}) ÷ 2 = `{rabbits}` lapins !"
            if fr
            else f"({legs} − {2*heads}) : 2 = `{rabbits}` Kaninchen!"
        )
        latex = rf"\text{{Têtes}} = {heads}, \quad \text{{Pattes}} = {legs}"

    else:
        apple = random.randint(4, 11)
        pear = random.randint(3, 9)
        s1 = apple + pear
        s2 = 2 * apple + pear
        ans = pear
        prompt = (
            f"🍎 **Énigme des fruits** : Une pomme et une poire pèsent ensemble **{s1}0 g** (soit {s1} unités). Deux pommes et une poire pèsent **{s2}0 g** ({s2} unités). Combien d'unités vaut **une poire** ?"
            if fr
            else f"🍎 **Obst-Waage**: 1 Apfel + 1 Birne = **{s1}**. Und 2 Äpfel + 1 Birne = **{s2}**. Welchen Wert hat **1 Birne**?"
        )
        hint = (
            f"Compare les deux pesées ({s2} et {s1}) : la seule différence, c'est **une pomme** de plus !"
            if fr
            else f"Vergleiche {s2} und {s1}: Der Unterschied ist genau **ein Apfel**!"
        )
        exp = f"1 pomme = {s2} − {s1} = {apple}. Donc 1 poire = {s1} − {apple} = `{pear}`."
        latex = rf"\text{{🍎}} + \text{{🍐}} = {s1} \quad\text{{et}}\quad \text{{🍎}} + \text{{🍎}} + \text{{🍐}} = {s2} \quad\Rightarrow\quad \text{{🍐}} = \; ?"

    return {
        "prompt": prompt,
        "latex": latex,
        "answer": str(ans),
        "hint": hint,
        "explanation": exp,
    }


# ==========================================
# 页面 Tabs
# ==========================================
tab_pyr, tab_mag, tab_kang, tab_trick = st.tabs(
    [
        "🔺 Pyramide" if is_fr else "🔺 Zahlenmauer",
        "✨ Carré Magique" if is_fr else "✨ Magisches Quadrat",
        "🦘 Kangourou & Logique" if is_fr else "🦘 Känguru-Rätsel",
        "🎩 Mathémagie" if is_fr else "🎩 Mathe-Magie",
    ]
)


def _render_puzzle_controls(state_prefix: str, puzzle: dict, topic_tag: str, gen_fn):
    choices_key = f"{state_prefix}_choices"
    ans_done_key = f"{state_prefix}_done"
    fb_key = f"{state_prefix}_fb"

    if choices_key not in st.session_state:
        st.session_state[choices_key] = generate_mcq_choices(puzzle["answer"])
    choices = st.session_state[choices_key]

    with st.expander("💡 " + ("Ouvrir un indice" if is_fr else "Tipp anzeigen")):
        st.info(puzzle["hint"])

    c1, c2 = st.columns(2)
    for idx, ch in enumerate(choices):
        with (c1 if idx % 2 == 0 else c2):
            if st.button(
                f"🔸 {ch}",
                key=f"btn_{state_prefix}_{idx}_{ch}",
                disabled=st.session_state.get(ans_done_key, False),
                use_container_width=True,
            ):
                ok, _ = check_answer(ch, puzzle["answer"])
                st.session_state[ans_done_key] = True
                if ok:
                    add_xp(15, coins=5, student_id=sid)
                    record_fun_math_solved(student_id=sid)
                    st.balloons()
                    st.session_state[fb_key] = (
                        "success",
                        f"🎉 Génial ! +15 XP & +5 {cur_icon}\n\n{puzzle['explanation']}"
                        if is_fr
                        else f"🎉 Klasse! +15 XP & +5 {cur_icon}\n\n{puzzle['explanation']}",
                    )
                else:
                    st.session_state[fb_key] = (
                        "error",
                        f"😮 Presque ! Regarde l'astuce :\n\n{puzzle['explanation']}"
                        if is_fr
                        else f"😮 Fast! Hier ist der Trick:\n\n{puzzle['explanation']}",
                    )
                st.rerun()

    if st.session_state.get(fb_key):
        kind, msg = st.session_state[fb_key]
        if kind == "success":
            st.success(msg)
        else:
            st.error(msg)

    col_next, col_sos = st.columns([2, 1])
    with col_next:
        if st.button("🔄 " + ("Nouveau défi" if is_fr else "Neues Rätsel"), key=f"next_{state_prefix}", type="primary", use_container_width=True):
            new_p = gen_fn(lang)
            st.session_state[state_prefix] = new_p
            st.session_state[choices_key] = generate_mcq_choices(new_p["answer"])
            st.session_state[ans_done_key] = False
            st.session_state[fb_key] = None
            st.rerun()
    with col_sos:
        if st.button("🆘 " + ("Demander à Papa/Maman" if is_fr else "Eltern um Hilfe bitten"), key=f"sos_{state_prefix}", use_container_width=True):
            create_help_request(
                topic=topic_tag,
                lang=lang,
                prompt=puzzle["prompt"],
                latex_expr=puzzle.get("latex", "Défi logique"),
                correct_answer=puzzle["answer"],
                explanation=puzzle["explanation"],
                student_note="Défi Kangourou / Maths Fun : j'aimerais qu'on le fasse ensemble !",
                student_id=sid,
            )
            st.toast("📨 " + ("Envoyé dans la boîte SOS des parents !" if is_fr else "An das Eltern-Postfach gesendet!"))


# --- Tab 1: Pyramide ---
with tab_pyr:
    if "fun_pyr" not in st.session_state:
        st.session_state.fun_pyr = gen_pyramid_puzzle(lang)
    p_pyr = st.session_state.fun_pyr
    st.markdown(p_pyr["prompt"])

    html_rows = ""
    for row in p_pyr["rows"]:
        bricks = "".join(
            f'<div class="lfa-brick {"lfa-brick-q" if val == "❓" else ""}">{val}</div>'
            for val in row
        )
        html_rows += f'<div class="lfa-pyramid-row">{bricks}</div>'
    st.markdown(html_rows, unsafe_allow_html=True)
    st.write("")
    _render_puzzle_controls("fun_pyr", p_pyr, "n6_algebre", gen_pyramid_puzzle)

# --- Tab 2: Carré Magique ---
with tab_mag:
    if "fun_mag" not in st.session_state:
        st.session_state.fun_mag = gen_magic_square_puzzle(lang)
    p_mag = st.session_state.fun_mag
    st.markdown(p_mag["prompt"])

    html_grid = ""
    for row in p_mag["grid"]:
        cells = "".join(
            f'<div class="lfa-brick {"lfa-brick-q" if val == "❓" else ""}">{val}</div>'
            for val in row
        )
        html_grid += f'<div class="lfa-pyramid-row">{cells}</div>'
    st.markdown(html_grid, unsafe_allow_html=True)
    st.write("")
    _render_puzzle_controls("fun_mag", p_mag, "n1_entiers", gen_magic_square_puzzle)

# --- Tab 3: Kangourou ---
with tab_kang:
    if "fun_kang" not in st.session_state:
        st.session_state.fun_kang = gen_kangourou_riddle(lang)
    p_kang = st.session_state.fun_kang
    with st.container(border=True):
        st.markdown(p_kang["prompt"])
        st.latex(p_kang["latex"])
    _render_puzzle_controls("fun_kang", p_kang, "n6_algebre", gen_kangourou_riddle)

# --- Tab 4: Mathémagie (Tour de magie algébrique) ---
with tab_trick:
    st.subheader("🎩 " + ("Le Télépathe Algébrique (Chapitre N6)" if is_fr else "Der Gedankenleser (Algebra N6)"))
    st.markdown(
        (
            "Suis ces **4 instructions dans ta tête** (sans me dire ton nombre de départ !), puis tape uniquement ton **résultat final** :\n\n"
            "1. 🧠 Choisis un **nombre entier secret** entre 1 et 50.\n"
            "2. ✖️ **Multiplie-le par 3**.\n"
            "3. ➕ **Ajoute 12** au résultat.\n"
            "4. ➖ **Enlève ton nombre secret** de départ (une seule fois)."
        )
        if is_fr
        else (
            "Rechne im Kopf mit einer **geheimen Zahl** (1 bis 50) und verrate mir nur das **Endergebnis**:\n\n"
            "1. 🧠 Denke dir eine Zahl.\n"
            "2. ✖️ **Multipliziere sie mit 3**.\n"
            "3. ➕ **Addiere 12**.\n"
            "4. ➖ **Ziehe deine geheime Startzahl einmal ab**."
        )
    )

    final_res = st.number_input(
        "Entre uniquement ton résultat final / Dein Endergebnis :",
        min_value=14,
        max_value=200,
        value=26,
        step=2,
    )
    if st.button("🔮 " + ("Deviner mon nombre secret !" if is_fr else "Meine Zahl erraten!"), type="primary"):
        if (final_res - 12) % 2 == 0 and final_res >= 14:
            guessed = (final_res - 12) // 2
            st.balloons()
            st.success(
                f"✨ Abracadabra ! Tu avais choisi le nombre **{guessed}** !"
                if is_fr
                else f"✨ Abrakadabra! Deine geheime Zahl war **{guessed}**!"
            )
        else:
            st.warning(
                "Hmm, ton résultat final devrait être un nombre pair ≥ 14 ! Vérifie ton calcul 😉"
                if is_fr
                else "Dein Ergebnis müsste eine gerade Zahl ≥ 14 sein! Prüfe deine Rechnung 😉"
            )

    with st.expander("🤫 " + ("Découvrir le secret du magicien (pour bluffer tes parents !)" if is_fr else "Das Geheimnis des Zauberers lüften!")):
        st.markdown(
            (
                "C'est le pouvoir du chapitre **N6 Algèbre** de ton manuel *iParcours* !\n"
                "- Appelons ton nombre secret $\\bigstar$.\n"
                "- Étape 2 : $3 \\times \\bigstar$ (trois étoiles).\n"
                "- Étape 3 : $3 \\times \\bigstar + 12$.\n"
                "- Étape 4 : on enlève une étoile $\\bigstar$ → il reste **$2 \\times \\bigstar + 12$** !\n"
                "- Pour lire dans tes pensées, il suffit donc de faire **$( \\text{Résultat} - 12 ) \\div 2$** ! Tu peux maintenant refaire ce tour à table ce soir !"
            )
            if is_fr
            else (
                "Dahinter steckt **N6 Algebra**!\n"
                "- Startzahl = $\\bigstar$. Nach $\\cdot 3$, $+ 12$ und $- \\bigstar$ bleibt immer **$2 \\cdot \\bigstar + 12$** übrig.\n"
                "- Ich rechne einfach **$( \\text{Ergebnis} - 12 ) : 2$** — probier den Trick heute Abend bei deinen Eltern aus!"
            )
        )

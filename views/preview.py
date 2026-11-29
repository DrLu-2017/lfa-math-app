import math
import streamlit as st
import plotly.graph_objects as go
from curriculum import DOMAINS, TOPICS, FICHES_METHODES
from gamification import TOPIC_ICONS

lang = st.session_state.lang
is_fr = lang == "FR"

st.header("🧪 Labo iParcours 6e & Fiches Méthodes" if is_fr else "🧪 Interaktives Labor & Methodenblätter")
st.caption(
    "Manipule les figures (programme 2025) et consulte tes Fiches Méthodes avant les contrôles."
    if is_fr
    else "Experimentiere visuell mit den Konzepten und lies die Methodenblätter vor der Klassenarbeit."
)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "🍕 Fractions (N2/N3)" if is_fr else "🍕 Brüche (N2/N3)",
        "🧩 Algèbre & Motifs (N6)" if is_fr else "🧩 Muster & Algebra (N6)",
        "📐 Angles & 180° (G3/G6)" if is_fr else "📐 Winkel & 180° (G3/G6)",
        "🖼️ Périmètre & Aire (M1)" if is_fr else "🖼️ Umfang & Fläche (M1)",
        "📑 Fiches Méthodes" if is_fr else "📑 Methodenblätter",
    ]
)

# ==========================================
# Tab 1: Fractions, Pourcentages & Demi-droite graduée
# ==========================================
with tab1:
    c1, c2 = st.columns([1, 2])
    with c1:
        den = st.slider("Dénominateur / Nenner", min_value=2, max_value=10, value=4)
        num = st.slider("Numérateur / Zähler", min_value=0, max_value=den * 2, value=3)

        pct = (num / den) * 100
        dec = num / den
        st.latex(rf"\frac{{{num}}}{{{den}}} = {dec:.3g} = {pct:.1f}\%")

        if num == den:
            st.success("= 1 unité entière (100 %)" if is_fr else "= 1 Ganzes (100 %)")
        elif num > den:
            q_ent, r_ent = divmod(num, den)
            st.info(
                f"Fraction > 1 : {q_ent} + {r_ent}/{den}"
                if is_fr
                else f"Bruch > 1 : {q_ent} + {r_ent}/{den}"
            )

    with c2:
        # Demi-droite graduée de 0 à 2
        fig_line = go.Figure()
        fig_line.add_trace(
            go.Scatter(
                x=[0, 2.1],
                y=[0, 0],
                mode="lines",
                line=dict(color="#334155", width=4),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        ticks_x = [i / den for i in range(2 * den + 1)]
        fig_line.add_trace(
            go.Scatter(
                x=ticks_x,
                y=[0] * len(ticks_x),
                mode="markers",
                marker=dict(size=[14 if i % den == 0 else 8 for i in range(len(ticks_x))], color="#64748B", symbol="line-ns-open", line=dict(width=2, color="#334155")),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        for u in [0, 1, 2]:
            fig_line.add_annotation(x=u, y=-0.25, text=f"<b>{u}</b>", showarrow=False, font=dict(size=15))

        target_x = num / den
        fig_line.add_trace(
            go.Scatter(
                x=[target_x],
                y=[0],
                mode="markers+text",
                marker=dict(size=18, color="#EA580C"),
                text=[f"{num}/{den}"],
                textposition="top center",
                textfont=dict(size=15, color="#EA580C"),
                showlegend=False,
            )
        )
        fig_line.update_layout(
            title="Demi-droite graduée (0 → 2)" if is_fr else "Zahlenstrahl (0 → 2)",
            height=220,
            margin=dict(t=40, b=20, l=20, r=20),
            xaxis=dict(visible=False, range=[-0.1, 2.2]),
            yaxis=dict(visible=False, range=[-0.5, 0.6]),
        )
        st.plotly_chart(fig_line, use_container_width=True)

# ==========================================
# Tab 2: N6 Algèbre & Motifs évolutifs (Nouveau 2025)
# ==========================================
with tab2:
    col_a, col_b = st.columns([1, 2])
    with col_a:
        depart = st.slider("Carrés de départ (fixes) / Startquadrate", 1, 4, 1)
        ajout = st.slider("Ajout par étape / Zuwachs pro Schritt", 1, 4, 3)
        etape = st.slider("Étape n / Schritt n", 1, 8, 3)
        total_carres = depart + ajout * etape

        st.metric("Total à l'étape n" if is_fr else "Gesamt bei Schritt n", f"{total_carres} carrés" if is_fr else f"{total_carres} Quadrate")
        st.latex(rf"\text{{Total}} = \underbrace{{{depart}}}_{{\text{{départ}}}} + \underbrace{{{ajout} \times {etape}}}_{{\text{{étape }} n}} = {total_carres}")
        st.info(
            f"Formule générale (étape $n$) : **{depart} + {ajout} × n**"
            if is_fr
            else f"Allgemeine Formel (Schritt $n$): **{depart} + {ajout} · n**"
        )

    with col_b:
        fig_m = go.Figure()
        # 画出固定方块(橙色)与每步新增方块(蓝色分支)
        xs, ys, colors = [], [], []
        for i in range(depart):
            xs.append(0)
            ys.append(i)
            colors.append("#EA580C")
        for step_idx in range(1, etape + 1):
            for k in range(ajout):
                xs.append(step_idx)
                ys.append(k)
                colors.append("#3B82F6")

        fig_m.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="markers",
                marker=dict(size=34, symbol="square", color=colors, line=dict(width=2, color="white")),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig_m.update_layout(
            title=("🟠 Départ fixe + 🔵 Briques ajoutées à chaque étape" if is_fr else "🟠 Startwert + 🔵 Zuwachs pro Schritt"),
            height=300,
            margin=dict(t=40, b=20, l=20, r=20),
            xaxis=dict(range=[-0.8, 9], dtick=1, title="Étapes" if is_fr else "Schritte"),
            yaxis=dict(visible=False, range=[-0.8, 4.5]),
        )
        st.plotly_chart(fig_m, use_container_width=True)

# ==========================================
# Tab 3: G3/G6 Angles & Somme des angles d'un triangle = 180°
# ==========================================
with tab3:
    ca, cb = st.columns([1, 2])
    with ca:
        ang_a = st.slider("Angle Â (°)", 20, 120, 60)
        max_b = min(140, 170 - ang_a)
        ang_b = st.slider("Angle B̂ (°)", 20, max_b, min(60, max_b))
        ang_c = 180 - ang_a - ang_b

        st.latex(rf"\widehat{{A}} + \widehat{{B}} + \widehat{{C}} = {ang_a}^\circ + {ang_b}^\circ + {ang_c}^\circ = 180^\circ")

        # 判定三角形类型
        angles_set = sorted([ang_a, ang_b, ang_c])
        if angles_set == [60, 60, 60]:
            nature = "Équilatéral (3 angles de 60°)" if is_fr else "Gleichseitig (3 × 60°)"
        elif 90 in angles_set and (ang_a == ang_b or ang_b == ang_c or ang_a == ang_c):
            nature = "Rectangle et isocèle !" if is_fr else "Rechtwinklig und gleichschenklig!"
        elif 90 in angles_set:
            nature = "Triangle rectangle (un angle droit 90°)" if is_fr else "Rechtwinkliges Dreieck (90°)"
        elif len(set(angles_set)) <= 2:
            nature = "Triangle isocèle (2 angles égaux)" if is_fr else "Gleichschenkliges Dreieck"
        elif angles_set[-1] > 90:
            nature = "Triangle avec un angle obtus (> 90°)" if is_fr else "Stumpfwinkliges Dreieck (> 90°)"
        else:
            nature = "Triangle quelconque (3 angles aigus)" if is_fr else "Spitzwinkliges Dreieck"
        st.success(f"📐 **{nature}**")

    with cb:
        # 构造顶点 A=(0,0), B=(10,0), 由角 A 与角 B 交点求 C
        rad_a = math.radians(ang_a)
        rad_b = math.radians(ang_b)
        # 正弦定理 AB = 10 => AC = 10 * sin(B) / sin(C)
        ac_len = 10.0 * math.sin(rad_b) / math.sin(math.radians(ang_c))
        cx = ac_len * math.cos(rad_a)
        cy = ac_len * math.sin(rad_a)

        fig_tri = go.Figure()
        fig_tri.add_trace(
            go.Scatter(
                x=[0, 10, cx, 0],
                y=[0, 0, cy, 0],
                fill="toself",
                fillcolor="rgba(22, 163, 74, 0.2)",
                line=dict(color="#16A34A", width=3),
                mode="lines+markers+text",
                text=[f"A ({ang_a}°)", f"B ({ang_b}°)", f"C ({ang_c}°)", ""],
                textposition=["bottom left", "bottom right", "top center", "bottom left"],
                textfont=dict(size=14, color="#14532D"),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig_tri.update_layout(
            height=320,
            margin=dict(t=30, b=30, l=30, r=30),
            xaxis=dict(visible=False, scaleanchor="y", scaleratio=1),
            yaxis=dict(visible=False),
        )
        st.plotly_chart(fig_tri, use_container_width=True)

# ==========================================
# Tab 4: M1 Périmètre & Aire
# ==========================================
with tab4:
    col_ctrl, col_plot = st.columns([1, 2])
    with col_ctrl:
        L = st.slider("Longueur L / Länge a (cm)", 1, 12, 6)
        l = st.slider("Largeur l / Breite b (cm)", 1, 10, 4)
        show_tri = st.toggle(
            "Couper en triangle rectangle" if is_fr else "Als rechtwinkliges Dreieck teilen",
            value=False,
        )

        perim = 2 * (L + l)
        aire_rect = L * l
        aire_tri = aire_rect / 2

        st.divider()
        if not show_tri:
            st.metric("Périmètre / Umfang (P)", f"{perim} cm")
            st.metric("Aire / Flächeninhalt (A)", f"{aire_rect} cm²")
            st.latex(rf"P = 2 \times ({L} + {l}) = {perim} \quad | \quad \mathcal{{A}} = {L} \times {l} = {aire_rect}")
        else:
            st.metric("Aire du triangle / Dreiecksfläche", f"{aire_tri:g} cm²")
            st.latex(rf"\mathcal{{A}}_{{\triangle}} = \frac{{{L} \times {l}}}{{2}} = {aire_tri:g}")

    with col_plot:
        fig_geo = go.Figure()
        fig_geo.add_trace(
            go.Scatter(
                x=[0, L, L, 0, 0],
                y=[0, 0, l, l, 0],
                fill="toself",
                fillcolor="rgba(59, 130, 246, 0.25)" if not show_tri else "rgba(229, 231, 235, 0.35)",
                line=dict(color="#2563EB", width=3, dash="solid" if not show_tri else "dot"),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        if show_tri:
            fig_geo.add_trace(
                go.Scatter(
                    x=[0, L, 0, 0],
                    y=[0, 0, l, 0],
                    fill="toself",
                    fillcolor="rgba(16, 185, 129, 0.35)",
                    line=dict(color="#059669", width=3),
                    hoverinfo="skip",
                    showlegend=False,
                )
            )
        fig_geo.update_layout(
            height=320,
            margin=dict(t=20, b=20, l=20, r=20),
            xaxis=dict(range=[-1, 13], dtick=1, scaleanchor="y", scaleratio=1),
            yaxis=dict(range=[-1, 11], dtick=1),
        )
        st.plotly_chart(fig_geo, use_container_width=True)

# ==========================================
# Tab 5: Fiches Méthodes (对应老师要求的 B. Fiches méthodes)
# ==========================================
with tab5:
    st.info(
        "📌 Ces **Fiches Méthodes** résument l'essentiel de ton cahier-manuel *iParcours 6e (2025)* pour préparer tes Devoirs Maison et Sommatifs."
        if is_fr
        else "📌 Kompakte Methodenblätter passend zu allen Kapiteln aus *iParcours 6e (2025)*."
    )
    for dom_key, dom_meta in DOMAINS.items():
        st.markdown(f"### {dom_meta['badge']} {dom_meta[lang]}")
        for t_key, t_meta in TOPICS.items():
            if t_meta["domain"] == dom_key:
                icon = TOPIC_ICONS.get(t_key, "📘")
                with st.expander(f"{icon} {t_meta[lang]}", expanded=False):
                    st.markdown(FICHES_METHODES[t_key][lang])

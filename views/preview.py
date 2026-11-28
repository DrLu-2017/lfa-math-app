import streamlit as st
import plotly.graph_objects as go

lang = st.session_state.lang
is_fr = lang == "FR"

st.header("🧪 Labo de Découverte Interactive" if is_fr else "🧪 Interaktives Entdeckungs-Labor")
st.caption(
    "Déplace les curseurs pour comprendre les notions avant les exercices."
    if is_fr
    else "Bewege die Schieberegler, um die Konzepte vor dem Üben visuell zu verstehen."
)

tab1, tab2 = st.tabs(
    [
        "🍕 Fractions & Pourcentages" if is_fr else "🍕 Brüche & Prozente",
        "📐 Périmètre & Aire" if is_fr else "📐 Umfang & Flächeninhalt",
    ]
)

# ==========================================
# Tab 1: 分数、小数与百分比可视化
# ==========================================
with tab1:
    c1, c2 = st.columns([1, 2])
    with c1:
        den = st.slider("Dénominateur / Nenner", min_value=2, max_value=12, value=4)
        num = st.slider("Numérateur / Zähler", min_value=0, max_value=den, value=min(1, den))

        pct = (num / den) * 100
        dec = num / den
        st.latex(rf"\frac{{{num}}}{{{den}}} = {dec:.3f}\ldots \approx {pct:.1f}\%")

        if num == den:
            st.success("= 1 entier (100 %)" if is_fr else "= 1 Ganzes (100 %)")
        elif num * 2 == den:
            st.info("= La moitié (50 %)" if is_fr else "= Die Hälfte (50 %)")

    with c2:
        labels = [f"Part {i+1}" for i in range(den)]
        colors = ["#3B82F6" if i < num else "#E5E7EB" for i in range(den)]

        fig_pie = go.Figure(
            data=[
                go.Pie(
                    labels=labels,
                    values=[1] * den,
                    marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
                    textinfo="none",
                    hoverinfo="skip",
                    sort=False,
                )
            ]
        )
        fig_pie.update_layout(
            showlegend=False,
            height=320,
            margin=dict(t=10, b=10, l=10, r=10),
        )
        st.plotly_chart(fig_pie, use_container_width=True)

# ==========================================
# Tab 2: 矩形与直角三角形的周长/面积
# ==========================================
with tab2:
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

        # 完整矩形底框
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

        # 如果开启直角三角形切割，高亮一半面积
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
            height=340,
            margin=dict(t=20, b=20, l=20, r=20),
            xaxis=dict(range=[-0.5, 13], dtick=1, zeroline=False, title="cm"),
            yaxis=dict(range=[-0.5, 11], dtick=1, zeroline=False, scaleanchor="x", scaleratio=1, title="cm"),
        )
        st.plotly_chart(fig_geo, use_container_width=True)

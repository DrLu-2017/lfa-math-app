import streamlit as st
from db import get_stats, get_students_in_family, buy_island_item, set_island_slot
from gamification import ISLAND_ITEMS, render_island_html, compute_island_stars

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)

st.header(
    f"🏡 {stats['island_name']} — Boutique Nook & Déco"
    if is_fr
    else f"🏡 {stats['island_name']} — Nooks Laden & Inselbau"
)
st.caption(
    f"Gagne des Clochettes (🔔) en faisant des maths pour agrandir ton île et inviter des habitants ! Solde actuel : **{stats['coins']} 🔔**"
    if is_fr
    else f"Verdiene Sternis (🔔) durch Mathe-Aufgaben und baue deine Insel aus! Guthaben: **{stats['coins']} 🔔**"
)

# 1. 小岛全景展示
st.markdown(
    render_island_html(
        stats["island_grid"],
        stats["island_name"],
        stats["username"],
        stats["avatar"],
        stats["inventory"],
    ),
    unsafe_allow_html=True,
)

stars = compute_island_stars(stats["inventory"])
st.info(
    f"⭐ Note de l'île (Marie / Isabelle) : **{stars} / 5 étoiles** · Objets possédés : **{len(stats['inventory'])} / {len(ISLAND_ITEMS) - 1}**"
    if is_fr
    else f"⭐ Insel-Bewertung (Melinda): **{stars} / 5 Sterne** · Items: **{len(stats['inventory'])} / {len(ISLAND_ITEMS) - 1}**"
)

tab_shop, tab_build, tab_visit = st.tabs(
    [
        "🦝 Boutique Nook" if is_fr else "🦝 Nooks Laden",
        "🎨 Décorer les parcelles" if is_fr else "🎨 Insel gestalten",
        "✈️ Visiter la famille" if is_fr else "✈️ Familie besuchen",
    ]
)

# ==========================================
# Tab 1: Boutique Nook
# ==========================================
with tab_shop:
    shop_items = [(k, v) for k, v in ISLAND_ITEMS.items() if v["price"] > 0]
    cols = st.columns(3)
    for idx, (item_id, meta) in enumerate(shop_items):
        owned = item_id in stats["inventory"]
        can_afford = stats["coins"] >= meta["price"]
        with cols[idx % 3]:
            with st.container(border=True):
                st.markdown(f"### {meta['emoji']} {meta[lang]}")
                cat_lbl = {
                    "nature": "🌿 Nature" if is_fr else "🌿 Natur",
                    "building": "🏗️ Bâtiment" if is_fr else "🏗️ Gebäude",
                    "villager": "🐾 Habitant" if is_fr else "🐾 Bewohner",
                }.get(meta["cat"], meta["cat"])
                st.caption(f"{cat_lbl} · **{meta['price']} 🔔**")

                if owned:
                    st.button(
                        "✅ Déjà sur ton île" if is_fr else "✅ Im Besitz",
                        key=f"own_{item_id}",
                        disabled=True,
                        use_container_width=True,
                    )
                else:
                    if st.button(
                        f"🔔 Acheter ({meta['price']})" if is_fr else f"🔔 Kaufen ({meta['price']})",
                        key=f"buy_{item_id}",
                        disabled=not can_afford,
                        type="primary" if can_afford else "secondary",
                        use_container_width=True,
                    ):
                        ok, _ = buy_island_item(sid, item_id, meta["price"])
                        if ok:
                            st.balloons()
                            st.toast(f"🎉 {meta['emoji']} {meta[lang]} ajouté à ton inventaire !")
                            st.rerun()

# ==========================================
# Tab 2: 布置 8 块小岛土地
# ==========================================
with tab_build:
    st.caption(
        "Choisis l'objet à placer sur chacune des 8 parcelles de ton île :"
        if is_fr
        else "Wähle für jedes der 8 Inselfelder ein Deko-Objekt aus deinem Inventar:"
    )
    placeable = ["empty"] + [k for k in stats["inventory"] if k != "empty"]

    c_left, c_right = st.columns(2)
    for idx in range(8):
        cur_item = stats["island_grid"][idx] if idx < len(stats["island_grid"]) else "empty"
        if cur_item not in placeable:
            cur_item = "empty"
        target_col = c_left if idx % 2 == 0 else c_right
        with target_col:
            with st.container(border=True):
                chosen = st.selectbox(
                    f"Parcelle #{idx + 1}" if is_fr else f"Feld #{idx + 1}",
                    options=placeable,
                    index=placeable.index(cur_item),
                    format_func=lambda k: f"{ISLAND_ITEMS[k]['emoji']} {ISLAND_ITEMS[k][lang]}",
                    key=f"slot_{sid}_{idx}",
                )
                if chosen != cur_item:
                    set_island_slot(sid, idx, chosen)
                    st.toast("✨ Île mise à jour !" if is_fr else "✨ Insel aktualisiert!")
                    st.rerun()

# ==========================================
# Tab 3: 家庭串门 (查看同一家庭里其他成员的小岛)
# ==========================================
with tab_visit:
    members = get_students_in_family(stats["family_id"])
    others = [m for m in members if m["id"] != sid]
    if not others:
        st.info(
            "Tu es actuellement le/la seul(e) habitant(e) de ce foyer ! Les parents peuvent ajouter un frère ou une sœur dans **👨‍👩‍👧 Espace Parent** pour visiter son île !"
            if is_fr
            else "Du bist aktuell das einzige Kind in dieser Familie! Im Eltern-Bereich können weitere Kinder hinzugefügt werden."
        )
    else:
        for sib in others:
            sib_stats = get_stats(sib["id"])
            st.markdown(
                render_island_html(
                    sib_stats["island_grid"],
                    sib_stats["island_name"],
                    sib_stats["username"],
                    sib_stats["avatar"],
                    sib_stats["inventory"],
                ),
                unsafe_allow_html=True,
            )
            st.caption(
                f"⚡ {sib_stats['xp']} XP · 🔔 {sib_stats['coins']} Clochettes · 🔥 {sib_stats['streak']} j"
            )

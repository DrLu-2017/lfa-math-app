import streamlit as st
from db import get_stats, get_students_in_family, buy_island_item, set_island_slot, set_student_theme
from themes import THEMES, get_theme_meta, render_world_html, compute_world_stars

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)
theme_key = stats.get("theme", "nook")
t_meta = get_theme_meta(theme_key)
items_map = t_meta["items"]
cur_icon = t_meta["currency_icon"]
cur_name = t_meta["currency_FR"] if is_fr else t_meta["currency_DE"]

st.header(
    f"🎨 Univers & {t_meta['shop_FR']}"
    if is_fr
    else f"🎨 Themenwelten & {t_meta['shop_DE']}"
)
st.caption(
    f"Change de thème à tout moment ! Ton solde de **{stats['coins']} {cur_icon} ({cur_name})** est conservé entre tous les mondes."
    if is_fr
    else f"Wechsle jederzeit die Welt! Dein Guthaben von **{stats['coins']} {cur_icon} ({cur_name})** bleibt erhalten."
)

# 1. 五大养成主题世界选择器
with st.expander("🌍 " + ("Choisir mon thème d'aventure (5 mondes)" if is_fr else "Abenteuer-Thema wählen (5 Welten)"), expanded=True):
    t_cols = st.columns(5)
    for idx, (tk, tm) in enumerate(THEMES.items()):
        is_active = tk == theme_key
        with t_cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {tm['icon']}")
                st.markdown(f"**{tm[lang]}**")
                st.caption(tm[f"desc_{lang}"])
                if st.button(
                    ("✅ Actif" if is_fr else "✅ Aktiv") if is_active else ("Choisir" if is_fr else "Wählen"),
                    key=f"pick_theme_{sid}_{tk}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                ):
                    set_student_theme(sid, tk)
                    st.toast(f"{tm['icon']} {tm[lang]} !")
                    st.rerun()

# 2. 当前主题世界全景展示
world_label = f"{stats['island_name']} · {t_meta['world_FR'] if is_fr else t_meta['world_DE']}"
st.markdown(
    render_world_html(
        theme_key,
        stats["island_grid"],
        world_label,
        stats["username"],
        stats["avatar"],
        stats["inventory"],
        lang=lang,
    ),
    unsafe_allow_html=True,
)

stars = compute_world_stars(theme_key, stats["inventory"])
total_buyable = len([k for k in items_map if k != "empty"])
st.info(
    f"⭐ Progression de la base : **{stars} / 5 étoiles** · Objets débloqués : **{len(stats['inventory'])} / {total_buyable}**"
    if is_fr
    else f"⭐ Basis-Bewertung: **{stars} / 5 Sterne** · Items: **{len(stats['inventory'])} / {total_buyable}**"
)

tab_shop, tab_build, tab_visit = st.tabs(
    [
        f"{t_meta['icon']} {t_meta['shop_FR'] if is_fr else t_meta['shop_DE']}",
        "🎨 Aménager les 8 emplacements" if is_fr else "🎨 8 Felder gestalten",
        "✈️ Visiter la famille" if is_fr else "✈️ Familie besuchen",
    ]
)

# ==========================================
# Tab 1: 当前主题商店
# ==========================================
with tab_shop:
    shop_items = [(k, v) for k, v in items_map.items() if v["price"] > 0]
    cols = st.columns(3)
    for idx, (item_id, meta) in enumerate(shop_items):
        owned = item_id in stats["inventory"]
        can_afford = stats["coins"] >= meta["price"]
        with cols[idx % 3]:
            with st.container(border=True):
                st.markdown(f"### {meta['emoji']} {meta[lang]}")
                cat_lbl = {
                    "nature": "🌿 Nature / Décor" if is_fr else "🌿 Natur",
                    "building": "🏗️ Bâtiment / Équipement" if is_fr else "🏗️ Gebäude",
                    "villager": "🐾 Compagnon / Allié" if is_fr else "🐾 Begleiter",
                }.get(meta["cat"], meta["cat"])
                st.caption(f"{cat_lbl} · **{meta['price']} {cur_icon}**")

                if owned:
                    st.button(
                        "✅ Déjà acquis" if is_fr else "✅ Im Besitz",
                        key=f"own_{theme_key}_{item_id}",
                        disabled=True,
                        use_container_width=True,
                    )
                else:
                    if st.button(
                        f"{cur_icon} Acheter ({meta['price']})" if is_fr else f"{cur_icon} Kaufen ({meta['price']})",
                        key=f"buy_{theme_key}_{item_id}",
                        disabled=not can_afford,
                        type="primary" if can_afford else "secondary",
                        use_container_width=True,
                    ):
                        ok, _ = buy_island_item(sid, item_id, meta["price"])
                        if ok:
                            st.balloons()
                            st.toast(f"🎉 {meta['emoji']} {meta[lang]} ajouté à ta base !")
                            st.rerun()

# ==========================================
# Tab 2: 布置 8 块基地位置
# ==========================================
with tab_build:
    st.caption(
        "Choisis l'élément à placer sur chacun des 8 emplacements de ton monde :"
        if is_fr
        else "Wähle für jedes der 8 Felder ein Objekt aus deinem Inventar:"
    )
    placeable = ["empty"] + [k for k in stats["inventory"] if k != "empty" and k in items_map]

    c_left, c_right = st.columns(2)
    for idx in range(8):
        cur_item = stats["island_grid"][idx] if idx < len(stats["island_grid"]) else "empty"
        if cur_item not in placeable:
            cur_item = "empty"
        target_col = c_left if idx % 2 == 0 else c_right
        with target_col:
            with st.container(border=True):
                chosen = st.selectbox(
                    f"Emplacement #{idx + 1}" if is_fr else f"Feld #{idx + 1}",
                    options=placeable,
                    index=placeable.index(cur_item),
                    format_func=lambda k: f"{items_map[k]['emoji']} {items_map[k][lang]}",
                    key=f"slot_{sid}_{theme_key}_{idx}",
                )
                if chosen != cur_item:
                    set_island_slot(sid, idx, chosen)
                    st.toast("✨ Base mise à jour !" if is_fr else "✨ Basis aktualisiert!")
                    st.rerun()

# ==========================================
# Tab 3: 家庭串门 (每个孩子以自己选择的主题展示!)
# ==========================================
with tab_visit:
    members = get_students_in_family(stats["family_id"])
    others = [m for m in members if m["id"] != sid]
    if not others:
        st.info(
            "Tu es actuellement le/la seul(e) joueur(euse) de ce foyer ! Les parents peuvent ajouter un frère ou une sœur dans **👨‍👩‍👧 Espace Parent** pour visiter son univers !"
            if is_fr
            else "Du bist aktuell das einzige Kind in dieser Familie! Im Eltern-Bereich können weitere Kinder hinzugefügt werden."
        )
    else:
        for sib in others:
            sib_stats = get_stats(sib["id"])
            sib_t = sib_stats.get("theme", "nook")
            sib_meta = get_theme_meta(sib_t)
            st.markdown(
                render_world_html(
                    sib_t,
                    sib_stats["island_grid"],
                    f"{sib_stats['island_name']} · {sib_meta[lang]}",
                    sib_stats["username"],
                    sib_stats["avatar"],
                    sib_stats["inventory"],
                    lang=lang,
                ),
                unsafe_allow_html=True,
            )
            st.caption(
                f"⚡ {sib_stats['xp']} XP · {sib_meta['currency_icon']} {sib_stats['coins']} · 🔥 {sib_stats['streak']} j"
            )

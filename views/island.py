import streamlit as st
from db import (
    get_stats,
    get_students_in_family,
    buy_island_item,
    set_island_slot,
    get_student_tradeable_items,
    create_market_listing,
    get_market_listings,
    cancel_market_listing,
    buy_market_listing,
    create_trade_offer,
    get_trade_offers,
    respond_trade_offer,
    get_family_leaderboard,
)
from themes import THEMES, get_theme_meta, render_world_html, compute_world_stars
from gamification import get_level_info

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
    f"{t_meta['icon']} {t_meta['world_FR']} & {t_meta['shop_FR']}"
    if is_fr
    else f"{t_meta['icon']} {t_meta['world_DE']} & {t_meta['shop_DE']}"
)
st.caption(
    f"Gagne des {cur_name} ({cur_icon}), achète, vends ou échange avec ta famille ! Solde : **{stats['coins']} {cur_icon}** (thème modifiable dans **⚙️ Paramètres**)."
    if is_fr
    else f"Verdiene {cur_name} ({cur_icon}), handle oder tausche mit deiner Familie! Guthaben: **{stats['coins']} {cur_icon}**."
)

# 1. 当前主题世界全景展示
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

members = get_students_in_family(stats["family_id"])
others = [m for m in members if m["id"] != sid]
pending_in_count = stats.get("pending_trades", 0)
market_active_count = stats.get("market_count", 0)

tab_shop, tab_build, tab_market, tab_trade, tab_rank = st.tabs(
    [
        f"{t_meta['icon']} {t_meta['shop_FR'] if is_fr else t_meta['shop_DE']}",
        "🎨 " + ("Aménager" if is_fr else "Gestalten"),
        "🏪 " + (f"Marché ({market_active_count})" if is_fr else f"Marktplatz ({market_active_count})"),
        "🤝 " + (f"Échanges ({pending_in_count})" if pending_in_count else ("Échanges" if is_fr else "Tauschen")),
        "🏆 " + ("Classement & Visites" if is_fr else "Rangliste & Besuche"),
    ]
)

# ==========================================
# Tab 1: 系统主题商店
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
# Tab 3: 家庭内部买卖市场 (Marché Familial)
# ==========================================
with tab_market:
    st.subheader("🏪 " + ("Marché d'occasion de la famille" if is_fr else "Familien-Marktplatz"))
    st.caption(
        "Mets tes objets en vente pour gagner des pièces ou achète les trouvailles de tes frères et sœurs !"
        if is_fr
        else "Verkaufe deine Items oder kaufe Schätze von deinen Geschwistern!"
    )

    m_col_buy, m_col_sell = st.columns([3, 2])

    with m_col_buy:
        st.markdown("#### 🛒 " + ("Annonces en cours" if is_fr else "Aktuelle Angebote"))
        listings = get_market_listings(stats["family_id"], status="active")
        if not listings:
            st.info("Aucun objet en vente pour le moment." if is_fr else "Aktuell stehen keine Items zum Verkauf.")
        for lst in listings:
            lt_meta = get_theme_meta(lst["theme_key"])
            li_meta = lt_meta["items"].get(lst["item_id"])
            if not li_meta:
                continue
            is_mine = lst["seller_id"] == sid
            with st.container(border=True):
                lc1, lc2 = st.columns([3, 2])
                lc1.markdown(f"**{li_meta['emoji']} {li_meta[lang]}** *({lt_meta['icon']} {lt_meta[lang].split('(')[0].strip()})*")
                lc1.caption(
                    f"{'Vendeur' if is_fr else 'Verkäufer'} : {lst['seller_avatar']} {lst['seller_name']} · **{lst['price']} {cur_icon}**"
                )
                if is_mine:
                    if lc2.button("❌ Retirer" if is_fr else "❌ Zurückziehen", key=f"cancel_lst_{lst['id']}", use_container_width=True):
                        cancel_market_listing(lst["id"], sid)
                        st.toast("↩️ Objet remis dans ton inventaire !" if is_fr else "↩️ Zurück im Inventar!")
                        st.rerun()
                else:
                    can_buy = stats["coins"] >= lst["price"]
                    if lc2.button(
                        f"💰 Acheter ({lst['price']} {cur_icon})" if is_fr else f"💰 Kaufen ({lst['price']} {cur_icon})",
                        key=f"buy_lst_{lst['id']}",
                        type="primary" if can_buy else "secondary",
                        disabled=not can_buy,
                        use_container_width=True,
                    ):
                        ok, err = buy_market_listing(lst["id"], sid)
                        if ok:
                            st.balloons()
                            st.toast(f"🎉 {li_meta['emoji']} {li_meta[lang]} acheté !")
                            st.rerun()
                        elif err == "already_owned":
                            st.warning("Tu possèdes déjà cet objet !" if is_fr else "Dieses Item besitzt du bereits!")
                        else:
                            st.error("Achat impossible." if is_fr else "Kauf nicht möglich.")

    with m_col_sell:
        with st.container(border=True):
            st.markdown("#### 🏷️ " + ("Vendre un de mes objets" if is_fr else "Eines meiner Items verkaufen"))
            my_items = get_student_tradeable_items(sid)
            if not my_items:
                st.caption(
                    "Achète d'abord un décor ou un compagnon dans la Boutique pour pouvoir le revendre !"
                    if is_fr
                    else "Kaufe zuerst ein Item im Laden, um es hier verkaufen zu können!"
                )
            else:
                def _fmt_owned(pair):
                    tk, iid = pair
                    tm_ = get_theme_meta(tk)
                    im_ = tm_["items"][iid]
                    return f"{im_['emoji']} {im_[lang]} ({tm_['icon']} · valeur {im_['price']})"

                sel_sell = st.selectbox("Objet à vendre / Item", options=my_items, format_func=_fmt_owned, key=f"sell_item_{sid}")
                default_p = max(5, get_theme_meta(sel_sell[0])["items"][sel_sell[1]]["price"] - 5)
                sell_price = st.number_input("Prix de vente / Verkaufspreis", min_value=1, max_value=300, value=default_p, step=5)
                if st.button("📢 Mettre en vente" if is_fr else "📢 Einstellen", type="primary", use_container_width=True):
                    ok, _ = create_market_listing(sid, sel_sell[0], sel_sell[1], int(sell_price))
                    if ok:
                        st.toast("🏷️ Annonce publiée sur le Marché !" if is_fr else "🏷️ Angebot veröffentlicht!")
                        st.rerun()

# ==========================================
# Tab 4: 家庭内部 1 对 1 交换 (Échanges)
# ==========================================
with tab_trade:
    st.subheader("🤝 " + ("Échanges entre frères et sœurs" if is_fr else "Tauschbörse der Familie"))
    if not others:
        st.info(
            "Tu es seul(e) dans ce foyer pour l'instant. Ajoute un frère ou une sœur dans **👨‍👩‍👧 Espace Parent** pour faire des échanges !"
            if is_fr
            else "Aktuell nur ein Kind in der Familie. Im Eltern-Bereich können weitere Kinder hinzugefügt werden!"
        )
    else:
        tr_col1, tr_col2 = st.columns(2)

        with tr_col1:
            st.markdown("#### 📥 " + ("Propositions reçues & envoyées" if is_fr else "Eingegangene & gesendete Angebote"))
            offers = get_trade_offers(sid)
            if not offers:
                st.caption("Aucune proposition d'échange pour le moment." if is_fr else "Noch keine Tauschangebote.")
            for off in offers:
                o_meta = get_theme_meta(off["offer_theme"])["items"].get(off["offer_item"])
                r_meta = get_theme_meta(off["request_theme"])["items"].get(off["request_item"])
                if not o_meta or not r_meta:
                    continue
                is_incoming = off["to_student_id"] == sid
                bonus_txt = f" (+{off['bonus_coins']} {cur_icon})" if off["bonus_coins"] > 0 else ""

                with st.container(border=True):
                    if is_incoming:
                        st.markdown(f"**{off['from_avatar']} {off['from_name']}** te propose :")
                        st.write(f"🎁 Donne : **{o_meta['emoji']} {o_meta[lang]}**{bonus_txt}  ↔️  🙏 Contre ton : **{r_meta['emoji']} {r_meta[lang]}**")
                    else:
                        st.markdown(f"À **{off['to_avatar']} {off['to_name']}** :")
                        st.write(f"🎁 Tu donnes : **{o_meta['emoji']} {o_meta[lang]}**{bonus_txt}  ↔️  🙏 Contre : **{r_meta['emoji']} {r_meta[lang]}**")

                    if off["status"] == "pending":
                        if is_incoming:
                            b1, b2 = st.columns(2)
                            if b1.button("✅ Accepter" if is_fr else "✅ Annehmen", key=f"acc_tr_{off['id']}", type="primary", use_container_width=True):
                                ok, res = respond_trade_offer(off["id"], sid, "accept")
                                if ok:
                                    st.balloons()
                                    st.toast("🤝 Échange réussi !" if is_fr else "🤝 Tausch erfolgreich!")
                                    st.rerun()
                                else:
                                    st.error(f"Impossible ({res}) — l'un de vous possède déjà l'objet ou ne l'a plus.")
                            if b2.button("❌ Refuser" if is_fr else "❌ Ablehnen", key=f"dec_tr_{off['id']}", use_container_width=True):
                                respond_trade_offer(off["id"], sid, "decline")
                                st.rerun()
                        else:
                            if st.button("🚫 Annuler ma proposition" if is_fr else "🚫 Zurückziehen", key=f"can_tr_{off['id']}", use_container_width=True):
                                respond_trade_offer(off["id"], sid, "cancel")
                                st.rerun()
                    else:
                        status_lbl = {"accepted": "✅ Accepté", "declined": "❌ Refusé", "cancelled": "🚫 Annulé"}.get(off["status"], off["status"])
                        st.caption(f"Statut : {status_lbl}")

        with tr_col2:
            with st.container(border=True):
                st.markdown("#### ✉️ " + ("Proposer un nouvel échange" if is_fr else "Neuen Tausch vorschlagen"))
                sib_map = {m["id"]: f"{m['avatar']} {m['username']}" for m in others}
                target_sib = st.selectbox("Avec qui échanger ?", options=list(sib_map.keys()), format_func=lambda x: sib_map[x], key=f"tr_target_{sid}")

                my_tradeables = get_student_tradeable_items(sid)
                sib_tradeables = get_student_tradeable_items(target_sib)

                if not my_tradeables or not sib_tradeables:
                    st.caption(
                        "Vous devez chacun posséder au moins 1 objet acheté en boutique pour faire un échange !"
                        if is_fr
                        else "Beide brauchen mindestens 1 gekauftes Item für einen Tausch!"
                    )
                else:
                    def _fmt_tr(pair):
                        tk, iid = pair
                        tm_ = get_theme_meta(tk)
                        im_ = tm_["items"][iid]
                        return f"{im_['emoji']} {im_[lang]} ({tm_['icon']})"

                    my_pick = st.selectbox("Je donne / Ich gebe :", options=my_tradeables, format_func=_fmt_tr, key=f"tr_my_{sid}")
                    sib_pick = st.selectbox("Je demande / Ich möchte :", options=sib_tradeables, format_func=_fmt_tr, key=f"tr_sib_{sid}_{target_sib}")
                    bonus = st.number_input(
                        f"Ajouter un bonus ({cur_icon} optionnel)" if is_fr else f"Bonus ({cur_icon} optional)",
                        min_value=0,
                        max_value=max(0, stats["coins"]),
                        value=0,
                        step=5,
                    )
                    if st.button("📨 Envoyer la proposition" if is_fr else "📨 Angebot senden", type="primary", use_container_width=True):
                        ok, err = create_trade_offer(sid, target_sib, my_pick[0], my_pick[1], sib_pick[0], sib_pick[1], int(bonus))
                        if ok:
                            st.toast("📨 Proposition envoyée !" if is_fr else "📨 Tauschangebot gesendet!")
                            st.rerun()
                        else:
                            st.error(f"Erreur : {err}")

# ==========================================
# Tab 5: 家庭排行榜 (Classement) & 串门
# ==========================================
with tab_rank:
    st.subheader("🏆 " + ("Classement de la Famille" if is_fr else "Familien-Rangliste"))
    board = get_family_leaderboard(stats["family_id"])

    # 领奖台卡片 (Top 3)
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    p_cols = st.columns(min(3, len(board)))
    for idx, entry in enumerate(board[:3]):
        em = get_theme_meta(entry["theme"])
        elvl = get_level_info(entry["xp"], lang, entry["theme"])
        with p_cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {medals.get(entry['rank'], '🏅')} #{entry['rank']} {entry['avatar']} {entry['username']}")
                st.caption(f"{em['icon']} {elvl['icon']} Niv.{elvl['level']} {elvl['title']}")
                st.metric("⚡ XP", entry["xp"], delta=f"{entry['total_correct']} ✅")
                st.caption(f"{em['currency_icon']} {entry['coins']} · {'⭐' * entry['stars']} · ⚡ Blitz {entry['blitz_best']}")

    # 完整排行榜数据表
    table_rows = []
    for entry in board:
        em = get_theme_meta(entry["theme"])
        elvl = get_level_info(entry["xp"], lang, entry["theme"])
        table_rows.append(
            {
                "Rang": f"{medals.get(entry['rank'], '🏅')} #{entry['rank']}",
                "Joueur": f"{entry['avatar']} {entry['username']}",
                "Monde": f"{em['icon']} {em[lang].split('(')[0].strip()}",
                "Niveau": f"{elvl['icon']} Lv.{elvl['level']}",
                "XP": entry["xp"],
                "Pièces": f"{entry['coins']} {em['currency_icon']}",
                "Base": "⭐" * entry["stars"],
                "Réussis": entry["total_correct"],
                "Combo Max": f"x{entry['best_combo']}",
                "Blitz": entry["blitz_best"],
            }
        )
    st.dataframe(table_rows, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("✈️ " + ("Visiter les mondes de la famille" if is_fr else "Familien-Welten besuchen"))
    if not others:
        st.info(
            "Tu es actuellement le/la seul(e) joueur(euse) de ce foyer ! Les parents peuvent ajouter un frère ou une sœur dans **👨‍👩‍👧 Espace Parent**."
            if is_fr
            else "Du bist aktuell das einzige Kind in dieser Familie!"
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

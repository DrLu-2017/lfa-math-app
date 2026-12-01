from __future__ import annotations
import streamlit as st
from db import (
    get_families,
    get_family,
    get_students_in_family,
    get_stats,
    get_topic_progress,
    create_family_with_children,
    complete_student_onboarding,
)
from gamification import AVATARS, get_level_info
from themes import THEMES, get_theme_meta


def render_login_portal(families: list[dict] | None = None, preloaded_members: list[dict] | None = None):
    lang = st.session_state.get("lang", "FR")
    is_fr = lang == "FR"

    if families is None:
        families = get_families()
    fam_ids = [f["id"] for f in families]
    if "active_family_id" not in st.session_state or st.session_state.active_family_id not in fam_ids:
        st.session_state.active_family_id = fam_ids[0]

    # 1. Stitch 顶部村落欢迎横幅 + 右侧语言切换
    b_left, b_right = st.columns([3.5, 1])
    with b_left:
        st.markdown(
            f"""
            <div class="lfa-hero" style="margin-bottom:0.6rem;">
                <div style="margin-bottom:0.55rem;">
                    <span class="lfa-pill lfa-pill-mint">🏡 PORTAIL DU VILLAGE · DORFPORTAL</span>
                    <span class="lfa-pill lfa-pill-amber">iParcours 6e · 2025</span>
                </div>
                <h2>{'Bienvenue sur l’Île Mathématique !' if is_fr else 'Willkommen auf der Mathe-Insel!'}</h2>
                <p>{'Choisis ton passeport d’aventurier ou accède au salon des parents sereinement.' if is_fr else 'Wähle deinen Abenteuer-Pass oder wechsle entspannt in den Eltern-Bereich.'}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with b_right:
        with st.container(border=True):
            st.caption("🌐 Langue active")
            st.session_state.lang = st.radio(
                "Langue / Sprache",
                options=["FR", "DE"],
                horizontal=True,
                index=0 if lang == "FR" else 1,
                key="portal_lang",
                label_visibility="collapsed",
            )
            lang = st.session_state.lang
            is_fr = lang == "FR"

    tab_login, tab_create = st.tabs(
        [
            "🪪 " + ("Passeports & Connexion" if is_fr else "Pässe & Login"),
            "✨ " + ("Créer une nouvelle Famille" if is_fr else "Neue Familie erstellen"),
        ]
    )

    # ==========================================
    # Tab 1: Stitch 家庭登录大厅
    # ==========================================
    with tab_login:
        head_l, head_r = st.columns([3, 1.4])
        with head_l:
            st.markdown(
                f"### 🟢 {'Passeports des Enfants' if is_fr else 'Kinder-Profile'} <span style='font-size:0.9rem;color:#64748B;font-weight:500;'>/ {'Kinder-Profile' if is_fr else 'Passeports des Enfants'}</span>",
                unsafe_allow_html=True,
            )
        with head_r:
            if len(families) > 1:
                fam_map = {f["id"]: f"🏡 {f['family_name']} ({f['island_name']})" for f in families}
                chosen_fam = st.selectbox(
                    "Famille",
                    options=fam_ids,
                    index=fam_ids.index(st.session_state.active_family_id),
                    format_func=lambda fid: fam_map[fid],
                    key="portal_fam_select",
                    label_visibility="collapsed",
                )
                if chosen_fam != st.session_state.active_family_id:
                    st.session_state.active_family_id = chosen_fam
                    st.session_state.pending_child_pin_id = None
                    st.rerun()
            else:
                st.markdown(
                    "<div style='text-align:right;margin-top:0.5rem;'><span class='lfa-pill lfa-pill-amber'>👆 Touchez pour charger l'île</span></div>",
                    unsafe_allow_html=True,
                )

        fam = next((f for f in families if f["id"] == st.session_state.active_family_id), None) or get_family(st.session_state.active_family_id)
        if preloaded_members is not None and preloaded_members and preloaded_members[0].get("family_id") == fam["id"]:
            members = preloaded_members
        else:
            members = get_students_in_family(fam["id"])

        # 儿童护照卡片网格 (每行最多3张)
        cols_per_row = min(3, max(2, len(members)))
        k_cols = st.columns(cols_per_row)
        stats_cache: dict[int, dict] = {}
        for idx, m in enumerate(members):
            ms = get_stats(m["id"])
            stats_cache[m["id"]] = ms
            tk = ms.get("theme", "nook")
            tm = get_theme_meta(tk)
            lvl = get_level_info(ms["xp"], lang, tk)
            tp = get_topic_progress(ms["student_id"])
            total_corr = sum(v["correct"] for v in tp.values())
            world_pct = min(100, round((total_corr / 60) * 100)) if ms["onboarded"] else 0
            need_pin = bool(ms.get("child_pin"))

            with k_cols[idx % cols_per_row]:
                with st.container(border=True):
                    badge_right = (
                        "<span class='lfa-pill lfa-pill-mint'>6e / 6. Klasse</span>"
                        if ms["onboarded"]
                        else "<span class='lfa-pill lfa-pill-amber'>✨ Nouveau / Neu</span>"
                    )
                    st.markdown(
                        f"""
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;">
                            <span class="lfa-pill lfa-pill-sky">🪪 ID: 6E-{ms['student_id']:02d}</span>
                            {badge_right}
                        </div>
                        <div style="display:flex;align-items:center;gap:12px;margin-bottom:0.75rem;">
                            <div style="width:58px;height:58px;border-radius:50%;background:#FDF4EA;border:2px solid #E5D9C8;display:flex;align-items:center;justify-content:center;font-size:2rem;position:relative;">
                                {ms['avatar']}
                            </div>
                            <div>
                                <div style="font-size:1.25rem;font-weight:800;color:#1E293B;line-height:1.2;">{ms['username']}</div>
                                <div style="font-size:0.86rem;font-weight:700;color:#135D3E;">{lvl['icon']} {lvl['title']} · Niv. {lvl['level']}</div>
                            </div>
                        </div>
                        <div style="background:#FAF3EB;border-radius:14px;padding:0.65rem 0.85rem;margin-bottom:0.7rem;">
                            <div style="display:flex;justify-content:space-between;font-size:0.84rem;font-weight:700;color:#1E293B;margin-bottom:4px;">
                                <span>{tm['icon']} {tm[lang].split('(')[0].strip()}</span>
                                <span>{world_pct}%</span>
                            </div>
                            <div style="background:#E5D9C8;height:8px;border-radius:999px;overflow:hidden;">
                                <div style="width:{max(6, world_pct)}%;height:100%;background:linear-gradient(90deg,#135D3E,#52B788);border-radius:999px;"></div>
                            </div>
                        </div>
                        <div style="display:flex;justify-content:space-between;align-items:center;font-size:0.88rem;font-weight:700;color:#475569;margin-bottom:0.55rem;">
                            <span>⚡ {ms['xp']} XP &nbsp; {tm['currency_icon']} {ms['coins']}</span>
                            <span style="color:#135D3E;">{'● En ligne' if ms['onboarded'] else '● Prêt'}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    pin_lock = " 🔒" if need_pin else ""
                    btn_lbl = (
                        f"▶ Jouer / Loslegen{pin_lock}"
                        if ms["onboarded"]
                        else f"✨ Créer mon héros / Starten{pin_lock}"
                    )
                    if st.button(btn_lbl, key=f"login_kid_{ms['student_id']}", type="primary", use_container_width=True):
                        if not need_pin:
                            st.session_state.active_student_id = ms["student_id"]
                            st.session_state.auth_role = "student"
                            st.session_state.combo = 0
                            st.session_state.pending_child_pin_id = None
                            st.rerun()
                        else:
                            st.session_state.pending_child_pin_id = ms["student_id"]

                    if st.session_state.get("pending_child_pin_id") == ms["student_id"]:
                        c_pin = st.text_input("Code secret", type="password", max_chars=8, key=f"c_pin_in_{ms['student_id']}")
                        if st.button("🔓 Valider", key=f"c_pin_ok_{ms['student_id']}", use_container_width=True):
                            if c_pin == ms["child_pin"]:
                                st.session_state.active_student_id = ms["student_id"]
                                st.session_state.auth_role = "student"
                                st.session_state.combo = 0
                                st.session_state.pending_child_pin_id = None
                                st.rerun()
                            else:
                                st.error("❌ Code incorrect")

        st.write("")

        # 底部 2:1 卡片：左侧 Espace Parents + 右侧 + Nouveau Passeport 提示卡
        bot_l, bot_r = st.columns([2, 1])
        with bot_l:
            sample_stats = stats_cache.get(members[0]["id"]) or get_stats(members[0]["id"])
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                        <div>
                            <div style="font-size:1.15rem;font-weight:800;color:#1E293B;">🛡️ Espace Parents <span style="font-size:0.88rem;color:#64748B;font-weight:500;">/ Eltern-Bereich</span></div>
                            <div style="font-size:0.84rem;color:#64748B;">Suivi bienveillant du rythme d'apprentissage et gestion des enfants ({fam['family_name']}).</div>
                        </div>
                        <span class="lfa-pill lfa-pill-amber">🔒 Code PIN</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                sm1, sm2, sm3 = st.columns(3)
                sm1.metric("👶 Enfants", len(members))
                sm2.metric("🆘 SOS ouverts", sample_stats["open_sos"])
                sm3.metric("🎯 Missions actives", sample_stats["active_missions"])

                if fam["parent_pin"] == "0000":
                    st.caption("💡 " + ("Code PIN par défaut : **`0000`**" if is_fr else "Standard-PIN: **`0000`**"))
                with st.form("portal_parent_login"):
                    pc1, pc2 = st.columns([2, 1.3])
                    p_pin = pc1.text_input("Code PIN Parent", type="password", max_chars=8, placeholder="0000", label_visibility="collapsed")
                    sub_p = pc2.form_submit_button("🔑 Ouvrir la Console Parent", type="primary", use_container_width=True)
                if sub_p:
                    if p_pin == fam["parent_pin"]:
                        st.session_state.auth_role = "parent"
                        st.session_state.parent_unlocked = True
                        st.rerun()
                    else:
                        st.error("❌ Code PIN incorrect / Falscher PIN.")

        with bot_r:
            with st.container(border=True):
                st.markdown(
                    """
                    <div style="text-align:center;padding:0.8rem 0.4rem;">
                        <div style="width:52px;height:52px;border-radius:50%;background:#D1FAE5;color:#065F46;display:inline-flex;align-items:center;justify-content:center;font-size:1.5rem;margin-bottom:0.5rem;">👤+</div>
                        <div style="font-size:1.1rem;font-weight:800;color:#1E293B;">+ Nouveau Passeport</div>
                        <div style="font-size:0.82rem;color:#135D3E;font-weight:700;margin-bottom:0.4rem;">Neues Profil anlegen</div>
                        <div style="font-size:0.82rem;color:#64748B;">Ajoutez un frère, une sœur dans l'Espace Parent ou créez une nouvelle famille dans l'onglet ci-dessus.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # ==========================================
    # Tab 2: 家长创建新家庭向导
    # ==========================================
    with tab_create:
        st.subheader("🏡 " + ("Créer un nouveau foyer familial" if is_fr else "Neue Familie einrichten"))
        st.caption(
            "Le parent crée la famille et ajoute les enfants. Chaque enfant choisira ensuite son propre personnage et thème lors de sa 1re connexion !"
            if is_fr
            else "Eltern erstellen die Familie und fügen Kinder hinzu. Jedes Kind wählt beim ersten Login seinen Helden und seine Welt!"
        )

        num_kids = st.number_input(
            "Combien d'enfants ajouter maintenant ? / Wie viele Kinder?",
            min_value=1,
            max_value=4,
            value=1,
            step=1,
            key="new_fam_num_kids",
        )

        with st.form("create_family_portal_form"):
            fc1, fc2, fc3 = st.columns(3)
            f_name = fc1.text_input("Nom de la famille / Familienname", placeholder="ex: Famille Dupont")
            i_name = fc2.text_input("Nom du monde familial / Weltname", placeholder="ex: Archipel Soleil")
            f_pin = fc3.text_input("Code PIN Parent (4–8 chiffres)", value="0000", max_chars=8)

            st.markdown("#### 👶 " + ("Enfants de la famille" if is_fr else "Kinder der Familie"))
            kids_inputs = []
            for idx in range(int(num_kids)):
                kc1, kc2 = st.columns([2, 1])
                kn = kc1.text_input(f"Prénom de l'enfant #{idx + 1}", placeholder="ex: Joia / Léo", key=f"nf_kid_name_{idx}")
                ka = kc2.selectbox(f"Avatar #{idx + 1}", options=AVATARS, index=idx % len(AVATARS), key=f"nf_kid_av_{idx}")
                kids_inputs.append((kn, ka))

            create_btn = st.form_submit_button("✨ Créer la famille / Familie erstellen", type="primary", use_container_width=True)

        if create_btn:
            valid_kids = [(n.strip(), a) for n, a in kids_inputs if n.strip()]
            if not f_name.strip() or not valid_kids:
                st.warning("Merci d'indiquer le nom de famille et au moins un prénom d'enfant !" if is_fr else "Bitte Familiennamen und mindestens einen Kindernamen eingeben!")
            else:
                new_fid, first_sid = create_family_with_children(f_name, i_name, f_pin, valid_kids)
                st.session_state.active_family_id = new_fid
                st.session_state.active_student_id = first_sid
                st.session_state.pending_child_pin_id = None
                st.balloons()
                st.success(
                    f"🎉 Famille **{f_name}** créée avec {len(valid_kids)} enfant(s) ! Retournez sur l'onglet **Passeports & Connexion** pour démarrer."
                    if is_fr
                    else f"🎉 Familie **{f_name}** erstellt!"
                )

    st.markdown(
        """
        <div class="lfa-footer">
            <span>🟢 <strong>L'Île Mathématique</strong> · iParcours 6e (2025)</span>
            <span>Programme FR / DE · Tablettes & iPad optimisés · Sauvegardé localement</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_onboarding_wizard(student_id: int):
    lang = st.session_state.get("lang", "FR")
    is_fr = lang == "FR"
    stats = get_stats(student_id)

    if st.button("← " + ("Changer de compte / Zurück" if is_fr else "Zurück zum Login")):
        st.session_state.auth_role = None
        st.rerun()

    st.markdown(
        f"""
        <div class="lfa-hero">
            <span class="lfa-pill lfa-pill-mint">✨ PREMIÈRE AVENTURE</span>
            <h2>{'Bienvenue dans ton aventure, ' if is_fr else 'Willkommen im Abenteuer, '}{stats['username']} !</h2>
            <p>{'Crée ton personnage et choisis ton univers de maths (tu pourras le changer plus tard dans Paramètres).' if is_fr else 'Erstelle deinen Charakter und wähle deine Mathe-Welt!'}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "onb_avatar" not in st.session_state:
        st.session_state.onb_avatar = stats["avatar"]
    if "onb_theme" not in st.session_state:
        st.session_state.onb_theme = stats["theme"]

    with st.container(border=True):
        st.subheader("1️⃣ " + ("Crée ton personnage" if is_fr else "Erstelle deinen Charakter"))
        c_name, c_pin = st.columns([2, 1])
        chosen_name = c_name.text_input("Ton pseudo de héros / Dein Name", value=stats["username"], max_chars=24)
        chosen_pin = c_pin.text_input(
            "Code secret personnel (optionnel)" if is_fr else "Geheimcode (optional)",
            type="password",
            max_chars=8,
            placeholder="Laisser vide = 1 clic" if is_fr else "Leer = 1-Klick-Login",
        )

        st.caption("Choisis ton animal compagnon / Wähle deinen Avatar :")
        av_cols = st.columns(len(AVATARS))
        for idx, av in enumerate(AVATARS):
            is_sel = st.session_state.onb_avatar == av
            with av_cols[idx]:
                if st.button(av, key=f"onb_av_{av}", type="primary" if is_sel else "secondary", use_container_width=True):
                    st.session_state.onb_avatar = av
                    st.rerun()

    st.subheader("2️⃣ " + ("Choisis ton monde d'aventure" if is_fr else "Wähle deine Abenteuerwelt"))
    t_cols = st.columns(5)
    for idx, (tk, tm) in enumerate(THEMES.items()):
        is_sel = st.session_state.onb_theme == tk
        with t_cols[idx]:
            with st.container(border=True):
                st.markdown(f"## {tm['icon']}")
                st.markdown(f"**{tm[lang]}**")
                st.caption(tm[f"desc_{lang}"])
                st.caption(f"{tm['currency_icon']} {tm['currency_FR'] if is_fr else tm['currency_DE']}")
                if st.button(
                    ("✅ Choisi" if is_fr else "✅ Gewählt") if is_sel else ("Choisir" if is_fr else "Wählen"),
                    key=f"onb_th_{tk}",
                    type="primary" if is_sel else "secondary",
                    use_container_width=True,
                ):
                    st.session_state.onb_theme = tk
                    st.rerun()

    st.write("")
    sel_tm = get_theme_meta(st.session_state.onb_theme)
    if st.button(
        f"🚀 {'C\'est parti ! Entrer dans' if is_fr else 'Los geht\'s!'} {sel_tm['icon']} {sel_tm[lang]}",
        type="primary",
        use_container_width=True,
    ):
        complete_student_onboarding(
            student_id=student_id,
            username=chosen_name,
            avatar=st.session_state.onb_avatar,
            theme_key=st.session_state.onb_theme,
            child_pin=chosen_pin,
        )
        st.session_state.pop("onb_avatar", None)
        st.session_state.pop("onb_theme", None)
        st.balloons()
        st.rerun()

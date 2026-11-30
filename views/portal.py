from __future__ import annotations
import streamlit as st
from db import (
    get_families,
    get_family,
    get_students_in_family,
    get_stats,
    create_family_with_children,
    complete_student_onboarding,
)
from gamification import AVATARS, get_level_info
from themes import THEMES, get_theme_meta


def render_login_portal():
    lang = st.session_state.get("lang", "FR")
    is_fr = lang == "FR"

    families = get_families()
    fam_ids = [f["id"] for f in families]
    if "active_family_id" not in st.session_state or st.session_state.active_family_id not in fam_ids:
        st.session_state.active_family_id = fam_ids[0]

    # 顶部欢迎横幅 + 语言切换
    top_l, top_r = st.columns([4, 1])
    with top_r:
        st.session_state.lang = st.radio(
            "Langue / Sprache",
            options=["FR", "DE"],
            horizontal=True,
            index=0 if lang == "FR" else 1,
            key="portal_lang",
        )
        lang = st.session_state.lang
        is_fr = lang == "FR"

    with top_l:
        st.markdown(
            f"""
            <div class="lfa-hero">
                <h2>🏡 {'Portail Familial · LFA Math Universe' if is_fr else 'Familien-Portal · LFA Math Universe'}</h2>
                <p>{'Choisis ton profil pour entrer dans ton monde d\'aventure, ou crée un nouveau foyer familial.' if is_fr else 'Wähle dein Profil für deine Abenteuerwelt oder erstelle eine neue Familie.'}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    tab_login, tab_create = st.tabs(
        [
            "🔑 " + ("Connexion Famille & Enfants" if is_fr else "Familien- & Kinder-Login"),
            "✨ " + ("Créer une nouvelle Famille (Parents)" if is_fr else "Neue Familie erstellen (Eltern)"),
        ]
    )

    # ==========================================
    # Tab 1: 家庭登录大厅
    # ==========================================
    with tab_login:
        fam_map = {f["id"]: f"🏡 {f['family_name']} — 🏝️ {f['island_name']}" for f in families}
        chosen_fam = st.selectbox(
            "Sélectionner la famille / Familie wählen",
            options=fam_ids,
            index=fam_ids.index(st.session_state.active_family_id),
            format_func=lambda fid: fam_map[fid],
            key="portal_fam_select",
        )
        if chosen_fam != st.session_state.active_family_id:
            st.session_state.active_family_id = chosen_fam
            st.session_state.pending_child_pin_id = None
            st.rerun()

        fam = get_family(st.session_state.active_family_id)
        members = get_students_in_family(fam["id"])

        col_kids, col_parent = st.columns([2, 1])

        # 左侧：儿童登录卡片区
        with col_kids:
            st.subheader("🎒 " + ("Qui joue aujourd'hui ? (Connexion Enfant)" if is_fr else "Wer spielt heute? (Kinder-Login)"))
            k_cols = st.columns(2)
            for idx, m in enumerate(members):
                ms = get_stats(m["id"])
                tk = ms.get("theme", "nook")
                tm = get_theme_meta(tk)
                lvl = get_level_info(ms["xp"], lang, tk)
                need_pin = bool(ms.get("child_pin"))

                with k_cols[idx % 2]:
                    with st.container(border=True):
                        st.markdown(f"## {ms['avatar']} {ms['username']}")
                        if not ms["onboarded"]:
                            st.info("✨ " + ("Première connexion : choisis ton héros & ton thème !" if is_fr else "Erster Login: Held & Thema wählen!"))
                        else:
                            st.caption(f"{tm['icon']} {tm[lang]} · {lvl['icon']} Lv.{lvl['level']}")
                            st.caption(f"⚡ {ms['xp']} XP · {tm['currency_icon']} {ms['coins']}")

                        pin_lock_txt = " 🔒" if need_pin else ""
                        btn_lbl = (
                            f"🚀 Jouer{pin_lock_txt}" if is_fr else f"🚀 Spielen{pin_lock_txt}"
                        ) if ms["onboarded"] else (
                            f"✨ Démarrer{pin_lock_txt}" if is_fr else f"✨ Starten{pin_lock_txt}"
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

                        # 若该孩子设置了个人 PIN 码，则弹出验证框
                        if st.session_state.get("pending_child_pin_id") == ms["student_id"]:
                            c_pin = st.text_input("Code secret / Geheimcode", type="password", max_chars=8, key=f"c_pin_in_{ms['student_id']}")
                            if st.button("🔓 Valider", key=f"c_pin_ok_{ms['student_id']}", use_container_width=True):
                                if c_pin == ms["child_pin"]:
                                    st.session_state.active_student_id = ms["student_id"]
                                    st.session_state.auth_role = "student"
                                    st.session_state.combo = 0
                                    st.session_state.pending_child_pin_id = None
                                    st.rerun()
                                else:
                                    st.error("❌ Code incorrect")

        # 右侧：家长入口
        with col_parent:
            with st.container(border=True):
                st.subheader("👨‍👩‍👧 " + ("Espace Parent" if is_fr else "Eltern-Login"))
                st.caption(
                    "Ajouter des enfants, suivre les progrès, répondre aux SOS et créer des missions."
                    if is_fr
                    else "Kinder hinzufügen, Fortschritt prüfen, SOS beantworten & Missionen erstellen."
                )
                if fam["parent_pin"] == "0000":
                    st.info("💡 " + ("Code PIN par défaut : **`0000`**" if is_fr else "Standard-PIN: **`0000`**"))
                with st.form("portal_parent_login"):
                    p_pin = st.text_input("Code PIN Parent", type="password", max_chars=8, placeholder="0000")
                    sub_p = st.form_submit_button("🔓 Connexion Parent" if is_fr else "🔓 Eltern-Login", type="primary", use_container_width=True)
                if sub_p:
                    if p_pin == fam["parent_pin"]:
                        st.session_state.auth_role = "parent"
                        st.session_state.parent_unlocked = True
                        st.rerun()
                    else:
                        st.error("❌ Code PIN incorrect / Falscher PIN.")

    # ==========================================
    # Tab 2: 家长创建新家庭（Google Family 风格向导）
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
                kn = kc1.text_input(f"Prénom de l'enfant #{idx + 1}", placeholder=f"ex: Joia / Léo", key=f"nf_kid_name_{idx}")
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
                    f"🎉 Famille **{f_name}** créée avec {len(valid_kids)} enfant(s) ! Retournez sur l'onglet **Connexion** pour qu'un enfant démarre son aventure."
                    if is_fr
                    else f"🎉 Familie **{f_name}** erstellt! Im Tab **Login** kann das Kind jetzt starten."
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
            <h2>✨ {'Bienvenue dans ton aventure, ' if is_fr else 'Willkommen im Abenteuer, '}{stats['username']} !</h2>
            <p>{'C\'est ta première connexion : crée ton personnage et choisis ton univers de maths !' if is_fr else 'Dein erster Login: Erstelle deinen Charakter und wähle deine Mathe-Welt!'}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "onb_avatar" not in st.session_state:
        st.session_state.onb_avatar = stats["avatar"]
    if "onb_theme" not in st.session_state:
        st.session_state.onb_theme = stats["theme"]

    # 1. 定制人物名称与头像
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

    st.divider()

    # 2. 选择最喜欢的 5 大养成主题
    st.subheader("2️⃣ " + ("Choisis ton monde d'aventure (tu pourras changer plus tard)" if is_fr else "Wähle deine Abenteuerwelt"))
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

    st.divider()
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

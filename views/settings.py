import streamlit as st
from db import get_stats, update_profile, set_student_theme, update_student_pin
from gamification import AVATARS, get_level_info
from themes import THEMES, get_theme_meta

sid = st.session_state.get("active_student_id", 1)
lang = st.session_state.lang
is_fr = lang == "FR"
stats = get_stats(sid)
theme_key = stats.get("theme", "nook")
t_meta = get_theme_meta(theme_key)
lvl = get_level_info(stats["xp"], lang, theme_key)

st.header("⚙️ " + ("Paramètres de mon compte" if is_fr else "Meine Kontoeinstellungen"))
st.caption(
    f"{stats['avatar']} **{stats['username']}** · 🏡 {stats['family_name']} · {lvl['icon']} Niv. {lvl['level']} ({lvl['title']})"
)

# ==========================================
# 1. 个人资料设置 (昵称 & 头像)
# ==========================================
with st.container(border=True):
    st.subheader("👤 " + ("Mon profil & Mon avatar" if is_fr else "Mein Profil & Avatar"))
    with st.form("student_profile_settings"):
        col_n, col_a = st.columns([2, 1])
        new_name = col_n.text_input("Mon pseudo / Mein Name", value=stats["username"], max_chars=24)
        cur_idx = AVATARS.index(stats["avatar"]) if stats["avatar"] in AVATARS else 0
        new_av = col_a.selectbox("Avatar", options=AVATARS, index=cur_idx)
        if st.form_submit_button("💾 " + ("Enregistrer le profil" if is_fr else "Profil speichern"), type="primary"):
            update_profile(new_name, new_av, student_id=sid)
            st.toast("✅ " + ("Profil mis à jour !" if is_fr else "Profil gespeichert!"))
            st.rerun()

# ==========================================
# 2. 冒险世界主题选择 (5 大养成主题)
# ==========================================
with st.container(border=True):
    st.subheader("🎨 " + ("Mon thème d'aventure (5 mondes)" if is_fr else "Meine Abenteuerwelt (5 Themen)"))
    st.caption(
        f"Choisis l'univers de ton espace enfant. Tes XP et ton solde de **{stats['coins']} {t_meta['currency_icon']}** restent conservés !"
        if is_fr
        else f"Wähle das Design deines Kinder-Bereichs. Deine XP und **{stats['coins']} {t_meta['currency_icon']}** bleiben erhalten!"
    )

    t_cols = st.columns(5)
    for idx, (tk, tm) in enumerate(THEMES.items()):
        is_active = tk == theme_key
        with t_cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {tm['icon']}")
                st.markdown(f"**{tm[lang]}**")
                st.caption(tm[f"desc_{lang}"])
                st.caption(f"{tm['currency_icon']} {tm['currency_FR'] if is_fr else tm['currency_DE']}")
                if st.button(
                    ("✅ Actif" if is_fr else "✅ Aktiv") if is_active else ("Choisir" if is_fr else "Wählen"),
                    key=f"settings_theme_{sid}_{tk}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                ):
                    if not is_active:
                        set_student_theme(sid, tk)
                        st.toast(f"{tm['icon']} {tm[lang]} !")
                        st.rerun()

# ==========================================
# 3. 账户安全与语言设置 (儿童登录 PIN & 语言)
# ==========================================
c_sec, c_lang = st.columns(2)

with c_sec:
    with st.container(border=True):
        st.subheader("🔒 " + ("Code secret de connexion" if is_fr else "Mein Login-Geheimcode"))
        st.caption(
            "Laisse vide pour te connecter en 1 clic sur l'iPad, ou définis un code secret personnel."
            if is_fr
            else "Leer lassen für 1-Klick-Login, oder einen persönlichen Geheimcode festlegen."
        )
        with st.form("student_pin_settings"):
            new_pin = st.text_input(
                "Code secret (optionnel) / Geheimcode",
                value=stats.get("child_pin", ""),
                type="password",
                max_chars=8,
                placeholder="Vide = connexion directe" if is_fr else "Leer = direkter Login",
            )
            if st.form_submit_button("🔐 " + ("Mettre à jour le code" if is_fr else "Code speichern"), use_container_width=True):
                update_student_pin(sid, new_pin)
                st.toast("✅ " + ("Code secret mis à jour !" if is_fr else "Code gespeichert!"))
                st.rerun()

with c_lang:
    with st.container(border=True):
        st.subheader("🌐 " + ("Langue de l'interface" if is_fr else "Sprache der App"))
        st.caption(
            "Choisis la langue par défaut pour ton espace (tu peux aussi la changer dans la barre latérale)."
            if is_fr
            else "Wähle die Standardsprache für deinen Bereich."
        )
        chosen_lang = st.radio(
            "Langue / Sprache",
            options=["FR", "DE"],
            horizontal=True,
            index=0 if lang == "FR" else 1,
            key="settings_lang_radio",
        )
        if chosen_lang != st.session_state.lang:
            st.session_state.lang = chosen_lang
            st.rerun()

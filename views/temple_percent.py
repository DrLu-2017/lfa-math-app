"""Kingdom #2: Le Temple des Pourcentages / Der Prozent-Tempel."""

from __future__ import annotations

from fractions import Fraction
import html as _html
import streamlit as st

from db import get_parent_missions, get_skill_progress, get_stats, init_db
from themes import get_theme_meta


def _launch_sanctuary(subskill_id: str, label: str) -> None:
    """Route straight into targeted practice for one of the 3 Temple sanctuaries."""
    st.session_state.selected_topic = "d2_d3_probas_prop"
    st.session_state.selected_subskill = subskill_id
    st.session_state.selected_subskill_label = label
    st.session_state.practice_feedback = None
    st.session_state.practice_answered = False
    st.session_state.hint_step = 0
    for key in [k for k in list(st.session_state.keys()) if str(k).startswith("current_q_")]:
        del st.session_state[key]
    st.switch_page("views/practice.py")


def _render_temple_banner_svg(username: str, is_fr: bool) -> str:
    """Offline SVG hero illustration for Le Temple des Pourcentages."""
    title = "Le Temple des Pourcentages" if is_fr else "Der Prozent-Tempel"
    subtitle = (
        "Dompte la magie du nombre 100 et déchiffre les mystères des parts égales !"
        if is_fr
        else "Zähme die Magie der Zahl 100 und entschlüssle Prozente & Hunderterbrüche!"
    )
    badge = (
        "NOUVEAU MONDE DÉCOUVERT • NEU ENTDECKTE WELT"
        if is_fr
        else "NEU ENTDECKTE WELT • NOUVEAU MONDE"
    )
    safe_user = _html.escape(username or "Léo")
    gate_label = "ENTRÉE DU ROYAUME" if is_fr else "TEMPEL-EINGANG"
    return f"""
<div style="border-radius:1.75rem;overflow:hidden;border:1px solid #ffdcc5;
     box-shadow:0 12px 30px rgba(46,21,2,0.10);background:#1b4332;position:relative;margin-bottom:0.85rem;">
  <svg viewBox="0 0 960 230" width="100%" height="auto" style="display:block;" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#bfe7f5"/>
        <stop offset="55%" stop-color="#e9f6ec"/>
        <stop offset="100%" stop-color="#2d6a4f"/>
      </linearGradient>
      <linearGradient id="marbleGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#fff8f0"/>
        <stop offset="100%" stop-color="#f2dcc2"/>
      </linearGradient>
      <linearGradient id="goldGrad" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#ffd166"/>
        <stop offset="100%" stop-color="#d48806"/>
      </linearGradient>
      <linearGradient id="scrimGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="rgba(15,45,32,0.08)"/>
        <stop offset="50%" stop-color="rgba(15,45,32,0.35)"/>
        <stop offset="100%" stop-color="rgba(15,45,32,0.88)"/>
      </linearGradient>
    </defs>

    <!-- Sky + floating islands -->
    <rect width="960" height="230" fill="url(#skyGrad)"/>
    <circle cx="130" cy="48" r="26" fill="#fff3c4" opacity="0.85"/>
    <ellipse cx="105" cy="108" rx="52" ry="14" fill="#9bd6a8"/>
    <polygon points="75,112 135,112 108,144" fill="#8b5e34"/>
    <ellipse cx="855" cy="82" rx="58" ry="15" fill="#9bd6a8"/>
    <polygon points="822,86 888,86 858,122" fill="#8b5e34"/>
    <ellipse cx="265" cy="46" rx="44" ry="14" fill="#ffffff" opacity="0.72"/>
    <ellipse cx="705" cy="40" rx="54" ry="16" fill="#ffffff" opacity="0.7"/>

    <!-- Temple base & foliage -->
    <ellipse cx="480" cy="212" rx="340" ry="38" fill="#52b788"/>
    <rect x="295" y="168" width="370" height="26" rx="4" fill="#e6c8a2" stroke="#b07d4f" stroke-width="2"/>
    <rect x="320" y="154" width="320" height="16" rx="3" fill="#f3dcc0" stroke="#b07d4f" stroke-width="1.5"/>

    <!-- Pediment -->
    <polygon points="315,72 480,18 645,72" fill="url(#marbleGrad)" stroke="#c78d4e" stroke-width="2.5"/>
    <polygon points="348,66 480,28 612,66" fill="#ffe7c2" stroke="#d48806" stroke-width="1.5"/>
    <text x="480" y="56" text-anchor="middle" font-family="Quicksand,sans-serif" font-weight="800" font-size="22" fill="#865400">%</text>

    <!-- Pillars -->
    <g fill="url(#marbleGrad)" stroke="#c78d4e" stroke-width="1.5">
      <rect x="335" y="72" width="22" height="82" rx="3"/>
      <rect x="378" y="72" width="22" height="82" rx="3"/>
      <rect x="560" y="72" width="22" height="82" rx="3"/>
      <rect x="603" y="72" width="22" height="82" rx="3"/>
    </g>

    <!-- Central Portal Sign -->
    <rect x="422" y="78" width="116" height="46" rx="10" fill="url(#goldGrad)" stroke="#653e00" stroke-width="2"/>
    <text x="480" y="99" text-anchor="middle" font-family="Quicksand,sans-serif" font-weight="800" font-size="11" fill="#fff">{gate_label}</text>
    <text x="480" y="115" text-anchor="middle" font-family="Quicksand,sans-serif" font-weight="800" font-size="12" fill="#2a1700">100 = 100%</text>
    <path d="M452,154 L452,130 A28,28 0 0,1 508,130 L508,154 Z" fill="#1b4332" stroke="#d48806" stroke-width="2"/>

    <!-- Side % medallions + palms -->
    <circle cx="389" cy="112" r="14" fill="url(#goldGrad)" stroke="#fff" stroke-width="1.5"/>
    <text x="389" y="117" text-anchor="middle" font-family="Quicksand,sans-serif" font-weight="800" font-size="13" fill="#fff">%</text>
    <circle cx="571" cy="112" r="14" fill="url(#goldGrad)" stroke="#fff" stroke-width="1.5"/>
    <text x="571" y="117" text-anchor="middle" font-family="Quicksand,sans-serif" font-weight="800" font-size="13" fill="#fff">%</text>

    <path d="M235,190 Q248,135 268,108" stroke="#6f4e37" stroke-width="9" fill="none" stroke-linecap="round"/>
    <ellipse cx="250" cy="102" rx="28" ry="8" transform="rotate(-24 250 102)" fill="#40916c"/>
    <ellipse cx="282" cy="105" rx="28" ry="8" transform="rotate(20 282 105)" fill="#2d6a4f"/>
    <path d="M725,190 Q712,135 692,108" stroke="#6f4e37" stroke-width="9" fill="none" stroke-linecap="round"/>
    <ellipse cx="708" cy="102" rx="28" ry="8" transform="rotate(24 708 102)" fill="#40916c"/>
    <ellipse cx="678" cy="105" rx="28" ry="8" transform="rotate(-20 678 105)" fill="#2d6a4f"/>

    <!-- Scrim for clean foreground typography -->
    <rect width="960" height="230" fill="url(#scrimGrad)"/>
  </svg>
  <div style="position:absolute;left:1.5rem;right:1.5rem;bottom:1.15rem;color:#ffffff;">
    <div style="display:inline-block;background:rgba(15,82,56,0.92);border:1px solid #92f7c3;
         color:#b1f0ce;border-radius:999px;padding:0.2rem 0.75rem;font-size:0.72rem;
         font-weight:800;letter-spacing:0.04em;margin-bottom:0.4rem;">
      🏛️ {badge} • {safe_user}
    </div>
    <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:1.75rem;line-height:1.15;text-shadow:0 2px 8px rgba(0,0,0,0.45);">
      {title}
    </div>
    <div style="font-size:0.95rem;color:#ffeedd;font-weight:600;margin-top:0.2rem;text-shadow:0 1px 4px rgba(0,0,0,0.4);">
      {subtitle}
    </div>
  </div>
</div>
"""


def _render_grid_html(pct: int, is_fr: bool) -> str:
    """Render the interactive 10x10 Golden Stones (Hunderterfeld) grid + live equivalence bar."""
    cells = []
    for i in range(100):
        if i < pct:
            cells.append(
                '<div style="aspect-ratio:1/1;border-radius:4px;background:#0f5238;'
                'border:1px solid #2d6a4f;display:flex;align-items:center;justify-content:center;'
                'color:#b1f0ce;font-size:9px;font-weight:800;">✓</div>'
            )
        else:
            cells.append(
                '<div style="aspect-ratio:1/1;border-radius:4px;background:#fff1e9;'
                'border:1px solid #ffdcc5;"></div>'
            )

    frac = Fraction(pct, 100)
    frac_str = "1" if pct == 100 else ("0" if pct == 0 else f"{frac.numerator}/{frac.denominator}")
    stones_lbl = f"{pct} pierres" if is_fr else f"{pct} Steine"
    rule_title = "Règle d'or" if is_fr else "Goldene Regel"
    rule_text = (
        "« Pour cent » veut littéralement dire « pour chaque paquet de 100 » ! « Pro-zent » heißt « von Hundert »."
        if is_fr
        else "„Pro-zent“ heißt wörtlich „von Hundert“! 25 % bedeutet 25 von 100 Steinen."
    )

    return f"""
<div style="background:#ffffff;border-radius:1.4rem;border:1px solid #ffdcc5;padding:1.15rem;
     box-shadow:0 6px 18px rgba(71,41,18,0.06);">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.55rem;">
    <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:1.05rem;color:#2e1502;">
      ::: {"La Grille des 100 Pierres Dorées" if is_fr else "Das 100-Steine-Feld"}
    </div>
    <span style="font-size:0.75rem;font-weight:700;color:#865400;background:#fff1e9;
          padding:0.18rem 0.6rem;border-radius:999px;border:1px solid #ffdcc5;">
      Hunderterfeld
    </span>
  </div>
  <div style="display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:3px;
       max-width:290px;margin:0.6rem auto;padding:0.55rem;background:#fff8f5;
       border-radius:0.9rem;border:1px solid #ffdcc5;">
    {"".join(cells)}
  </div>
  <div style="display:flex;flex-wrap:wrap;gap:0.45rem;align-items:center;justify-content:center;
       background:#fff1e9;border:1px solid #ffdcc5;border-radius:0.85rem;padding:0.55rem 0.75rem;
       margin-top:0.65rem;font-family:Quicksand,sans-serif;font-weight:800;font-size:0.95rem;color:#2e1502;">
    <span style="background:#b1f0ce;color:#0f5238;padding:0.2rem 0.55rem;border-radius:0.45rem;">{stones_lbl}</span>
    <span>=</span>
    <span>{pct} / 100</span>
    <span>=</span>
    <span style="background:#0f5238;color:#ffffff;padding:0.2rem 0.6rem;border-radius:0.45rem;">{pct}%</span>
    <span>=</span>
    <span style="color:#006c48;font-size:1.05rem;">{frac_str}</span>
  </div>
  <div style="margin-top:0.7rem;background:#fff8f5;border:1px dashed #ffb95f;border-radius:0.85rem;
       padding:0.6rem 0.75rem;font-size:0.82rem;color:#653e00;line-height:1.4;">
    💡 <b>{rule_title} :</b> {rule_text}
  </div>
</div>
"""


def _stars_count(skill_row: dict | None) -> int:
    """Compute 0..3 stars earned for a sanctuary from skill_progress."""
    correct = int((skill_row or {}).get("correct", 0))
    if correct >= 5:
        return 3
    if correct >= 3:
        return 2
    if correct >= 1:
        return 1
    return 0


def _stars_badge(stars: int) -> str:
    return "★" * stars + "☆" * (3 - stars)


def _sanctuary_card_html(
    *,
    num: int,
    status_label: str,
    status_bg: str,
    status_fg: str,
    title: str,
    subtitle: str,
    stars: int,
    reward_text: str,
    unlocked: bool,
    benchmarks_html: str = "",
    border_color: str = "#ffdcc5",
    bg_color: str = "#ffffff",
) -> str:
    lock_icon = "🟢" if unlocked else "🔒"
    stars_str = _stars_badge(stars)
    return f"""
<div style="background:{bg_color};border:1.5px solid {border_color};border-radius:1.35rem;
     padding:1.05rem 1.2rem;margin-bottom:0.55rem;box-shadow:0 6px 16px rgba(71,41,18,0.05);">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:0.75rem;">
    <div>
      <div style="display:inline-block;background:{status_bg};color:{status_fg};border-radius:999px;
           padding:0.16rem 0.65rem;font-size:0.74rem;font-weight:800;margin-bottom:0.35rem;">
        {lock_icon} {status_label}
      </div>
      <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:1.12rem;color:#2e1502;">
        {title}
      </div>
      <div style="font-size:0.84rem;color:#6b4e38;margin-top:0.15rem;">
        {subtitle}
      </div>
    </div>
    <div style="text-align:right;white-space:nowrap;">
      <div style="font-size:1.05rem;color:#d48806;letter-spacing:2px;">{stars_str}</div>
      <div style="font-size:0.74rem;color:#865400;font-weight:700;">{stars} / 3 ⭐</div>
    </div>
  </div>
  {benchmarks_html}
  <div style="margin-top:0.6rem;font-size:0.82rem;font-weight:700;color:#653e00;">
    {reward_text}
  </div>
</div>
"""


def main() -> None:
    lang = st.session_state.get("lang", "FR")
    is_fr = lang == "FR"
    sid = int(st.session_state.get("active_student_id") or st.session_state.get("current_student_id") or 1)

    try:
        skill_prog = get_skill_progress(sid)
    except Exception:
        init_db()
        skill_prog = get_skill_progress(sid)

    stats = get_stats(sid)
    t_meta = get_theme_meta(stats.get("theme", "acnh"))
    username = stats.get("username", "Léo")

    atrium_stars = _stars_count(skill_prog.get("pct_atrium"))
    nef_stars = _stars_count(skill_prog.get("pct_nef"))
    sphinx_stars = _stars_count(skill_prog.get("pct_sphinx"))
    total_stars = atrium_stars + nef_stars + sphinx_stars
    explore_pct = int(round((total_stars / 9) * 100))

    # Allow parents/testing bypass or automatic unlock as stars accrue; keeps UX encouraging
    # while showing authentic progression status.
    nef_unlocked = atrium_stars >= 1
    sphinx_unlocked = (atrium_stars + nef_stars) >= 3

    # Top Breadcrumb & Temple Stats Strip
    top_l, top_r = st.columns([1.4, 2.6], gap="medium")
    with top_l:
        if st.button(
            "← " + ("Retour à la Carte / Zur Insel-Karte" if is_fr else "Zurück zur Karte"),
            key="temple_back_map",
            use_container_width=True,
        ):
            st.switch_page("views/skill_tree.py")
    with top_r:
        st.markdown(
            f"""
            <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;
                 gap:0.65rem;background:#ffffff;border:1px solid #ffdcc5;border-radius:1.1rem;
                 padding:0.6rem 1rem;">
              <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:0.95rem;color:#2e1502;">
                🏛️ {"ROYAUME #2 • LE TEMPLE DES POURCENTAGES" if is_fr else "REICH #2 • DER PROZENT-TEMPEL"}
              </div>
              <div style="display:flex;gap:0.85rem;font-size:0.82rem;font-weight:800;color:#0f5238;">
                <span>🧭 {explore_pct}% {"Exploré" if is_fr else "Erkundet"}</span>
                <span>⭐ {total_stars}/9 {"Étoiles" if is_fr else "Sterne"}</span>
                <span>🏛️ 3 {"Sanctuaires" if is_fr else "Heiligtümer"}</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div style="display:inline-block;background:#92f7c3;color:#005235;border-radius:999px;'
        'padding:0.2rem 0.75rem;font-size:0.78rem;font-weight:800;margin:0.35rem 0 0.65rem 0;">'
        + ("🟢 6e • HarmoS 8H / LP21 • Royaume des Pourcentages Débloqué !" if is_fr else "🟢 6. Klasse • LP21 / HarmoS • Prozent-Tempel freigeschaltet!")
        + "</div>",
        unsafe_allow_html=True,
    )

    # Hero Sky Temple SVG Banner
    st.markdown(_render_temple_banner_svg(username, is_fr), unsafe_allow_html=True)

    # Guardian Dialogue Card: Archimède le Héron-Sphinx
    g_col1, g_col2 = st.columns([4.2, 1.3], gap="medium")
    with g_col1:
        st.markdown(
            f"""
            <div style="background:#ffffff;border:1px solid #ffdcc5;border-radius:1.25rem;
                 padding:0.9rem 1.15rem;box-shadow:0 4px 12px rgba(71,41,18,0.05);">
              <div style="display:flex;align-items:center;gap:0.65rem;margin-bottom:0.4rem;">
                <span style="font-size:1.65rem;background:#fff1e9;border:1.5px solid #ffb95f;
                      border-radius:999px;padding:0.2rem 0.5rem;">🦢</span>
                <div>
                  <span style="font-family:Quicksand,sans-serif;font-weight:800;font-size:1.02rem;color:#2e1502;">
                    Archimède le Héron-Sphinx
                  </span>
                  <span style="font-size:0.8rem;color:#865400;font-weight:700;margin-left:0.4rem;">
                    ({"Gardien du Temple / Tempelhüter" if is_fr else "Tempelhüter / Gardien"})
                  </span>
                </div>
              </div>
              <div style="background:#fff8f5;border-left:4px solid #0f5238;border-radius:0.6rem;
                   padding:0.55rem 0.85rem;font-size:0.9rem;color:#2e1502;line-height:1.45;">
                « {"Bienvenue" if is_fr else "Willkommen"}, <b>{_html.escape(username)}</b> ! Ici, les nombres se métamorphosent en fractions sur 100 et révèlent les secrets ancestraux des soldes, des parts et des partages d'îles. »<br/>
                <span style="color:#653e00;font-style:italic;font-size:0.84rem;">
                  » Willkommen im Prozent-Tempel! Hier verwandeln sich Zahlen in magische Hunderterbrüche. Entdecke, wie 50% und 25% die Welt aufteilen! «
                </span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with g_col2:
        if st.button(
            "🔊 " + ("Astuce du Sage" if is_fr else "Tipp hören"),
            key="temple_sage_tip",
            use_container_width=True,
        ):
            st.toast(
                "🦢 « Astuce : Pour calculer 10%, divise par 10 ! Pour 50%, prends la moitié ! »"
                if is_fr
                else "🦢 „Tipp: Für 10 % durch 10 teilen! Für 50 % einfach die Hälfte nehmen!“"
            )
        if st.button(
            "🧪 " + ("Test Libre (%)" if is_fr else "Freies Training (%)"),
            key="temple_free_pct",
            use_container_width=True,
        ):
            _launch_sanctuary("pct_atrium", "L'Atrium des Moitiés & Quarts (50% & 25%)")

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

    # Main 2-column Temple Body: Left 3 Sanctuaries | Right 100-Stone Grid + Quests
    left_col, right_col = st.columns([1.22, 1.0], gap="large")

    with left_col:
        st.markdown(
            f"### 🏛️ {'Les 3 Sanctuaires de l\'Épreuve' if is_fr else 'Die 3 Tempel-Heiligtümer'}"
        )

        # Sanctuary 1: Atrium (50%, 25%, 75%)
        bench_html = """
        <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0.45rem;margin-top:0.65rem;">
          <div style="background:#fff1e9;border-radius:0.75rem;padding:0.45rem;text-align:center;">
            <div style="font-size:0.7rem;color:#865400;font-weight:700;">Moitié / Hälfte</div>
            <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:0.98rem;color:#2e1502;">½ = 50%</div>
          </div>
          <div style="background:#fff1e9;border-radius:0.75rem;padding:0.45rem;text-align:center;">
            <div style="font-size:0.7rem;color:#865400;font-weight:700;">Quart / Viertel</div>
            <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:0.98rem;color:#2e1502;">¼ = 25%</div>
          </div>
          <div style="background:#fff1e9;border-radius:0.75rem;padding:0.45rem;text-align:center;">
            <div style="font-size:0.7rem;color:#865400;font-weight:700;">3 Quarts / Drei Viertel</div>
            <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:0.98rem;color:#2e1502;">¾ = 75%</div>
          </div>
        </div>
        """
        st.markdown(
            _sanctuary_card_html(
                num=1,
                status_label="Sanctuaire 1 • Prêt / Bereit" if is_fr else "Heiligtum 1 • Bereit",
                status_bg="#92f7c3",
                status_fg="#005235",
                title="L'Atrium des Moitiés & Quarts (50% & 25%)"
                if is_fr
                else "Das Atrium der Hälften & Viertel (50% & 25%)",
                subtitle="Reconnaissance visuelle et fractions repères"
                if is_fr
                else "Visuelle Erkennung & Orientierungsbrüche",
                stars=atrium_stars,
                reward_text=f"⚡ +120 XP   {t_meta['currency_icon']} +25 {t_meta['currency_' + lang]}",
                unlocked=True,
                benchmarks_html=bench_html,
                border_color="#2d6a4f",
            ),
            unsafe_allow_html=True,
        )
        if st.button(
            "🏛️ " + ("Entrer dans l'Atrium / Eintreten →" if is_fr else "Ins Atrium eintreten →"),
            key="enter_pct_atrium",
            type="primary",
            use_container_width=True,
        ):
            _launch_sanctuary(
                "pct_atrium",
                "L'Atrium des Moitiés & Quarts (50% & 25%)" if is_fr else "Atrium: 50%, 25%, 75%",
            )

        st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)

        # Sanctuary 2: Nef des Décimaux & Centièmes
        st.markdown(
            _sanctuary_card_html(
                num=2,
                status_label=(
                    "Sanctuaire 2 • Débloqué / Frei"
                    if nef_unlocked
                    else "Sanctuaire 2 • Recommandé : 1★ à l'Atrium"
                )
                if is_fr
                else (
                    "Heiligtum 2 • Frei"
                    if nef_unlocked
                    else "Heiligtum 2 • Empfohlen: 1★ im Atrium"
                ),
                status_bg="#92f7c3" if nef_unlocked else "#ffddb8",
                status_fg="#005235" if nef_unlocked else "#653e00",
                title="La Nef des Décimaux & Centièmes (10%, 20%, 1/100)"
                if is_fr
                else "Das Dezimal-Schiff (10%, 20%, 1/100)",
                subtitle="Convertir fractions décimales et centièmes (0,1 = 10%)"
                if is_fr
                else "Dezimalzahlen & Hunderterbrüche umwandeln (0,1 = 10%)",
                stars=nef_stars,
                reward_text=f"⚡ +160 XP   {t_meta['currency_icon']} +40 {t_meta['currency_' + lang]}",
                unlocked=nef_unlocked,
                border_color="#2d6a4f" if nef_unlocked else "#ffb95f",
                bg_color="#ffffff" if nef_unlocked else "#fff4eb",
            ),
            unsafe_allow_html=True,
        )
        if st.button(
            ("🚪 " + ("Entrer dans la Nef (Décimaux & %)" if is_fr else "Ins Dezimal-Schiff"))
            if nef_unlocked
            else ("🔓 " + ("Tester la Nef malgré tout" if is_fr else "Trotzdem testen")),
            key="enter_pct_nef",
            use_container_width=True,
        ):
            _launch_sanctuary(
                "pct_nef",
                "La Nef des Décimaux & Centièmes (10%, 20%)" if is_fr else "Das Dezimal-Schiff (10%, 20%)",
            )

        st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)

        # Sanctuary 3: Le Sphinx des Rabais & Soldes (Boss #2)
        st.markdown(
            _sanctuary_card_html(
                num=3,
                status_label=(
                    "BOSS DU ROYAUME #2 • Ouvert !"
                    if sphinx_unlocked
                    else "BOSS DU ROYAUME #2 • Recommandé : 3★ au Temple"
                )
                if is_fr
                else (
                    "KÖNIGREICH-BOSS #2 • Frei!"
                    if sphinx_unlocked
                    else "KÖNIGREICH-BOSS #2 • Empfohlen: 3★ im Tempel"
                ),
                status_bg="#ffd166" if sphinx_unlocked else "#ffddb8",
                status_fg="#653e00",
                title="Le Sommet du Colisée : Le Sphinx des Rabais & Soldes"
                if is_fr
                else "Der Rabatt-Sphinx im Kolosseum",
                subtitle="Calcul mental : 10% d'un prix en magasin, 20% ou 25% de remise"
                if is_fr
                else "Kopfrechnen: 10 % Rabatt im Laden, 20 % oder 25 % Preisnachlass",
                stars=sphinx_stars,
                reward_text="🏆 " + (
                    "Trophée Ultime : Sceau d'Or du Maître des Pourcentages"
                    if is_fr
                    else "Ultimative Trophäe: Goldenes Prozent-Siegel"
                ),
                unlocked=sphinx_unlocked,
                border_color="#d48806" if sphinx_unlocked else "#ffb95f",
                bg_color="#ffffff" if sphinx_unlocked else "#fff4eb",
            ),
            unsafe_allow_html=True,
        )
        if st.button(
            ("🦁 " + ("Affronter le Sphinx des Rabais" if is_fr else "Gegen den Rabatt-Sphinx"))
            if sphinx_unlocked
            else ("🦁 " + ("Défier le Sphinx en avant-première" if is_fr else "Sphinx vorab testen")),
            key="enter_pct_sphinx",
            use_container_width=True,
        ):
            _launch_sanctuary(
                "pct_sphinx",
                "Le Sphinx des Rabais & Soldes" if is_fr else "Der Rabatt-Sphinx",
            )

    with right_col:
        # Interactive 10x10 Golden Stones Manipulative
        if "temple_grid_pct" not in st.session_state:
            st.session_state.temple_grid_pct = 25
        if "temple_grid_slider" not in st.session_state:
            st.session_state.temple_grid_slider = int(st.session_state.temple_grid_pct)

        b_cols = st.columns(5, gap="small")
        for idx, preset in enumerate([10, 25, 50, 75, 100]):
            if b_cols[idx].button(
                f"{preset}%",
                key=f"temple_preset_{preset}",
                type="primary" if st.session_state.temple_grid_pct == preset else "secondary",
                use_container_width=True,
            ):
                st.session_state.temple_grid_pct = preset
                st.session_state.temple_grid_slider = preset
                st.rerun()

        chosen_pct = st.slider(
            "Ajuster les pierres dorées (%)" if is_fr else "Steine genau einstellen (%)",
            min_value=0,
            max_value=100,
            step=5,
            key="temple_grid_slider",
        )
        st.session_state.temple_grid_pct = int(chosen_pct)

        st.markdown(_render_grid_html(int(st.session_state.temple_grid_pct), is_fr), unsafe_allow_html=True)

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

        # Quêtes du Temple + Active Parent Mission
        missions = get_parent_missions(
            include_claimed=False,
            family_id=int(stats.get("family_id", 1)),
            student_id=sid,
        )
        parent_mission_block = ""
        if missions:
            m = missions[0]
            parent_mission_block = f"""
            <div style="background:#fff1e9;border:1px solid #ffb95f;border-radius:0.9rem;
                 padding:0.7rem 0.85rem;margin-top:0.55rem;">
              <div style="font-size:0.72rem;font-weight:800;color:#ba1a1a;letter-spacing:0.03em;">
                ❤️ {"DÉFI FAMILLE ACTIF" if is_fr else "AKTIVE FAMILIEN-AUFGABE"}
              </div>
              <div style="font-size:0.86rem;font-weight:700;color:#2e1502;margin-top:0.15rem;">
                « {_html.escape(m.get('title', ''))} » → 🎁 {_html.escape(m.get('reward_label', ''))}
              </div>
            </div>
            """
        else:
            parent_mission_block = f"""
            <div style="background:#fff1e9;border:1px solid #ffb95f;border-radius:0.9rem;
                 padding:0.7rem 0.85rem;margin-top:0.55rem;">
              <div style="font-size:0.72rem;font-weight:800;color:#ba1a1a;letter-spacing:0.03em;">
                ❤️ {"DÉFI FAMILLE SUGGÉRÉ" if is_fr else "FAMILIEN-TIPP"}
              </div>
              <div style="font-size:0.84rem;color:#2e1502;margin-top:0.15rem;">
                {"Valide l'Atrium avec au moins 2 étoiles pour montrer que 1/4 = 25% !" if is_fr else "Hol dir mindestens 2 Sterne im Atrium für 1/4 = 25 %!"}
              </div>
            </div>
            """

        st.markdown(
            f"""
            <div style="background:#ffffff;border:1px solid #ffdcc5;border-radius:1.4rem;
                 padding:1rem 1.15rem;box-shadow:0 6px 18px rgba(71,41,18,0.06);">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:1.05rem;color:#2e1502;">
                  🏆 {"Quêtes du Temple" if is_fr else "Tempel-Quests"}
                </div>
                <span style="font-size:0.75rem;color:#865400;font-weight:700;">Tempel-Quests</span>
              </div>
              <div style="background:#fff8f5;border:1px solid #ffdcc5;border-radius:0.85rem;padding:0.6rem 0.8rem;
                   display:flex;justify-content:space-between;align-items:center;margin-bottom:0.45rem;">
                <div>
                  <div style="font-weight:800;font-size:0.88rem;color:#2e1502;">💎 {"Maîtriser 50%, 25% et 75%" if is_fr else "50%, 25% & 75% meistern"}</div>
                  <div style="font-size:0.76rem;color:#6b4e38;">{min(atrium_stars, 3)} / 3 {"étoiles à l'Atrium" if is_fr else "Sterne im Atrium"}</div>
                </div>
                <span style="background:#ffddb8;color:#653e00;font-weight:800;font-size:0.78rem;
                      padding:0.2rem 0.55rem;border-radius:999px;">+50 {t_meta['currency_icon']}</span>
              </div>
              <div style="background:#fff8f5;border:1px solid #ffdcc5;border-radius:0.85rem;padding:0.6rem 0.8rem;
                   display:flex;justify-content:space-between;align-items:center;">
                <div>
                  <div style="font-weight:800;font-size:0.88rem;color:#2e1502;">⭐ {"Dompter les Rabais du Sphinx" if is_fr else "Rabatte des Sphinx lösen"}</div>
                  <div style="font-size:0.76rem;color:#6b4e38;">{min(sphinx_stars, 3)} / 3 {"étoiles au Colisée" if is_fr else "Sterne im Kolosseum"}</div>
                </div>
                <span style="background:#92f7c3;color:#005235;font-weight:800;font-size:0.78rem;
                      padding:0.2rem 0.55rem;border-radius:999px;">Badge Sphinx</span>
              </div>
              {parent_mission_block}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    # Bottom Codex (Formelbuch) + Quick Action Bar
    with st.expander("📖 Codex des Pourcentages / Formelbuch (50%, 25%, 10%, Rabais)", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        c1.info("**1/2 = 0,5 = 50%**\n\nMoitié / Hälfte (÷ 2)")
        c2.info("**1/4 = 0,25 = 25%**\n\nQuart / Viertel (÷ 4)")
        c3.info("**3/4 = 0,75 = 75%**\n\nTrois quarts / Drei Viertel (× 3 ÷ 4)")
        c4.info("**1/10 = 0,1 = 10%**\n\nDixième / Zehntel (÷ 10)")

    b1, b2, b3 = st.columns([1.1, 1.1, 2.4], gap="medium")
    with b1:
        if st.button(
            f"🎒 {'Sacoche' if is_fr else 'Beutel'} ({int(stats.get('coins', 0))} {t_meta['currency_icon']} • {int(stats.get('xp', 0))} ⭐)",
            key="temple_open_shop",
            use_container_width=True,
        ):
            st.switch_page("views/island.py")
    with b2:
        if st.button(
            "🌳 " + ("Arbre des Fractions" if is_fr else "Bruch-Kompetenzbaum"),
            key="temple_open_tree",
            use_container_width=True,
        ):
            st.switch_page("views/skill_tree.py")
    with b3:
        if st.button(
            "🚀 " + (
                "Lancer la Première Épreuve : L'Atrium (50% & 25%)"
                if is_fr
                else "Erste Prüfung starten: Das Atrium (50% & 25%)"
            ),
            key="temple_cta_atrium",
            type="primary",
            use_container_width=True,
        ):
            _launch_sanctuary(
                "pct_atrium",
                "L'Atrium des Moitiés & Quarts (50% & 25%)" if is_fr else "Atrium: 50%, 25%, 75%",
            )


main()

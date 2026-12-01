"""Sanctuary 1 Interactive Mini-Game: L'Épreuve de l'Atrium (50%, 25%, 75%)."""

from __future__ import annotations

from fractions import Fraction
import html as _html
import random
import streamlit as st
import streamlit.components.v1 as components

from db import (
    add_xp,
    get_skill_progress,
    get_stats,
    init_db,
    log_mistake,
    record_skill_attempt,
    record_topic_attempt,
    update_best_combo,
)
from themes import get_theme_meta


TOTAL_ROUNDS = 5


def _build_atrium_deck() -> list[dict]:
    """Build 5 structured interactive Atrium challenges combining Altar % + Treasure calculation."""
    r2_total = random.choice([20, 32, 40, 60, 80])
    r3_total = random.choice([16, 24, 40, 80, 120])
    r4_total = random.choice([24, 36, 48, 80, 100])
    r5_total = random.choice([60, 80, 120, 200])

    specs = [
        {
            "id": 1,
            "target_pct": 50,
            "grid_total": 10,
            "treasure_total": 40,
            "flame_fr": "Première Flamme Sacrée",
            "flame_de": "Erste Heilige Flamme",
        },
        {
            "id": 2,
            "target_pct": 25,
            "grid_total": 8,
            "treasure_total": r2_total,
            "flame_fr": "Flamme du Quart Doré",
            "flame_de": "Flamme des Goldenen Viertels",
        },
        {
            "id": 3,
            "target_pct": 75,
            "grid_total": 8,
            "treasure_total": r3_total,
            "flame_fr": "Flamme des Trois Quarts",
            "flame_de": "Flamme der Drei Viertel",
        },
        {
            "id": 4,
            "target_pct": 25,
            "grid_total": 12,
            "treasure_total": r4_total,
            "flame_fr": "Stèle des Douze Pierres",
            "flame_de": "Stele der Zwölf Steine",
        },
        {
            "id": 5,
            "target_pct": 75,
            "grid_total": 20,
            "treasure_total": r5_total,
            "flame_fr": "Brasier du Grand Atrium",
            "flame_de": "Leuchtfeuer des Großen Atriums",
        },
    ]

    deck: list[dict] = []
    for sp_item in specs:
        pct = sp_item["target_pct"]
        t_tot = sp_item["treasure_total"]
        correct_val = (t_tot * pct) // 100
        quarter_val = t_tot // 4
        half_val = t_tot // 2
        three_q_val = (t_tot * 3) // 4
        eighth_val = max(1, t_tot // 8)
        tenth_val = max(1, t_tot // 10)

        candidate_vals = [quarter_val, half_val, three_q_val, eighth_val, tenth_val, correct_val + quarter_val]
        options_set: list[int] = [correct_val]
        for cand in candidate_vals:
            if cand > 0 and cand not in options_set:
                options_set.append(cand)
            if len(options_set) == 4:
                break
        while len(options_set) < 4:
            cand = correct_val + len(options_set) * 2
            if cand not in options_set:
                options_set.append(cand)
        random.shuffle(options_set)

        deck.append(
            {
                **sp_item,
                "target_stones": (sp_item["grid_total"] * pct) // 100,
                "correct_treasure": correct_val,
                "options": options_set,
            }
        )
    return deck


def _init_atrium_session(force_reset: bool = False) -> None:
    if force_reset or "atrium_deck" not in st.session_state:
        st.session_state.atrium_deck = _build_atrium_deck()
        st.session_state.atrium_idx = 0
        st.session_state.atrium_active_stones = 0
        st.session_state.atrium_selected_opt = None
        st.session_state.atrium_hearts = 3
        st.session_state.atrium_combo = 0
        st.session_state.atrium_score = 0
        st.session_state.atrium_xp = 0
        st.session_state.atrium_coins = 0
        st.session_state.atrium_answered = False
        st.session_state.atrium_feedback = None
        st.session_state.atrium_show_hint = False
        st.session_state.atrium_show_pad = False
        st.session_state.atrium_finished = False


def _reset_round_inputs() -> None:
    st.session_state.atrium_active_stones = 0
    st.session_state.atrium_selected_opt = None
    st.session_state.atrium_answered = False
    st.session_state.atrium_feedback = None
    st.session_state.atrium_show_hint = False


def _trick_text(pct: int, is_fr: bool) -> str:
    if pct == 50:
        return "50% = la moitié = 1/2 du total (÷ 2) ! (Hälfte)" if is_fr else "50 % = die Hälfte = 1/2 vom Ganzen (: 2)!"
    if pct == 25:
        return "25% = un quart = 1/4 du total (÷ 4) ! (Viertel)" if is_fr else "25 % = ein Viertel = 1/4 vom Ganzen (: 4)!"
    return "75% = trois quarts = 3/4 du total (÷ 4 × 3) ! (Drei Viertel)" if is_fr else "75 % = drei Viertel = 3/4 vom Ganzen (: 4 · 3)!"


def _render_pad_component(is_fr: bool) -> None:
    """Lightweight offline Apple Pencil / Touch / Mouse canvas for scratchpad work."""
    clear_lbl = "Effacer l'ardoise" if is_fr else "Tafel löschen"
    tip_lbl = "Brouillon tactile (Apple Pencil / Doigt / Souris)" if is_fr else "Notizblock (Apple Pencil / Finger / Maus)"
    pad_html = f"""
    <div style="font-family:sans-serif;background:#fff8f5;border:1px solid #ffdcc5;border-radius:14px;padding:8px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <span style="font-size:12px;font-weight:700;color:#653e00;">✏️ {tip_lbl}</span>
        <div style="display:flex;gap:6px;">
          <button onclick="setCol('#0f5238')" style="background:#0f5238;color:#fff;border:none;border-radius:999px;padding:3px 9px;font-size:11px;cursor:pointer;">Vert</button>
          <button onclick="setCol('#2e1502')" style="background:#2e1502;color:#fff;border:none;border-radius:999px;padding:3px 9px;font-size:11px;cursor:pointer;">Encre</button>
          <button onclick="clearPad()" style="background:#ffdad6;color:#93000a;border:none;border-radius:999px;padding:3px 9px;font-size:11px;font-weight:700;cursor:pointer;">{clear_lbl}</button>
        </div>
      </div>
      <canvas id="pad" width="760" height="170" style="width:100%;height:170px;background:#ffffff;border:1px dashed #ffb95f;border-radius:10px;touch-action:none;cursor:crosshair;"></canvas>
    </div>
    <script>
      const c = document.getElementById('pad');
      const ctx = c.getContext('2d');
      let drawing = false;
      let strokeCol = '#0f5238';
      function setCol(col) {{ strokeCol = col; }}
      function clearPad() {{ ctx.clearRect(0, 0, c.width, c.height); }}
      function getPos(e) {{
        const rect = c.getBoundingClientRect();
        const scaleX = c.width / rect.width;
        const scaleY = c.height / rect.height;
        const pt = e.touches ? e.touches[0] : e;
        return {{ x: (pt.clientX - rect.left) * scaleX, y: (pt.clientY - rect.top) * scaleY }};
      }}
      function start(e) {{ drawing = true; const p = getPos(e); ctx.beginPath(); ctx.moveTo(p.x, p.y); e.preventDefault(); }}
      function move(e) {{
        if (!drawing) return;
        const p = getPos(e);
        ctx.strokeStyle = strokeCol;
        ctx.lineWidth = 3;
        ctx.lineCap = 'round';
        ctx.lineTo(p.x, p.y);
        ctx.stroke();
        e.preventDefault();
      }}
      function end() {{ drawing = false; }}
      c.addEventListener('pointerdown', start);
      c.addEventListener('pointermove', move);
      window.addEventListener('pointerup', end);
    </script>
    """
    components.html(pad_html, height=225)


def _render_compass_html(altar_pct: int, treasure_total: int, revealed: bool, is_fr: bool) -> str:
    """Render Le Compas des Équivalences horizontal progress ruler."""
    bar_w = max(0, min(100, altar_pct))
    q25 = f"{treasure_total // 4}" if revealed else "? "
    q50 = f"{treasure_total // 2}" if revealed else "? "
    q75 = f"{(treasure_total * 3) // 4}" if revealed else "? "
    unit = "clochettes" if is_fr else "Sternis"

    def _pill_style(mark_pct: int) -> str:
        if altar_pct == mark_pct:
            return "background:#92f7c3;color:#005235;border:1.5px solid #0f5238;border-radius:0.6rem;padding:0.2rem 0.55rem;"
        return "color:#6b4e38;"

    return f"""
    <div style="background:#ffffff;border:1px solid #ffdcc5;border-radius:1.25rem;padding:0.9rem 1.15rem;
         box-shadow:0 4px 12px rgba(71,41,18,0.05);">
      <div style="width:100%;height:26px;background:#fff1e9;border:1px solid #ffdcc5;border-radius:999px;overflow:hidden;position:relative;">
        <div style="width:{bar_w}%;height:100%;background:linear-gradient(90deg,#0f5238,#2d6a4f);
             border-radius:999px;display:flex;align-items:center;justify-content:flex-end;
             padding-right:0.65rem;color:#ffffff;font-size:0.78rem;font-weight:800;transition:width 0.25s;">
          {f"{altar_pct}%" if bar_w >= 14 else ""}
        </div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:0.35rem;margin-top:0.55rem;
           font-size:0.76rem;text-align:center;font-weight:700;">
        <div style="{_pill_style(0)}"><div>0%</div><div style="font-size:0.7rem;opacity:0.85;">0 / {treasure_total}</div></div>
        <div style="{_pill_style(25)}"><div>25% (1/4)</div><div style="font-size:0.7rem;opacity:0.85;">{q25} {unit}</div></div>
        <div style="{_pill_style(50)}"><div>50% (1/2)</div><div style="font-size:0.7rem;opacity:0.85;">{q50} {unit}</div></div>
        <div style="{_pill_style(75)}"><div>75% (3/4)</div><div style="font-size:0.7rem;opacity:0.85;">{q75} {unit}</div></div>
        <div style="{_pill_style(100)}"><div>100% (Total)</div><div style="font-size:0.7rem;opacity:0.85;">{treasure_total} {unit}</div></div>
      </div>
    </div>
    """


def main() -> None:
    try:
        get_skill_progress(1)
    except Exception:
        init_db()

    _init_atrium_session(force_reset=False)

    lang = st.session_state.get("lang", "FR")
    is_fr = lang == "FR"
    sid = int(st.session_state.get("active_student_id") or st.session_state.get("current_student_id") or 1)
    stats = get_stats(sid)
    t_meta = get_theme_meta(stats.get("theme", "acnh"))
    cur_icon = t_meta["currency_icon"]
    cur_label = t_meta["currency_" + lang]
    username = stats.get("username", "Léo")

    idx = int(st.session_state.atrium_idx)
    deck = st.session_state.atrium_deck
    hearts = int(st.session_state.atrium_hearts)
    combo = int(st.session_state.atrium_combo)

    # 1. Top HUD Bar
    hud_l, hud_c, hud_r = st.columns([1.25, 1.5, 2.25], gap="medium")
    with hud_l:
        if st.button(
            "← " + ("Retour au Temple / Zum Tempel" if is_fr else "Zurück zum Tempel"),
            key="atrium_back_temple",
            use_container_width=True,
        ):
            st.switch_page("views/temple_percent.py")
    with hud_c:
        display_round = min(idx + 1, TOTAL_ROUNDS)
        st.markdown(
            f"""
            <div style="background:#ffffff;border:1px solid #ffdcc5;border-radius:999px;
                 padding:0.45rem 0.9rem;text-align:center;font-family:Quicksand,sans-serif;
                 font-weight:800;font-size:0.9rem;color:#0f5238;">
              🏛️ {"Sanctuaire 1" if is_fr else "Heiligtum 1"} • {"Épreuve" if is_fr else "Prüfung"} {display_round} / {TOTAL_ROUNDS}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hud_r:
        hearts_str = "❤️" * hearts + "🤍" * (3 - hearts)
        st.markdown(
            f"""
            <div style="display:flex;flex-wrap:wrap;justify-content:flex-end;gap:0.45rem;">
              <span style="background:#ffddb8;color:#653e00;border-radius:999px;padding:0.35rem 0.75rem;
                    font-weight:800;font-size:0.82rem;">🔥 Combo x{combo}</span>
              <span style="background:#ffffff;border:1px solid #ffdcc5;border-radius:999px;padding:0.35rem 0.75rem;
                    font-weight:800;font-size:0.82rem;color:#ba1a1a;">{hearts_str} {hearts}/3</span>
              <span style="background:#92f7c3;color:#005235;border-radius:999px;padding:0.35rem 0.75rem;
                    font-weight:800;font-size:0.82rem;">✨ +{int(st.session_state.atrium_xp)} XP · {cur_icon} +{int(st.session_state.atrium_coins)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    # Victory / End-of-Run Celebration Screen
    if st.session_state.atrium_finished or idx >= TOTAL_ROUNDS:
        score = int(st.session_state.atrium_score)
        stars_earned = 3 if score >= 4 else (2 if score >= 3 else (1 if score >= 1 else 0))
        st.markdown(
            f"""
            <div style="background:linear-gradient(135deg,#fff8f5,#e8f8ee);border:2px solid #2d6a4f;
                 border-radius:1.75rem;padding:2rem 1.5rem;text-align:center;
                 box-shadow:0 12px 28px rgba(15,82,56,0.12);margin:0.75rem 0;">
              <div style="font-size:2.4rem;">{"🏆" if score >= 3 else "🕯️"}</div>
              <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:1.8rem;color:#0f5238;margin-top:0.3rem;">
                {"Épreuve de l'Atrium Terminée !" if is_fr else "Atrium-Prüfung abgeschlossen!"}
              </div>
              <div style="font-size:1.05rem;color:#2e1502;font-weight:700;margin-top:0.35rem;">
                {_html.escape(username)} : <b>{score} / {TOTAL_ROUNDS}</b> {"offrandes réussies" if is_fr else "Opfergaben gelöst"} · {"★" * stars_earned}{"☆" * (3 - stars_earned)}
              </div>
              <div style="display:flex;justify-content:center;gap:0.85rem;flex-wrap:wrap;margin-top:1rem;">
                <span style="background:#92f7c3;color:#005235;border-radius:999px;padding:0.4rem 1rem;font-weight:800;">✨ +{int(st.session_state.atrium_xp)} XP</span>
                <span style="background:#ffddb8;color:#653e00;border-radius:999px;padding:0.4rem 1rem;font-weight:800;">{cur_icon} +{int(st.session_state.atrium_coins)} {cur_label}</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        v1, v2, v3 = st.columns(3, gap="medium")
        if v1.button("🔄 " + ("Rejouer l'Atrium" if is_fr else "Atrium wiederholen"), use_container_width=True):
            _init_atrium_session(force_reset=True)
            st.rerun()
        if v2.button("🏛️ " + ("Retour au Temple" if is_fr else "Zurück zum Tempel"), use_container_width=True):
            st.switch_page("views/temple_percent.py")
        if v3.button(
            "🚪 " + ("Sanctuaire 2 : La Nef (%)" if is_fr else "Heiligtum 2: Dezimal-Schiff"),
            type="primary",
            use_container_width=True,
        ):
            st.session_state.selected_topic = "n5_fractions_ops"
            st.session_state.selected_subskill = "pct_nef"
            st.session_state.selected_subskill_label = "La Nef des Décimaux & Centièmes"
            st.session_state.practice_feedback = None
            st.session_state.practice_answered = False
            st.switch_page("views/practice.py")
        return

    challenge = deck[idx]
    target_pct = int(challenge["target_pct"])
    grid_total = int(challenge["grid_total"])
    treasure_total = int(challenge["treasure_total"])
    target_stones = int(challenge["target_stones"])
    active = max(0, min(grid_total, int(st.session_state.atrium_active_stones)))
    altar_pct = int(round((active / grid_total) * 100)) if grid_total else 0
    frac = Fraction(active, grid_total)
    frac_str = "1" if active == grid_total else ("0" if active == 0 else f"{frac.numerator}/{frac.denominator}")

    # 2. Archimède Dialogue Card
    d_l, d_r = st.columns([4.4, 1.2], gap="medium")
    with d_l:
        st.markdown(
            f"""
            <div style="background:#ffffff;border:1px solid #ffdcc5;border-radius:1.3rem;padding:0.95rem 1.2rem;
                 box-shadow:0 4px 12px rgba(71,41,18,0.05);">
              <div style="display:flex;align-items:center;gap:0.65rem;margin-bottom:0.4rem;">
                <span style="font-size:1.55rem;background:#fff1e9;border:1.5px solid #ffb95f;border-radius:999px;padding:0.2rem 0.5rem;">🦢</span>
                <div>
                  <span style="font-family:Quicksand,sans-serif;font-weight:800;font-size:1rem;color:#2e1502;">Archimède le Héron-Sphinx</span>
                  <span style="font-size:0.78rem;color:#865400;margin-left:0.35rem;font-weight:700;">Archimedes der Weise</span>
                </div>
              </div>
              <div style="background:#fff8f5;border-left:4px solid #0f5238;border-radius:0.6rem;padding:0.55rem 0.85rem;font-size:0.92rem;color:#2e1502;">
                « {"Trouve l'offrande équivalente ! Allume exactement" if is_fr else "Finde das passende Opfer! Erleuchte genau"}
                <span style="background:#92f7c3;color:#005235;font-weight:800;padding:0.05rem 0.45rem;border-radius:6px;">{target_pct}% de l'Autel d'Émeraude</span>
                {"puis choisis la bonne quantité de trésor." if is_fr else "und wähle dann die richtige Menge aus."} »
              </div>
              <div style="display:inline-block;margin-top:0.5rem;background:#ffddb8;color:#653e00;border-radius:999px;
                   padding:0.2rem 0.7rem;font-size:0.78rem;font-weight:800;">
                💡 {"Astuce" if is_fr else "Tipp"} : {_trick_text(target_pct, is_fr)}
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with d_r:
        if st.button("🔊 " + ("Écouter (FR & DE)" if is_fr else "Anhören (FR & DE)"), key="atrium_audio", use_container_width=True):
            st.toast(
                f"🦢 « Allume {target_pct}% de l'autel ({target_stones}/{grid_total} pierres), puis calcule {target_pct}% de {treasure_total} ! »"
                if is_fr
                else f"🦢 „Erleuchte {target_pct}% des Altars ({target_stones}/{grid_total}), dann berechne {target_pct}% von {treasure_total}!“"
            )

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

    # 3. Main Dual Panel: Left = L'Autel d'Émeraude | Right = Calcul du Trésor
    col_altar, col_calc = st.columns([1.1, 1.0], gap="large")

    with col_altar:
        with st.container(border=True):
            a_h1, a_h2 = st.columns([2.2, 1.0])
            a_h1.markdown(
                f"**🟢 {'L\'Autel d\'Émeraude' if is_fr else 'Der Smaragd-Altar'}**"
            )
            a_h2.markdown(
                '<div style="text-align:right;"><span style="background:#92f7c3;color:#005235;'
                'border-radius:999px;padding:0.18rem 0.65rem;font-size:0.74rem;font-weight:800;">'
                + ("Offrande interactive" if is_fr else "Interaktiv")
                + "</span></div>",
                unsafe_allow_html=True,
            )

            flame_lit = altar_pct == target_pct
            flame_bg = "#e8f8ee" if flame_lit else "#fff8f5"
            flame_bd = "#0f5238" if flame_lit else "#ffdcc5"
            flame_title = challenge["flame_fr"] if is_fr else challenge["flame_de"]
            flame_status = (
                f"{'Flamme éveillée !' if is_fr else 'Flamme entfacht!'} ({altar_pct}%)"
                if flame_lit
                else f"{'État' if is_fr else 'Status'} : {altar_pct}% {'activé' if is_fr else 'aktiv'}"
            )
            st.markdown(
                f"""
                <div style="background:{flame_bg};border:1.5px solid {flame_bd};border-radius:1rem;
                     padding:0.55rem 0.85rem;text-align:center;margin-bottom:0.65rem;">
                  <div style="font-size:1.05rem;font-weight:800;color:#2e1502;">
                    {"🔥" if flame_lit else "🕯️"} {flame_title}
                  </div>
                  <div style="font-size:0.8rem;color:{'#0f5238' if flame_lit else '#865400'};font-weight:700;">
                    {flame_status}
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Interactive clickable numbered stone grid
            per_row = 5 if grid_total in (10, 20) else 4
            for row_start in range(0, grid_total, per_row):
                row_cols = st.columns(per_row, gap="small")
                for offset in range(per_row):
                    stone_num = row_start + offset + 1
                    if stone_num > grid_total:
                        continue
                    is_lit = stone_num <= active
                    btn_lbl = f"✓ {stone_num}" if is_lit else f"○ {stone_num}"
                    if row_cols[offset].button(
                        btn_lbl,
                        key=f"stone_{idx}_{stone_num}",
                        type="primary" if is_lit else "secondary",
                        disabled=bool(st.session_state.atrium_answered),
                        use_container_width=True,
                    ):
                        # Clicking the last lit stone turns it off; clicking any other lights 1..stone_num
                        st.session_state.atrium_active_stones = stone_num - 1 if stone_num == active else stone_num
                        st.rerun()

            # Live Altar equivalence pill strip
            st.markdown(
                f"""
                <div style="display:flex;flex-wrap:wrap;gap:0.45rem;align-items:center;justify-content:center;
                     background:#fff1e9;border:1px solid #ffdcc5;border-radius:0.85rem;padding:0.55rem 0.7rem;
                     margin:0.65rem 0;font-family:Quicksand,sans-serif;font-weight:800;font-size:0.9rem;color:#2e1502;">
                  <span>{"Pierres actives" if is_fr else "Aktive Steine"} :</span>
                  <span style="background:#92f7c3;color:#005235;padding:0.15rem 0.55rem;border-radius:0.45rem;">{active} / {grid_total}</span>
                  <span>=</span>
                  <span>Fraction : <b>{frac_str}</b></span>
                  <span>=</span>
                  <span style="background:#0f5238;color:#ffffff;padding:0.15rem 0.55rem;border-radius:0.45rem;">{altar_pct}%</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Quick controls row: +1, -1, Fraction Presets, Reset
            ctrl_cols = st.columns(5, gap="small")
            if ctrl_cols[0].button("➕ +1", key="atrium_plus1", disabled=bool(st.session_state.atrium_answered) or active >= grid_total, use_container_width=True):
                st.session_state.atrium_active_stones = min(grid_total, active + 1)
                st.rerun()
            if ctrl_cols[1].button("➖ -1", key="atrium_minus1", disabled=bool(st.session_state.atrium_answered) or active <= 0, use_container_width=True):
                st.session_state.atrium_active_stones = max(0, active - 1)
                st.rerun()

            if grid_total % 4 == 0:
                if ctrl_cols[2].button("25% (¼)", key="atrium_fill_25", disabled=bool(st.session_state.atrium_answered), use_container_width=True):
                    st.session_state.atrium_active_stones = grid_total // 4
                    st.rerun()
            else:
                if ctrl_cols[2].button("20% (⅕)", key="atrium_fill_20", disabled=bool(st.session_state.atrium_answered), use_container_width=True):
                    st.session_state.atrium_active_stones = grid_total // 5
                    st.rerun()

            if ctrl_cols[3].button("50% (½)", key="atrium_fill_50", disabled=bool(st.session_state.atrium_answered), use_container_width=True):
                st.session_state.atrium_active_stones = grid_total // 2
                st.rerun()

            if grid_total % 4 == 0:
                if ctrl_cols[4].button("75% (¾)", key="atrium_fill_75", disabled=bool(st.session_state.atrium_answered), use_container_width=True):
                    st.session_state.atrium_active_stones = (grid_total * 3) // 4
                    st.rerun()
            else:
                if ctrl_cols[4].button("↺ 0", key="atrium_reset_stones", disabled=bool(st.session_state.atrium_answered), use_container_width=True):
                    st.session_state.atrium_active_stones = 0
                    st.rerun()

            if grid_total % 4 == 0:
                if st.button("↺ " + ("Réinitialiser l'autel" if is_fr else "Altar zurücksetzen"), key="atrium_reset_stones_full", disabled=bool(st.session_state.atrium_answered), use_container_width=True):
                    st.session_state.atrium_active_stones = 0
                    st.rerun()

    with col_calc:
        with st.container(border=True):
            st.markdown(
                '<div style="font-size:0.74rem;font-weight:800;color:#865400;letter-spacing:0.05em;">'
                + ("CALCUL DU TRÉSOR" if is_fr else "SCHATZ-BERECHNUNG")
                + "</div>",
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div style="background:#fff1e9;border:1px solid #ffdcc5;border-radius:1rem;padding:0.75rem 1rem;margin:0.4rem 0 0.65rem 0;">
                  <div style="font-family:Quicksand,sans-serif;font-weight:800;font-size:1.25rem;color:#2e1502;">
                    🧰 {target_pct}% {"de" if is_fr else "von"} {treasure_total} {cur_label}
                  </div>
                  <div style="font-size:0.78rem;color:#653e00;font-weight:600;">
                    {target_pct}% {"von" if is_fr else "de"} {treasure_total} {t_meta['currency_DE' if is_fr else 'currency_FR']}
                  </div>
                </div>
                <div style="font-weight:800;font-size:0.98rem;color:#2e1502;margin-bottom:0.55rem;">
                  {"Combien de" if is_fr else "Wie viele"} {cur_label} {_html.escape(username)} {"doit-il déposer dans la coupelle sacrée ?" if is_fr else "muss in die heilige Schale legen?"}
                </div>
                """,
                unsafe_allow_html=True,
            )

            letters = ["A", "B", "C", "D"]
            for opt_i, opt_val in enumerate(challenge["options"]):
                letter = letters[opt_i]
                is_sel = st.session_state.atrium_selected_opt == opt_val
                prefix = "✅ " if is_sel else f"{letter} · "
                if st.button(
                    f"{prefix}{opt_val} {cur_label}",
                    key=f"atrium_opt_{idx}_{opt_i}",
                    type="primary" if is_sel else "secondary",
                    disabled=bool(st.session_state.atrium_answered),
                    use_container_width=True,
                ):
                    st.session_state.atrium_selected_opt = opt_val
                    st.rerun()

            sel_val = st.session_state.atrium_selected_opt
            altar_ok_preview = altar_pct == target_pct
            opt_chosen = sel_val is not None
            st.markdown(
                f"""
                <div style="background:#fff8f5;border:1px solid {'#2d6a4f' if (altar_ok_preview and opt_chosen) else '#ffdcc5'};
                     border-radius:0.8rem;padding:0.5rem 0.75rem;margin-top:0.55rem;font-size:0.8rem;color:#2e1502;">
                  {'✅' if altar_ok_preview else '🔸'} {"Autel" if is_fr else "Altar"} : <b>{altar_pct}%</b> ({"objectif" if is_fr else "Ziel"} {target_pct}%) &nbsp;|&nbsp;
                  {'✅' if opt_chosen else '🔸'} {"Coupelle" if is_fr else "Schale"} : <b>{f"{sel_val} {cur_label}" if opt_chosen else ("à choisir" if is_fr else "auswählen")}</b>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)

    # 4. Bottom Strip: Le Compas des Équivalences + Apple Pencil Scratchpad & Free Hint
    c_l, c_r = st.columns([2.2, 1.8], gap="small")
    c_l.markdown(
        f"**⚖️ {'Le Compas des Équivalences' if is_fr else 'Der Äquivalenz-Kompass'}**"
    )
    with c_r:
        b_pad, b_hint = st.columns(2, gap="small")
        if b_pad.button("✏️ " + ("Ardoise" if is_fr else "Notizblock"), key="atrium_toggle_pad", use_container_width=True):
            st.session_state.atrium_show_pad = not st.session_state.atrium_show_pad
            st.rerun()
        if b_hint.button("💡 " + ("Indice (Gratuit)" if is_fr else "Gratis-Tipp"), key="atrium_toggle_hint", use_container_width=True):
            st.session_state.atrium_show_hint = not st.session_state.atrium_show_hint
            st.rerun()

    st.markdown(
        _render_compass_html(altar_pct, treasure_total, bool(st.session_state.atrium_answered), is_fr),
        unsafe_allow_html=True,
    )

    if st.session_state.atrium_show_hint:
        div_step = (
            f"1) Sur {grid_total} pierres, allume **{target_stones} pierres** pour faire **{target_pct}%**. "
            f"2) {target_pct}% de {treasure_total} = **{challenge['correct_treasure']}** ({_trick_text(target_pct, is_fr)})."
            if is_fr
            else f"1) Erleuchte **{target_stones} von {grid_total}** Steinen für **{target_pct}%**. "
            f"2) {target_pct}% von {treasure_total} = **{challenge['correct_treasure']}**."
        )
        st.info("🦢 " + div_step)

    if st.session_state.atrium_show_pad:
        _render_pad_component(is_fr)

    # Feedback panel once validated
    if st.session_state.atrium_feedback:
        fb_ok, fb_msg = st.session_state.atrium_feedback
        if fb_ok:
            st.success(fb_msg)
        else:
            st.error(fb_msg)

    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)

    # 5. Bottom Action Footer
    dots = " ".join("🟢" if i < idx else ("🔵" if i == idx else "⚪") for i in range(TOTAL_ROUNDS))
    f_l, f_m, f_r = st.columns([2.2, 1.0, 1.8], gap="medium")
    with f_l:
        st.markdown(
            f"<div style='padding-top:0.45rem;font-size:0.86rem;font-weight:700;color:#2e1502;'>"
            f"{dots} &nbsp; {'Défi' if is_fr else 'Runde'} {idx + 1} / {TOTAL_ROUNDS} • {'Le Temple des Pourcentages' if is_fr else 'Prozent-Tempel'}"
            f"</div>",
            unsafe_allow_html=True,
        )
    with f_m:
        if not st.session_state.atrium_answered:
            if st.button("⏭️ " + ("Passer" if is_fr else "Überspringen"), key="atrium_skip", use_container_width=True):
                if idx + 1 >= TOTAL_ROUNDS:
                    st.session_state.atrium_finished = True
                else:
                    st.session_state.atrium_idx = idx + 1
                    _reset_round_inputs()
                st.rerun()
    with f_r:
        if not st.session_state.atrium_answered:
            can_submit = st.session_state.atrium_selected_opt is not None
            if st.button(
                f"✨ {'Valider l\'Offrande' if is_fr else 'Opfergabe prüfen'} ({altar_pct}%)",
                key="atrium_validate",
                type="primary",
                disabled=not can_submit,
                use_container_width=True,
            ):
                altar_correct = altar_pct == target_pct
                calc_correct = st.session_state.atrium_selected_opt == challenge["correct_treasure"]
                both_ok = altar_correct and calc_correct

                record_topic_attempt("d2_d3_probas_prop", both_ok, student_id=sid)
                record_skill_attempt("pct_atrium", both_ok, student_id=sid)

                if both_ok:
                    new_combo = combo + 1
                    gained_xp = 25 + (10 if new_combo >= 2 else 0)
                    gained_coins = 5 + (2 if new_combo >= 3 else 0)
                    st.session_state.atrium_combo = new_combo
                    st.session_state.atrium_score += 1
                    st.session_state.atrium_xp += gained_xp
                    st.session_state.atrium_coins += gained_coins
                    add_xp(gained_xp, coins=gained_coins, student_id=sid)
                    update_best_combo(new_combo, student_id=sid)
                    st.session_state.atrium_feedback = (
                        True,
                        f"🔥 {'Flamme sacrée allumée !' if is_fr else 'Heilige Flamme entfacht!'} "
                        f"{target_stones}/{grid_total} = {target_pct}% et {target_pct}% de {treasure_total} = **{challenge['correct_treasure']}** (+{gained_xp} XP, +{gained_coins} {cur_icon}).",
                    )
                else:
                    st.session_state.atrium_combo = 0
                    st.session_state.atrium_hearts = max(0, hearts - 1)
                    log_mistake(
                        "d2_d3_probas_prop",
                        lang,
                        f"Atrium {target_pct}% (Autel {grid_total} pierres & {treasure_total} {cur_label})",
                        rf"{target_pct}\% \text{{ de }} {treasure_total}",
                        f"{target_stones}/{grid_total} & {challenge['correct_treasure']}",
                        f"{active}/{grid_total} & {st.session_state.atrium_selected_opt}",
                        f"{target_stones}/{grid_total} = {target_pct}% ; {target_pct}% de {treasure_total} = {challenge['correct_treasure']}.",
                        student_id=sid,
                    )
                    part_notes = []
                    if not altar_correct:
                        part_notes.append(
                            f"Autel : il fallait {target_stones}/{grid_total} pierres ({target_pct}%)"
                            if is_fr
                            else f"Altar: nötig waren {target_stones}/{grid_total} Steine ({target_pct}%)"
                        )
                    if not calc_correct:
                        part_notes.append(
                            f"Trésor : {target_pct}% de {treasure_total} = {challenge['correct_treasure']}"
                            if is_fr
                            else f"Schatz: {target_pct}% von {treasure_total} = {challenge['correct_treasure']}"
                        )
                    st.session_state.atrium_feedback = (False, " · ".join(part_notes))

                st.session_state.atrium_answered = True
                st.rerun()
        else:
            next_lbl = (
                ("🏆 Voir le Bilan de l'Atrium" if is_fr else "🏆 Ergebnis ansehen")
                if idx + 1 >= TOTAL_ROUNDS
                else ("Défi suivant →" if is_fr else "Nächste Aufgabe →")
            )
            if st.button(next_lbl, key="atrium_next", type="primary", use_container_width=True):
                if idx + 1 >= TOTAL_ROUNDS:
                    st.session_state.atrium_finished = True
                else:
                    st.session_state.atrium_idx = idx + 1
                    _reset_round_inputs()
                st.rerun()


main()

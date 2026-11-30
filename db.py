from __future__ import annotations
from contextlib import contextmanager
import json
import sqlite3
from datetime import date, datetime
from themes import THEMES, DEFAULT_GRID, DEFAULT_INVENTORY as THEME_DEFAULT_INV, normalize_grid_and_inv

DB_PATH = "lfa_math.db"

DEFAULT_ISLAND_GRID = list(DEFAULT_GRID)
DEFAULT_INVENTORY = list(THEME_DEFAULT_INV)


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _ensure_column(conn, table: str, column: str, col_def: str):
    cols = [r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()]
    if column not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_def}")


def _table_exists(conn, table: str) -> bool:
    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table,),
    ).fetchone()
    return row is not None


def init_db():
    with get_conn() as conn:
        # 1. 家庭表 (Families)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS families (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                family_name TEXT NOT NULL DEFAULT 'Famille LFA',
                island_name TEXT NOT NULL DEFAULT 'Île Nook-Maths',
                parent_pin TEXT NOT NULL DEFAULT '0000',
                created_at TEXT DEFAULT ''
            )
        """)

        # 2. 学生表 (Students, 属于某个家庭)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                family_id INTEGER NOT NULL DEFAULT 1,
                username TEXT NOT NULL DEFAULT 'Explorateur',
                avatar TEXT NOT NULL DEFAULT '🦊',
                xp INTEGER DEFAULT 0,
                coins INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                last_active TEXT DEFAULT '',
                best_combo INTEGER DEFAULT 0,
                blitz_best INTEGER DEFAULT 0,
                daily_date TEXT DEFAULT '',
                daily_solved INTEGER DEFAULT 0,
                daily_fun INTEGER DEFAULT 0,
                daily_claimed INTEGER DEFAULT 0,
                island_grid TEXT DEFAULT '',
                inventory TEXT DEFAULT '',
                theme TEXT DEFAULT 'nook',
                theme_worlds TEXT DEFAULT '{}',
                onboarded INTEGER DEFAULT 0,
                child_pin TEXT DEFAULT '',
                created_at TEXT DEFAULT ''
            )
        """)
        _ensure_column(conn, "students", "theme", "TEXT DEFAULT 'nook'")
        _ensure_column(conn, "students", "theme_worlds", "TEXT DEFAULT '{}'")
        _ensure_column(conn, "students", "onboarded", "INTEGER DEFAULT 0")
        _ensure_column(conn, "students", "child_pin", "TEXT DEFAULT ''")
        # 若已有历史活跃数据(xp > 0)，自动标记已完成初次引导，新账号则保留 onboarded=0
        conn.execute("UPDATE students SET onboarded = 1 WHERE xp > 0 AND onboarded = 0")

        # 迁移旧版单用户 user_stats -> families + students
        fam_count = conn.execute("SELECT COUNT(*) FROM families").fetchone()[0]
        if fam_count == 0:
            legacy_pin = "0000"
            legacy_row = None
            if _table_exists(conn, "user_stats"):
                cols = [r[1] for r in conn.execute("PRAGMA table_info(user_stats)").fetchall()]
                if "parent_pin" in cols:
                    r_pin = conn.execute("SELECT parent_pin FROM user_stats WHERE id = 1").fetchone()
                    if r_pin and r_pin[0]:
                        legacy_pin = r_pin[0]
                legacy_row = conn.execute("SELECT * FROM user_stats WHERE id = 1").fetchone()
                legacy_cols = cols

            now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
            conn.execute(
                "INSERT INTO families (id, family_name, island_name, parent_pin, created_at) VALUES (1, 'Famille LFA', 'Île Nook-Maths', ?, ?)",
                (legacy_pin, now_str),
            )

            if legacy_row:
                data = dict(zip(legacy_cols, legacy_row))
                conn.execute(
                    """
                    INSERT INTO students (
                        id, family_id, username, avatar, xp, coins, streak, last_active,
                        best_combo, blitz_best, daily_date, daily_solved, daily_fun, daily_claimed,
                        island_grid, inventory, created_at
                    ) VALUES (1, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data.get("username") or "Explorateur",
                        data.get("avatar") or "🦊",
                        data.get("xp") or 0,
                        data.get("coins") or 0,
                        data.get("streak") or 0,
                        data.get("last_active") or "",
                        data.get("best_combo") or 0,
                        data.get("blitz_best") or 0,
                        data.get("daily_date") or "",
                        data.get("daily_solved") or 0,
                        data.get("daily_fun") or 0,
                        data.get("daily_claimed") or 0,
                        json.dumps(DEFAULT_ISLAND_GRID),
                        json.dumps(DEFAULT_INVENTORY),
                        now_str,
                    ),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO students (
                        id, family_id, username, avatar, island_grid, inventory, created_at
                    ) VALUES (1, 1, 'Explorateur', '🦊', ?, ?, ?)
                    """,
                    (json.dumps(DEFAULT_ISLAND_GRID), json.dumps(DEFAULT_INVENTORY), now_str),
                )

        # 确保至少有一个学生
        if conn.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0:
            first_fam = conn.execute("SELECT id FROM families ORDER BY id LIMIT 1").fetchone()[0]
            conn.execute(
                "INSERT INTO students (family_id, username, avatar, island_grid, inventory, created_at) VALUES (?, 'Explorateur', '🦊', ?, ?, ?)",
                (first_fam, json.dumps(DEFAULT_ISLAND_GRID), json.dumps(DEFAULT_INVENTORY), datetime.now().strftime("%Y-%m-%d %H:%M")),
            )

        # 3. 错题本 (带 student_id)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS mistakes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL DEFAULT 1,
                topic TEXT,
                lang TEXT,
                prompt TEXT,
                latex_expr TEXT,
                correct_answer TEXT,
                user_answer TEXT,
                explanation TEXT,
                resolved INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)
        _ensure_column(conn, "mistakes", "student_id", "INTEGER NOT NULL DEFAULT 1")

        # 4. 章节进度表 (复合主键 student_id, topic)
        if not _table_exists(conn, "topic_progress"):
            conn.execute("""
                CREATE TABLE topic_progress (
                    student_id INTEGER NOT NULL DEFAULT 1,
                    topic TEXT NOT NULL,
                    correct_count INTEGER DEFAULT 0,
                    attempt_count INTEGER DEFAULT 0,
                    PRIMARY KEY (student_id, topic)
                )
            """)
        else:
            tp_cols = [r[1] for r in conn.execute("PRAGMA table_info(topic_progress)").fetchall()]
            if "student_id" not in tp_cols:
                conn.execute("ALTER TABLE topic_progress RENAME TO topic_progress_old")
                conn.execute("""
                    CREATE TABLE topic_progress (
                        student_id INTEGER NOT NULL DEFAULT 1,
                        topic TEXT NOT NULL,
                        correct_count INTEGER DEFAULT 0,
                        attempt_count INTEGER DEFAULT 0,
                        PRIMARY KEY (student_id, topic)
                    )
                """)
                conn.execute("""
                    INSERT INTO topic_progress (student_id, topic, correct_count, attempt_count)
                    SELECT 1, topic, correct_count, attempt_count FROM topic_progress_old
                """)
                conn.execute("DROP TABLE topic_progress_old")

        # 5. 求助系统 (带 student_id, family_id)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS help_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                family_id INTEGER NOT NULL DEFAULT 1,
                student_id INTEGER NOT NULL DEFAULT 1,
                topic TEXT,
                lang TEXT,
                prompt TEXT,
                latex_expr TEXT,
                correct_answer TEXT,
                explanation TEXT,
                student_note TEXT,
                status TEXT DEFAULT 'open',
                parent_reply TEXT DEFAULT '',
                student_seen INTEGER DEFAULT 1,
                created_at TEXT
            )
        """)
        _ensure_column(conn, "help_requests", "family_id", "INTEGER NOT NULL DEFAULT 1")
        _ensure_column(conn, "help_requests", "student_id", "INTEGER NOT NULL DEFAULT 1")

        # 6. 家长布置任务 (family_id, student_id: 0 表示全家庭所有孩子均可完成)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS parent_missions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                family_id INTEGER NOT NULL DEFAULT 1,
                student_id INTEGER NOT NULL DEFAULT 0,
                title TEXT,
                topic TEXT DEFAULT 'all',
                target_count INTEGER DEFAULT 5,
                current_count INTEGER DEFAULT 0,
                reward_xp INTEGER DEFAULT 40,
                reward_note TEXT DEFAULT '',
                completed INTEGER DEFAULT 0,
                claimed INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)
        _ensure_column(conn, "parent_missions", "family_id", "INTEGER NOT NULL DEFAULT 1")
        _ensure_column(conn, "parent_missions", "student_id", "INTEGER NOT NULL DEFAULT 0")


# ==========================================
# 家庭与多学生管理 (Family & Profiles)
# ==========================================
def get_families() -> list[dict]:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM families ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def get_family(family_id: int = 1) -> dict:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM families WHERE id = ?", (family_id,)).fetchone()
        if not row:
            row = conn.execute("SELECT * FROM families ORDER BY id LIMIT 1").fetchone()
    return dict(row)


def create_family(family_name: str, island_name: str, parent_pin: str, first_child_name: str, first_child_avatar: str = "🦊") -> tuple[int, int]:
    return create_family_with_children(
        family_name,
        island_name,
        parent_pin,
        [(first_child_name, first_child_avatar)],
    )


def create_family_with_children(
    family_name: str,
    island_name: str,
    parent_pin: str,
    children: list[tuple[str, str]],
) -> tuple[int, int]:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    clean_children = [(n.strip()[:24], av) for n, av in children if n and n.strip()]
    if not clean_children:
        clean_children = [("Explorateur", "🦊")]

    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO families (family_name, island_name, parent_pin, created_at) VALUES (?, ?, ?, ?)",
            (
                family_name.strip()[:30] or "Ma Famille",
                island_name.strip()[:30] or "Île Étoile",
                parent_pin.strip()[:8] or "0000",
                now_str,
            ),
        )
        fam_id = cur.lastrowid
        first_stu_id = None
        for cname, cav in clean_children:
            cur_s = conn.execute(
                """
                INSERT INTO students (family_id, username, avatar, island_grid, inventory, onboarded, created_at)
                VALUES (?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    fam_id,
                    cname,
                    cav,
                    json.dumps(DEFAULT_ISLAND_GRID),
                    json.dumps(DEFAULT_INVENTORY),
                    now_str,
                ),
            )
            if first_stu_id is None:
                first_stu_id = cur_s.lastrowid
    return fam_id, first_stu_id


def update_family(family_id: int, family_name: str, island_name: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE families SET family_name = ?, island_name = ? WHERE id = ?",
            (family_name.strip()[:30] or "Famille LFA", island_name.strip()[:30] or "Île Nook-Maths", family_id),
        )


def update_parent_pin(new_pin: str, family_id: int = 1):
    clean_pin = new_pin.strip()[:8] or "0000"
    with get_conn() as conn:
        conn.execute("UPDATE families SET parent_pin = ? WHERE id = ?", (clean_pin, family_id))


def get_students_in_family(family_id: int = 1) -> list[dict]:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM students WHERE family_id = ? ORDER BY id", (family_id,)).fetchall()
    return [dict(r) for r in rows]


def add_student(family_id: int, username: str, avatar: str = "🐼") -> int:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO students (family_id, username, avatar, island_grid, inventory, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                family_id,
                username.strip()[:24] or "Nouveau",
                avatar,
                json.dumps(DEFAULT_ISLAND_GRID),
                json.dumps(DEFAULT_INVENTORY),
                now_str,
            ),
        )
        return cur.lastrowid


def delete_student(student_id: int, family_id: int) -> bool:
    with get_conn() as conn:
        cnt = conn.execute("SELECT COUNT(*) FROM students WHERE family_id = ?", (family_id,)).fetchone()[0]
        if cnt <= 1:
            return False
        conn.execute("DELETE FROM mistakes WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM topic_progress WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM help_requests WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM parent_missions WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM students WHERE id = ? AND family_id = ?", (student_id, family_id))
    return True


def _refresh_daily_if_needed(conn, student_id: int):
    today = date.today().isoformat()
    row = conn.execute("SELECT daily_date FROM students WHERE id = ?", (student_id,)).fetchone()
    if row and (row[0] or "") != today:
        conn.execute(
            "UPDATE students SET daily_date = ?, daily_solved = 0, daily_fun = 0, daily_claimed = 0 WHERE id = ?",
            (today, student_id),
        )


def get_stats(student_id: int = 1) -> dict:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        stu = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        if not stu:
            stu = conn.execute("SELECT * FROM students ORDER BY id LIMIT 1").fetchone()
            student_id = stu["id"]
        _refresh_daily_if_needed(conn, student_id)
        stu = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        fam = conn.execute("SELECT * FROM families WHERE id = ?", (stu["family_id"],)).fetchone()

        pending_mistakes = conn.execute(
            "SELECT COUNT(*) FROM mistakes WHERE student_id = ? AND resolved = 0",
            (student_id,),
        ).fetchone()[0]
        open_sos = conn.execute(
            "SELECT COUNT(*) FROM help_requests WHERE family_id = ? AND status = 'open'",
            (stu["family_id"],),
        ).fetchone()[0]
        unread_sos_replies = conn.execute(
            "SELECT COUNT(*) FROM help_requests WHERE student_id = ? AND status = 'resolved' AND student_seen = 0",
            (student_id,),
        ).fetchone()[0]
        active_missions = conn.execute(
            "SELECT COUNT(*) FROM parent_missions WHERE family_id = ? AND (student_id = 0 OR student_id = ?) AND claimed = 0",
            (stu["family_id"], student_id),
        ).fetchone()[0]

    theme_key = stu["theme"] if "theme" in stu.keys() and stu["theme"] in THEMES else "nook"
    worlds = {}
    if "theme_worlds" in stu.keys() and stu["theme_worlds"]:
        try:
            worlds = json.loads(stu["theme_worlds"])
        except Exception:
            worlds = {}

    if theme_key in worlds:
        raw_grid = worlds[theme_key].get("grid")
        raw_inv = worlds[theme_key].get("inventory")
    elif theme_key == "nook":
        raw_grid = json.loads(stu["island_grid"]) if stu["island_grid"] else list(DEFAULT_ISLAND_GRID)
        raw_inv = json.loads(stu["inventory"]) if stu["inventory"] else list(DEFAULT_INVENTORY)
    else:
        raw_grid = list(DEFAULT_GRID)
        raw_inv = list(THEME_DEFAULT_INV)

    grid, inv = normalize_grid_and_inv(theme_key, raw_grid, raw_inv)

    return {
        "student_id": stu["id"],
        "family_id": stu["family_id"],
        "family_name": fam["family_name"] if fam else "Famille LFA",
        "island_name": fam["island_name"] if fam else "Île Nook-Maths",
        "parent_pin": fam["parent_pin"] if fam else "0000",
        "username": stu["username"],
        "avatar": stu["avatar"],
        "theme": theme_key,
        "onboarded": bool(stu["onboarded"]) if "onboarded" in stu.keys() else False,
        "child_pin": (stu["child_pin"] or "") if "child_pin" in stu.keys() else "",
        "xp": stu["xp"] or 0,
        "coins": stu["coins"] or 0,
        "streak": stu["streak"] or 0,
        "last_active": stu["last_active"] or "",
        "best_combo": stu["best_combo"] or 0,
        "blitz_best": stu["blitz_best"] or 0,
        "daily_solved": stu["daily_solved"] or 0,
        "daily_fun": stu["daily_fun"] or 0,
        "daily_claimed": bool(stu["daily_claimed"]),
        "island_grid": grid,
        "inventory": inv,
        "pending_mistakes": pending_mistakes,
        "open_sos": open_sos,
        "unread_sos_replies": unread_sos_replies,
        "active_missions": active_missions,
    }


def set_student_theme(student_id: int, theme_key: str):
    if theme_key not in THEMES:
        return
    with get_conn() as conn:
        conn.execute("UPDATE students SET theme = ? WHERE id = ?", (theme_key, student_id))


def complete_student_onboarding(
    student_id: int,
    username: str,
    avatar: str,
    theme_key: str,
    child_pin: str = "",
):
    clean_name = username.strip()[:24] or "Explorateur"
    clean_theme = theme_key if theme_key in THEMES else "nook"
    clean_pin = child_pin.strip()[:8]
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE students
            SET username = ?, avatar = ?, theme = ?, child_pin = ?, onboarded = 1
            WHERE id = ?
            """,
            (clean_name, avatar, clean_theme, clean_pin, student_id),
        )


def update_student_pin(student_id: int, child_pin: str):
    with get_conn() as conn:
        conn.execute("UPDATE students SET child_pin = ? WHERE id = ?", (child_pin.strip()[:8], student_id))


def reset_student_onboarding(student_id: int):
    with get_conn() as conn:
        conn.execute("UPDATE students SET onboarded = 0 WHERE id = ?", (student_id,))


def update_profile(username: str, avatar: str, student_id: int = 1):
    clean_name = username.strip()[:24] or "Explorateur"
    with get_conn() as conn:
        conn.execute(
            "UPDATE students SET username = ?, avatar = ? WHERE id = ?",
            (clean_name, avatar, student_id),
        )


def add_xp(points: int, coins: int = 0, student_id: int = 1):
    today = date.today().isoformat()
    with get_conn() as conn:
        _refresh_daily_if_needed(conn, student_id)
        row = conn.execute(
            "SELECT xp, streak, last_active, coins FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()
        if not row:
            return
        xp, streak, last_active, cur_coins = row
        xp = xp or 0
        streak = streak or 0
        cur_coins = cur_coins or 0

        if last_active != today:
            if last_active:
                delta = (date.today() - date.fromisoformat(last_active)).days
                streak = streak + 1 if delta == 1 else 1
            else:
                streak = 1

        auto_coins = coins if coins > 0 else max(1, points // 10) if points > 0 else 0
        conn.execute(
            "UPDATE students SET xp = ?, streak = ?, last_active = ?, coins = ? WHERE id = ?",
            (xp + points, streak, today, cur_coins + auto_coins, student_id),
        )


def record_fun_math_solved(student_id: int = 1):
    with get_conn() as conn:
        _refresh_daily_if_needed(conn, student_id)
        conn.execute("UPDATE students SET daily_fun = daily_fun + 1 WHERE id = ?", (student_id,))


def claim_daily_chest(student_id: int = 1) -> bool:
    with get_conn() as conn:
        _refresh_daily_if_needed(conn, student_id)
        solved, fun_c, claimed = conn.execute(
            "SELECT daily_solved, daily_fun, daily_claimed FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()
        if not claimed and (solved >= 5 and fun_c >= 1):
            conn.execute(
                "UPDATE students SET daily_claimed = 1, xp = xp + 35, coins = coins + 20 WHERE id = ?",
                (student_id,),
            )
            return True
    return False


def update_best_combo(combo: int, student_id: int = 1):
    with get_conn() as conn:
        current = conn.execute("SELECT best_combo FROM students WHERE id = ?", (student_id,)).fetchone()[0] or 0
        if combo > current:
            conn.execute("UPDATE students SET best_combo = ? WHERE id = ?", (combo, student_id))


def update_blitz_best(score: int, student_id: int = 1) -> bool:
    with get_conn() as conn:
        current = conn.execute("SELECT blitz_best FROM students WHERE id = ?", (student_id,)).fetchone()[0] or 0
        if score > current:
            conn.execute("UPDATE students SET blitz_best = ? WHERE id = ?", (score, student_id))
            return True
    return False


def record_topic_attempt(topic: str, is_correct: bool, student_id: int = 1):
    with get_conn() as conn:
        _refresh_daily_if_needed(conn, student_id)
        fam_row = conn.execute("SELECT family_id FROM students WHERE id = ?", (student_id,)).fetchone()
        family_id = fam_row[0] if fam_row else 1

        conn.execute(
            "INSERT OR IGNORE INTO topic_progress (student_id, topic, correct_count, attempt_count) VALUES (?, ?, 0, 0)",
            (student_id, topic),
        )
        conn.execute(
            """
            UPDATE topic_progress
            SET attempt_count = attempt_count + 1,
                correct_count = correct_count + ?
            WHERE student_id = ? AND topic = ?
            """,
            (1 if is_correct else 0, student_id, topic),
        )
        if is_correct:
            conn.execute("UPDATE students SET daily_solved = daily_solved + 1 WHERE id = ?", (student_id,))
            conn.execute(
                """
                UPDATE parent_missions
                SET current_count = MIN(target_count, current_count + 1),
                    completed = CASE WHEN current_count + 1 >= target_count THEN 1 ELSE completed END
                WHERE family_id = ?
                  AND (student_id = 0 OR student_id = ?)
                  AND completed = 0
                  AND (topic = 'all' OR topic = ?)
                """,
                (family_id, student_id, topic),
            )


def get_topic_progress(student_id: int = 1) -> dict:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT topic, correct_count, attempt_count FROM topic_progress WHERE student_id = ?",
            (student_id,),
        ).fetchall()
    return {
        row[0]: {"correct": row[1], "attempts": row[2]}
        for row in rows
    }


def log_mistake(topic, lang, prompt, latex_expr, correct_answer, user_answer, explanation, student_id: int = 1):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO mistakes (student_id, topic, lang, prompt, latex_expr, correct_answer, user_answer, explanation, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (student_id, topic, lang, prompt, latex_expr, str(correct_answer), str(user_answer), explanation,
             datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def get_unresolved_mistakes(student_id: int = 1):
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM mistakes WHERE student_id = ? AND resolved = 0 ORDER BY id DESC",
            (student_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def mark_mistake_resolved(mistake_id: int):
    with get_conn() as conn:
        conn.execute("UPDATE mistakes SET resolved = 1 WHERE id = ?", (mistake_id,))


# ==========================================
# 多主题养成基地 & 商店 (World & Shop)
# ==========================================
def _load_theme_world(row_dict: dict) -> tuple[str, dict, list[str], list[str]]:
    theme_key = row_dict.get("theme") if row_dict.get("theme") in THEMES else "nook"
    worlds = {}
    if row_dict.get("theme_worlds"):
        try:
            worlds = json.loads(row_dict["theme_worlds"])
        except Exception:
            worlds = {}

    if theme_key in worlds:
        raw_grid = worlds[theme_key].get("grid")
        raw_inv = worlds[theme_key].get("inventory")
    elif theme_key == "nook":
        raw_grid = json.loads(row_dict["island_grid"]) if row_dict.get("island_grid") else list(DEFAULT_ISLAND_GRID)
        raw_inv = json.loads(row_dict["inventory"]) if row_dict.get("inventory") else list(DEFAULT_INVENTORY)
    else:
        raw_grid = list(DEFAULT_GRID)
        raw_inv = list(THEME_DEFAULT_INV)

    grid, inv = normalize_grid_and_inv(theme_key, raw_grid, raw_inv)
    return theme_key, worlds, grid, inv


def buy_island_item(student_id: int, item_id: str, price: int) -> tuple[bool, str]:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT coins, inventory, island_grid, theme, theme_worlds FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()
        if not row:
            return False, "not_found"
        row_dict = dict(row)
        coins = row_dict["coins"] or 0
        theme_key, worlds, grid, inv = _load_theme_world(row_dict)

        if item_id in inv:
            return False, "already_owned"
        if coins < price:
            return False, "not_enough_coins"

        inv.append(item_id)
        if "empty" in grid:
            idx = grid.index("empty")
            grid[idx] = item_id

        worlds[theme_key] = {"grid": grid, "inventory": inv}
        if theme_key == "nook":
            conn.execute(
                "UPDATE students SET coins = ?, inventory = ?, island_grid = ?, theme_worlds = ? WHERE id = ?",
                (coins - price, json.dumps(inv), json.dumps(grid), json.dumps(worlds), student_id),
            )
        else:
            conn.execute(
                "UPDATE students SET coins = ?, theme_worlds = ? WHERE id = ?",
                (coins - price, json.dumps(worlds), student_id),
            )
    return True, "ok"


def set_island_slot(student_id: int, slot_idx: int, item_id: str):
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT inventory, island_grid, theme, theme_worlds FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()
        if not row:
            return
        theme_key, worlds, grid, inv = _load_theme_world(dict(row))
        if 0 <= slot_idx < len(grid):
            grid[slot_idx] = item_id
            worlds[theme_key] = {"grid": grid, "inventory": inv}
            if theme_key == "nook":
                conn.execute(
                    "UPDATE students SET island_grid = ?, theme_worlds = ? WHERE id = ?",
                    (json.dumps(grid), json.dumps(worlds), student_id),
                )
            else:
                conn.execute(
                    "UPDATE students SET theme_worlds = ? WHERE id = ?",
                    (json.dumps(worlds), student_id),
                )


# ==========================================
# 求助系统 (SOS Parent)
# ==========================================
def create_help_request(topic: str, lang: str, prompt: str, latex_expr: str, correct_answer: str, explanation: str, student_note: str, student_id: int = 1):
    with get_conn() as conn:
        fam_row = conn.execute("SELECT family_id FROM students WHERE id = ?", (student_id,)).fetchone()
        family_id = fam_row[0] if fam_row else 1
        conn.execute(
            """
            INSERT INTO help_requests (family_id, student_id, topic, lang, prompt, latex_expr, correct_answer, explanation, student_note, status, student_seen, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'open', 1, ?)
            """,
            (family_id, student_id, topic, lang, prompt, latex_expr, str(correct_answer), explanation, student_note.strip(),
             datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def get_help_requests(status: str = None, family_id: int = None, student_id: int = None) -> list[dict]:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        clauses = []
        params = []
        if status:
            clauses.append("h.status = ?")
            params.append(status)
        if family_id is not None:
            clauses.append("h.family_id = ?")
            params.append(family_id)
        if student_id is not None:
            clauses.append("h.student_id = ?")
            params.append(student_id)

        where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        sql = f"""
            SELECT h.*, s.username AS student_name, s.avatar AS student_avatar
            FROM help_requests h
            LEFT JOIN students s ON h.student_id = s.id
            {where_sql}
            ORDER BY h.id DESC LIMIT 30
        """
        rows = conn.execute(sql, tuple(params)).fetchall()
    return [dict(r) for r in rows]


def resolve_help_request(req_id: int, parent_reply: str, bonus_xp: int = 15):
    with get_conn() as conn:
        row = conn.execute("SELECT student_id FROM help_requests WHERE id = ?", (req_id,)).fetchone()
        stu_id = row[0] if row else 1
        conn.execute(
            "UPDATE help_requests SET status = 'resolved', parent_reply = ?, student_seen = 0 WHERE id = ?",
            (parent_reply.strip(), req_id),
        )
    if bonus_xp > 0:
        add_xp(bonus_xp, coins=8, student_id=stu_id)


def mark_sos_replies_seen(student_id: int = 1):
    with get_conn() as conn:
        conn.execute("UPDATE help_requests SET student_seen = 1 WHERE student_id = ? AND status = 'resolved'", (student_id,))


# ==========================================
# 家长布置任务系统 (Missions Parentales)
# ==========================================
def create_parent_mission(title: str, topic: str, target_count: int, reward_xp: int, reward_note: str, family_id: int = 1, student_id: int = 0):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO parent_missions (family_id, student_id, title, topic, target_count, current_count, reward_xp, reward_note, completed, claimed, created_at)
            VALUES (?, ?, ?, ?, ?, 0, ?, ?, 0, 0, ?)
            """,
            (family_id, student_id, title.strip(), topic, max(1, target_count), max(10, reward_xp), reward_note.strip(),
             datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def get_parent_missions(include_claimed: bool = False, family_id: int = 1, student_id: int = None) -> list[dict]:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        clauses = ["m.family_id = ?"]
        params = [family_id]
        if not include_claimed:
            clauses.append("m.claimed = 0")
        if student_id is not None:
            clauses.append("(m.student_id = 0 OR m.student_id = ?)")
            params.append(student_id)
        where_sql = "WHERE " + " AND ".join(clauses)
        rows = conn.execute(
            f"""
            SELECT m.*, s.username AS target_name, s.avatar AS target_avatar
            FROM parent_missions m
            LEFT JOIN students s ON m.student_id = s.id
            {where_sql}
            ORDER BY m.id DESC LIMIT 25
            """,
            tuple(params),
        ).fetchall()
    return [dict(r) for r in rows]


def claim_parent_mission(mission_id: int, student_id: int = 1) -> dict | None:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM parent_missions WHERE id = ? AND completed = 1 AND claimed = 0",
            (mission_id,),
        ).fetchone()
        if not row:
            return None
        conn.execute("UPDATE parent_missions SET claimed = 1 WHERE id = ?", (mission_id,))
        m = dict(row)
    target_sid = m["student_id"] if m["student_id"] > 0 else student_id
    add_xp(m["reward_xp"], coins=15, student_id=target_sid)
    return m


def delete_parent_mission(mission_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM parent_missions WHERE id = ?", (mission_id,))

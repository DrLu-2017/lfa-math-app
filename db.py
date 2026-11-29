from __future__ import annotations
from contextlib import contextmanager
import sqlite3
from datetime import date, datetime

DB_PATH = "lfa_math.db"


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


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_stats (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                xp INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                last_active TEXT DEFAULT '',
                best_combo INTEGER DEFAULT 0,
                blitz_best INTEGER DEFAULT 0,
                username TEXT DEFAULT 'Explorateur',
                avatar TEXT DEFAULT '🦊',
                coins INTEGER DEFAULT 0,
                parent_pin TEXT DEFAULT '0000',
                daily_date TEXT DEFAULT '',
                daily_solved INTEGER DEFAULT 0,
                daily_fun INTEGER DEFAULT 0,
                daily_claimed INTEGER DEFAULT 0
            )
        """)
        _ensure_column(conn, "user_stats", "best_combo", "INTEGER DEFAULT 0")
        _ensure_column(conn, "user_stats", "blitz_best", "INTEGER DEFAULT 0")
        _ensure_column(conn, "user_stats", "username", "TEXT DEFAULT 'Explorateur'")
        _ensure_column(conn, "user_stats", "avatar", "TEXT DEFAULT '🦊'")
        _ensure_column(conn, "user_stats", "coins", "INTEGER DEFAULT 0")
        _ensure_column(conn, "user_stats", "parent_pin", "TEXT DEFAULT '0000'")
        _ensure_column(conn, "user_stats", "daily_date", "TEXT DEFAULT ''")
        _ensure_column(conn, "user_stats", "daily_solved", "INTEGER DEFAULT 0")
        _ensure_column(conn, "user_stats", "daily_fun", "INTEGER DEFAULT 0")
        _ensure_column(conn, "user_stats", "daily_claimed", "INTEGER DEFAULT 0")

        conn.execute(
            "INSERT OR IGNORE INTO user_stats (id, xp, streak, last_active) VALUES (1, 0, 0, '')"
        )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS mistakes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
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

        conn.execute("""
            CREATE TABLE IF NOT EXISTS topic_progress (
                topic TEXT PRIMARY KEY,
                correct_count INTEGER DEFAULT 0,
                attempt_count INTEGER DEFAULT 0
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS help_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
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

        conn.execute("""
            CREATE TABLE IF NOT EXISTS parent_missions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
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


def _refresh_daily_if_needed(conn):
    today = date.today().isoformat()
    d_date = conn.execute("SELECT daily_date FROM user_stats WHERE id = 1").fetchone()[0] or ""
    if d_date != today:
        conn.execute(
            "UPDATE user_stats SET daily_date = ?, daily_solved = 0, daily_fun = 0, daily_claimed = 0 WHERE id = 1",
            (today,),
        )


def get_stats() -> dict:
    with get_conn() as conn:
        _refresh_daily_if_needed(conn)
        row = conn.execute(
            """
            SELECT xp, streak, last_active, best_combo, blitz_best,
                   username, avatar, coins, parent_pin,
                   daily_solved, daily_fun, daily_claimed
            FROM user_stats WHERE id = 1
            """
        ).fetchone()
        pending_mistakes = conn.execute(
            "SELECT COUNT(*) FROM mistakes WHERE resolved = 0"
        ).fetchone()[0]
        open_sos = conn.execute(
            "SELECT COUNT(*) FROM help_requests WHERE status = 'open'"
        ).fetchone()[0]
        unread_sos_replies = conn.execute(
            "SELECT COUNT(*) FROM help_requests WHERE status = 'resolved' AND student_seen = 0"
        ).fetchone()[0]
        active_missions = conn.execute(
            "SELECT COUNT(*) FROM parent_missions WHERE claimed = 0"
        ).fetchone()[0]

    return {
        "xp": row[0] or 0,
        "streak": row[1] or 0,
        "last_active": row[2] or "",
        "best_combo": row[3] or 0,
        "blitz_best": row[4] or 0,
        "username": row[5] or "Explorateur",
        "avatar": row[6] or "🦊",
        "coins": row[7] or 0,
        "parent_pin": row[8] or "0000",
        "daily_solved": row[9] or 0,
        "daily_fun": row[10] or 0,
        "daily_claimed": bool(row[11]),
        "pending_mistakes": pending_mistakes,
        "open_sos": open_sos,
        "unread_sos_replies": unread_sos_replies,
        "active_missions": active_missions,
    }


def update_profile(username: str, avatar: str):
    clean_name = username.strip()[:24] or "Explorateur"
    with get_conn() as conn:
        conn.execute(
            "UPDATE user_stats SET username = ?, avatar = ? WHERE id = 1",
            (clean_name, avatar),
        )


def update_parent_pin(new_pin: str):
    clean_pin = new_pin.strip()[:8] or "0000"
    with get_conn() as conn:
        conn.execute("UPDATE user_stats SET parent_pin = ? WHERE id = 1", (clean_pin,))


def add_xp(points: int, coins: int = 0):
    today = date.today().isoformat()
    with get_conn() as conn:
        _refresh_daily_if_needed(conn)
        xp, streak, last_active, cur_coins = conn.execute(
            "SELECT xp, streak, last_active, coins FROM user_stats WHERE id = 1"
        ).fetchone()
        cur_coins = cur_coins or 0

        if last_active != today:
            if last_active:
                delta = (date.today() - date.fromisoformat(last_active)).days
                streak = streak + 1 if delta == 1 else 1
            else:
                streak = 1

        # 默认每获得 10 XP 自动附赠至少 1 枚金币
        auto_coins = coins if coins > 0 else max(1, points // 10) if points > 0 else 0
        conn.execute(
            "UPDATE user_stats SET xp = ?, streak = ?, last_active = ?, coins = ? WHERE id = 1",
            (xp + points, streak, today, cur_coins + auto_coins),
        )


def record_fun_math_solved():
    with get_conn() as conn:
        _refresh_daily_if_needed(conn)
        conn.execute("UPDATE user_stats SET daily_fun = daily_fun + 1 WHERE id = 1")


def claim_daily_chest() -> bool:
    with get_conn() as conn:
        _refresh_daily_if_needed(conn)
        solved, fun_c, claimed = conn.execute(
            "SELECT daily_solved, daily_fun, daily_claimed FROM user_stats WHERE id = 1"
        ).fetchone()
        if not claimed and (solved >= 5 and fun_c >= 1):
            conn.execute(
                "UPDATE user_stats SET daily_claimed = 1, xp = xp + 35, coins = coins + 15 WHERE id = 1"
            )
            return True
    return False


def update_best_combo(combo: int):
    with get_conn() as conn:
        current = conn.execute("SELECT best_combo FROM user_stats WHERE id = 1").fetchone()[0] or 0
        if combo > current:
            conn.execute("UPDATE user_stats SET best_combo = ? WHERE id = 1", (combo,))


def update_blitz_best(score: int) -> bool:
    with get_conn() as conn:
        current = conn.execute("SELECT blitz_best FROM user_stats WHERE id = 1").fetchone()[0] or 0
        if score > current:
            conn.execute("UPDATE user_stats SET blitz_best = ? WHERE id = 1", (score,))
            return True
    return False


def record_topic_attempt(topic: str, is_correct: bool):
    with get_conn() as conn:
        _refresh_daily_if_needed(conn)
        conn.execute(
            "INSERT OR IGNORE INTO topic_progress (topic, correct_count, attempt_count) VALUES (?, 0, 0)",
            (topic,),
        )
        conn.execute(
            """
            UPDATE topic_progress
            SET attempt_count = attempt_count + 1,
                correct_count = correct_count + ?
            WHERE topic = ?
            """,
            (1 if is_correct else 0, topic),
        )
        if is_correct:
            conn.execute("UPDATE user_stats SET daily_solved = daily_solved + 1 WHERE id = 1")
            # 同步推进家长布置的相关任务
            conn.execute(
                """
                UPDATE parent_missions
                SET current_count = MIN(target_count, current_count + 1),
                    completed = CASE WHEN current_count + 1 >= target_count THEN 1 ELSE completed END
                WHERE completed = 0 AND (topic = 'all' OR topic = ?)
                """,
                (topic,),
            )


def get_topic_progress() -> dict:
    with get_conn() as conn:
        rows = conn.execute("SELECT topic, correct_count, attempt_count FROM topic_progress").fetchall()
    return {
        row[0]: {"correct": row[1], "attempts": row[2]}
        for row in rows
    }


def log_mistake(topic, lang, prompt, latex_expr, correct_answer, user_answer, explanation):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO mistakes (topic, lang, prompt, latex_expr, correct_answer, user_answer, explanation, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (topic, lang, prompt, latex_expr, str(correct_answer), str(user_answer), explanation,
             datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def get_unresolved_mistakes():
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM mistakes WHERE resolved = 0 ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def mark_mistake_resolved(mistake_id: int):
    with get_conn() as conn:
        conn.execute("UPDATE mistakes SET resolved = 1 WHERE id = ?", (mistake_id,))


# ==========================================
# 求助系统 (SOS Parent)
# ==========================================
def create_help_request(topic: str, lang: str, prompt: str, latex_expr: str, correct_answer: str, explanation: str, student_note: str):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO help_requests (topic, lang, prompt, latex_expr, correct_answer, explanation, student_note, status, student_seen, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'open', 1, ?)
            """,
            (topic, lang, prompt, latex_expr, str(correct_answer), explanation, student_note.strip(),
             datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def get_help_requests(status: str = None) -> list[dict]:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        if status:
            rows = conn.execute("SELECT * FROM help_requests WHERE status = ? ORDER BY id DESC", (status,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM help_requests ORDER BY id DESC LIMIT 30").fetchall()
    return [dict(r) for r in rows]


def resolve_help_request(req_id: int, parent_reply: str, bonus_xp: int = 15):
    with get_conn() as conn:
        conn.execute(
            "UPDATE help_requests SET status = 'resolved', parent_reply = ?, student_seen = 0 WHERE id = ?",
            (parent_reply.strip(), req_id),
        )
    if bonus_xp > 0:
        add_xp(bonus_xp, coins=5)


def mark_sos_replies_seen():
    with get_conn() as conn:
        conn.execute("UPDATE help_requests SET student_seen = 1 WHERE status = 'resolved'")


# ==========================================
# 家长布置任务系统 (Missions Parentales)
# ==========================================
def create_parent_mission(title: str, topic: str, target_count: int, reward_xp: int, reward_note: str):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO parent_missions (title, topic, target_count, current_count, reward_xp, reward_note, completed, claimed, created_at)
            VALUES (?, ?, ?, 0, ?, ?, 0, 0, ?)
            """,
            (title.strip(), topic, max(1, target_count), max(10, reward_xp), reward_note.strip(),
             datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def get_parent_missions(include_claimed: bool = False) -> list[dict]:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        if include_claimed:
            rows = conn.execute("SELECT * FROM parent_missions ORDER BY id DESC LIMIT 20").fetchall()
        else:
            rows = conn.execute("SELECT * FROM parent_missions WHERE claimed = 0 ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def claim_parent_mission(mission_id: int) -> dict | None:
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM parent_missions WHERE id = ? AND completed = 1 AND claimed = 0", (mission_id,)).fetchone()
        if not row:
            return None
        conn.execute("UPDATE parent_missions SET claimed = 1 WHERE id = ?", (mission_id,))
        m = dict(row)
    add_xp(m["reward_xp"], coins=10)
    return m


def delete_parent_mission(mission_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM parent_missions WHERE id = ?", (mission_id,))

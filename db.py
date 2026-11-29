import sqlite3
from datetime import date, datetime

DB_PATH = "lfa_math.db"


def get_conn():
    return sqlite3.connect(DB_PATH)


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
                blitz_best INTEGER DEFAULT 0
            )
        """)
        _ensure_column(conn, "user_stats", "best_combo", "INTEGER DEFAULT 0")
        _ensure_column(conn, "user_stats", "blitz_best", "INTEGER DEFAULT 0")
        conn.execute(
            "INSERT OR IGNORE INTO user_stats (id, xp, streak, last_active, best_combo, blitz_best) VALUES (1, 0, 0, '', 0, 0)"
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


def get_stats():
    with get_conn() as conn:
        row = conn.execute(
            "SELECT xp, streak, last_active, best_combo, blitz_best FROM user_stats WHERE id = 1"
        ).fetchone()
        pending_mistakes = conn.execute(
            "SELECT COUNT(*) FROM mistakes WHERE resolved = 0"
        ).fetchone()[0]
    return {
        "xp": row[0],
        "streak": row[1],
        "last_active": row[2],
        "best_combo": row[3] or 0,
        "blitz_best": row[4] or 0,
        "pending_mistakes": pending_mistakes,
    }


def add_xp(points: int):
    today = date.today().isoformat()
    with get_conn() as conn:
        xp, streak, last_active = conn.execute(
            "SELECT xp, streak, last_active FROM user_stats WHERE id = 1"
        ).fetchone()

        if last_active != today:
            if last_active:
                delta = (date.today() - date.fromisoformat(last_active)).days
                streak = streak + 1 if delta == 1 else 1
            else:
                streak = 1

        conn.execute(
            "UPDATE user_stats SET xp = ?, streak = ?, last_active = ? WHERE id = 1",
            (xp + points, streak, today),
        )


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

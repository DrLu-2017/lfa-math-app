import sqlite3
from datetime import date, datetime

DB_PATH = "lfa_math.db"


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_stats (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                xp INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                last_active TEXT DEFAULT ''
            )
        """)
        conn.execute("INSERT OR IGNORE INTO user_stats (id, xp, streak, last_active) VALUES (1, 0, 0, '')")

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


def get_stats():
    with get_conn() as conn:
        row = conn.execute("SELECT xp, streak, last_active FROM user_stats WHERE id = 1").fetchone()
        pending_mistakes = conn.execute("SELECT COUNT(*) FROM mistakes WHERE resolved = 0").fetchone()[0]
    return {"xp": row[0], "streak": row[1], "last_active": row[2], "pending_mistakes": pending_mistakes}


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

import json, os, sqlite3
from datetime import datetime, timedelta


class Storage:
    def __init__(self, path="data.sqlite3"):
        self.path = path
        self.c = sqlite3.connect(path)
        self.c.execute("""CREATE TABLE IF NOT EXISTS users (
            uid INTEGER PRIMARY KEY,
            username TEXT,
            answers TEXT,
            report TEXT,
            top_blocks TEXT,
            created_at TEXT,
            reminded INTEGER DEFAULT 0
        )""")
        self.c.commit()

    def save_answers(self, uid, username, answers):
        self.c.execute(
            "INSERT OR REPLACE INTO users (uid, username, answers, created_at) VALUES (?,?,?,?)",
            (uid, username, json.dumps(answers, ensure_ascii=False), datetime.now().isoformat()),
        )
        self.c.commit()

    def save_report(self, uid, report, top_blocks):
        self.c.execute(
            "UPDATE users SET report=?, top_blocks=? WHERE uid=?",
            (report, json.dumps(top_blocks, ensure_ascii=False), uid),
        )
        self.c.commit()

    def get(self, uid):
        self.c.row_factory = sqlite3.Row
        row = self.c.execute("SELECT * FROM users WHERE uid=?", (uid,)).fetchone()
        return dict(row) if row else None

    def due_for_reminder(self, hours=24):
        self.c.row_factory = sqlite3.Row
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        rows = self.c.execute(
            "SELECT * FROM users WHERE reminded=0 AND report IS NOT NULL AND created_at < ?",
            (cutoff,),
        ).fetchall()
        return [dict(r) for r in rows]

    def mark_reminded(self, uid):
        self.c.execute("UPDATE users SET reminded=1 WHERE uid=?", (uid,))
        self.c.commit()

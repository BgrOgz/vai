"""
SQLite async database setup using aiosqlite.
"""
import aiosqlite
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "isg_records.db"


async def get_db() -> aiosqlite.Connection:
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    """risk_records tablosunu oluştur (yoksa)."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS risk_records (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id       TEXT    NOT NULL DEFAULT 'default',
                site_id          TEXT    NOT NULL DEFAULT 'default',
                created_by       TEXT    NOT NULL DEFAULT 'isg_specialist',
                created_at       TEXT    NOT NULL DEFAULT (datetime('now')),
                job_activity_raw TEXT    NOT NULL,
                hazard_raw       TEXT    NOT NULL,
                job_activity_normalized TEXT NOT NULL,
                hazard_normalized       TEXT NOT NULL,
                work_context_json       TEXT DEFAULT '{}',
                severity         INTEGER NOT NULL,
                likelihood       INTEGER NOT NULL,
                risk_score       INTEGER NOT NULL,
                risk_category    TEXT    NOT NULL,
                controls_json    TEXT    DEFAULT '[]',
                confidence       REAL    DEFAULT 0.0,
                review_required  INTEGER DEFAULT 0,
                review_reason    TEXT    DEFAULT '[]',
                status           TEXT    DEFAULT 'draft'
            )
        """)
        await db.commit()

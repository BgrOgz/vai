"""
CRUD operations for risk_records table.
"""
import json
import aiosqlite
from models.schemas import SaveRiskRowRequest


async def save_record(db: aiosqlite.Connection, req: SaveRiskRowRequest) -> int:
    controls_json = json.dumps(
        [c.model_dump() for c in req.controls], ensure_ascii=False
    )
    work_context_json = json.dumps(req.work_context.model_dump(), ensure_ascii=False)
    review_reason_json = json.dumps(req.review_reason, ensure_ascii=False)

    cursor = await db.execute(
        """
        INSERT INTO risk_records (
            project_id, site_id, created_by,
            job_activity_raw, hazard_raw,
            job_activity_normalized, hazard_normalized,
            work_context_json, severity, likelihood, risk_score,
            risk_category, controls_json, confidence,
            review_required, review_reason, status
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            req.project_id, req.site_id, req.created_by,
            req.job_activity_raw, req.hazard_raw,
            req.job_activity_normalized, req.hazard_normalized,
            work_context_json, req.severity, req.likelihood, req.risk_score,
            req.risk_category.value, controls_json, req.confidence,
            int(req.review_required), review_reason_json, req.status.value,
        ),
    )
    await db.commit()
    return cursor.lastrowid


async def get_all_records(db: aiosqlite.Connection) -> list[dict]:
    async with db.execute(
        "SELECT * FROM risk_records ORDER BY created_at DESC"
    ) as cursor:
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_record_by_id(db: aiosqlite.Connection, record_id: int) -> dict | None:
    async with db.execute(
        "SELECT * FROM risk_records WHERE id = ?", (record_id,)
    ) as cursor:
        row = await cursor.fetchone()
        return dict(row) if row else None


async def search_records_by_activity(
    db: aiosqlite.Connection, activity_query: str
) -> list[dict]:
    """İş faaliyetine göre kayıtları ara."""
    kw = f"%{activity_query.lower()}%"
    async with db.execute(
        """SELECT * FROM risk_records
           WHERE LOWER(job_activity_normalized) LIKE ?
              OR LOWER(job_activity_raw) LIKE ?
           ORDER BY risk_score DESC LIMIT 5""",
        (kw, kw),
    ) as cursor:
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

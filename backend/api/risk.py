"""
Risk Entry API endpoints.
"""
import json
import aiosqlite
from fastapi import APIRouter, HTTPException
from models.schemas import (
    ExtractRiskRequest, ExtractRiskResponse,
    ScoreRiskRequest, ScoreRiskResponse,
    RetrieveControlsRequest, RetrieveControlsResponse,
    SaveRiskRowRequest, SaveRiskRowResponse,
)
from core.extractor import extract_risk_from_transcript
from core.scorer import calculate_risk
from core.retrieval import retrieve_controls
from db.database import DB_PATH
from db.crud import save_record, get_all_records

router = APIRouter(prefix="/api", tags=["risk"])


@router.post("/extract-risk-input", response_model=ExtractRiskResponse)
async def extract_risk_input(req: ExtractRiskRequest):
    """Türkçe ses transkripsiyonunu yapılandırılmış risk girdisine dönüştür."""
    try:
        result = await extract_risk_from_transcript(
            transcript=req.transcript,
            project_id=req.project_id,
            site_id=req.site_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/score-risk", response_model=ScoreRiskResponse)
async def score_risk(req: ScoreRiskRequest):
    """Deterministik kural motoruyla risk puanı hesapla."""
    return calculate_risk(
        job_activity_normalized=req.job_activity_normalized,
        hazard_normalized=req.hazard_normalized,
        work_context=req.work_context,
    )


@router.post("/retrieve-controls", response_model=RetrieveControlsResponse)
async def retrieve_controls_endpoint(req: RetrieveControlsRequest):
    """Kaynak tabanlı kontrol önlemlerini getir."""
    return retrieve_controls(
        job_activity_normalized=req.job_activity_normalized,
        hazard_normalized=req.hazard_normalized,
        work_context=req.work_context,
    )


@router.post("/save-risk-row", response_model=SaveRiskRowResponse)
async def save_risk_row(req: SaveRiskRowRequest):
    """Risk kaydını veritabanına kaydet."""
    # BUG FIX 3: async context manager ile bağlantı her koşulda güvenli kapatılır
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        record_id = await save_record(db, req)
        return SaveRiskRowResponse(
            id=record_id,
            message=f"Risk kaydı başarıyla oluşturuldu. ID: {record_id}",
        )


@router.get("/risk-records")
async def get_risk_records():
    """Tüm risk kayıtlarını listele."""
    # BUG FIX 3: async context manager ile bağlantı her koşulda güvenli kapatılır
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        records = await get_all_records(db)
        # controls_json alanını parse et
        for r in records:
            try:
                r["controls"] = json.loads(r.get("controls_json", "[]"))
                r["review_reason"] = json.loads(r.get("review_reason", "[]"))
                r["work_context"] = json.loads(r.get("work_context_json", "{}"))
            except Exception:
                pass
        return {"records": records, "total": len(records)}


@router.post("/full-risk-pipeline")
async def full_risk_pipeline(req: ExtractRiskRequest):
    """
    Tek çağrı ile tüm pipeline'ı çalıştır:
    Extract → Score → Retrieve Controls
    (Kaydetmez — kullanıcı onayı bekler)
    """
    # 1. Extract
    extracted = await extract_risk_from_transcript(
        transcript=req.transcript,
        project_id=req.project_id,
        site_id=req.site_id,
    )
    # 2. Score
    scored = calculate_risk(
        job_activity_normalized=extracted.job_activity_normalized,
        hazard_normalized=extracted.hazard_normalized,
        work_context=extracted.work_context,
    )
    # 3. Retrieve controls
    controls = retrieve_controls(
        job_activity_normalized=extracted.job_activity_normalized,
        hazard_normalized=extracted.hazard_normalized,
        work_context=extracted.work_context,
    )

    return {
        "extracted": extracted.model_dump(),
        "scored": scored.model_dump(),
        "controls": controls.model_dump(),
        "transcript": req.transcript,
    }

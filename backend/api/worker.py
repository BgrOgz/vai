"""
Worker Safety API endpoints.
"""
import json
import aiosqlite
from fastapi import APIRouter, Query, HTTPException
from models.schemas import JobPrecautionsResponse, WorkContext
from core.retrieval import retrieve_controls
from db.database import DB_PATH
from db.crud import search_records_by_activity

router = APIRouter(prefix="/api", tags=["worker"])


@router.get("/job-precautions", response_model=JobPrecautionsResponse)
async def get_job_precautions(
    activity: str = Query(..., description="İşçinin yapacağı iş tanımı"),
):
    """
    İşçinin iş tanımına göre risk kayıtlarını ara ve önlemleri döndür.
    Önce DB'de arar, bulamazsa retrieval engine'i kullanır.
    """
    # BUG FIX 3: async context manager ile bağlantı her koşulda güvenli kapatılır
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        # 1. DB'de ara
        db_records = await search_records_by_activity(db, activity)

        main_risks: list[str] = []
        precautions: list[str] = []
        required_ppe: list[str] = []
        stop_work = False
        confidence = 0.5
        review_note = None

        if db_records:
            # DB'deki kayıtlardan özet çıkar
            for rec in db_records[:3]:
                if rec.get("hazard_normalized"):
                    main_risks.append(rec["hazard_normalized"])

                try:
                    controls = json.loads(rec.get("controls_json", "[]"))
                    for ctrl in controls:
                        text = ctrl.get("text", "")
                        ctype = ctrl.get("type", "")
                        if ctype == "ppe":
                            required_ppe.append(text)
                        else:
                            precautions.append(text)
                except Exception:
                    pass

                if rec.get("risk_score", 0) >= 15:
                    stop_work = True
                    review_note = "Yüksek risk skoru nedeniyle işe başlamadan önce yetkili İSG uzmanı ile teyit edin."

            confidence = min(0.90, 0.60 + len(db_records) * 0.10)

        else:
            # DB'de kayıt yoksa retrieval engine'i kullan
            ctx = _infer_context_from_activity(activity)
            result = retrieve_controls(
                job_activity_normalized=activity,
                hazard_normalized=_infer_hazard(activity, ctx),
                work_context=ctx,
            )
            precautions = [c.text for c in result.controls if c.type.value != "ppe"]
            required_ppe = [c.text for c in result.controls if c.type.value == "ppe"]
            main_risks = [_infer_hazard(activity, ctx)]
            confidence = result.confidence * 0.8  # DB bulunmadığı için azalt
            review_note = "Bu faaliyet için kayıtlı risk analizi bulunamadı. Yetkili İSG uzmanına danışın."

        # Dedupe
        main_risks = list(dict.fromkeys(main_risks))[:3]
        precautions = list(dict.fromkeys(precautions))[:7]
        required_ppe = list(dict.fromkeys(required_ppe))[:5]

        if not precautions:
            precautions = ["Çalışmaya başlamadan önce yetkili İSG uzmanına danışın."]

        return JobPrecautionsResponse(
            job_activity=activity,
            main_risks=main_risks or ["Belirtilmemiş"],
            precautions=precautions,
            required_ppe=required_ppe,
            stop_work=stop_work,
            confidence=round(confidence, 2),
            review_note=review_note,
        )


def _infer_context_from_activity(activity: str) -> WorkContext:
    a = activity.lower()
    return WorkContext(
        height_work=any(k in a for k in ["height", "roof", "scaffold", "fall", "çatı", "yüksek"]),
        electrical=any(k in a for k in ["electrical", "electric", "circuit", "elektrik"]),
        hot_work=any(k in a for k in ["welding", "cutting", "kaynak", "sıcak"]),
        confined_space=any(k in a for k in ["confined", "tank", "kapalı"]),
        lifting=any(k in a for k in ["lifting", "crane", "vinç", "kaldırma"]),
        excavation=any(k in a for k in ["excavation", "trench", "kazı"]),
        environment="outdoor",
    )


def _infer_hazard(activity: str, ctx: WorkContext) -> str:
    if ctx.height_work:
        return "fall from height"
    if ctx.electrical:
        return "electric shock"
    if ctx.excavation:
        return "cave-in"
    if ctx.lifting:
        return "struck by falling object"
    if ctx.hot_work:
        return "fire or burn"
    return "general injury"

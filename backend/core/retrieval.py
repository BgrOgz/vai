"""
Kaynak dokümanlardan (isg_controls.json) keyword eşleme ile kontrol önlemlerini döndürür.
"""
import json
from pathlib import Path
from models.schemas import WorkContext, ControlAction, ControlType, RetrieveControlsResponse

_SOURCES_PATH = Path(__file__).parent.parent.parent / "sources" / "isg_controls.json"
_controls_cache: list[dict] | None = None


def _load_controls() -> list[dict]:
    global _controls_cache
    if _controls_cache is None:
        # BUG FIX 9: Eksik dosya için açıklayıcı hata mesajı
        if not _SOURCES_PATH.exists():
            raise FileNotFoundError(
                f"Kontrol veritabanı bulunamadı: {_SOURCES_PATH}. "
                "'sources/isg_controls.json' dosyasının var olduğundan emin olun."
            )
        with open(_SOURCES_PATH, "r", encoding="utf-8") as f:
            _controls_cache = json.load(f)
    return _controls_cache


def retrieve_controls(
    job_activity_normalized: str,
    hazard_normalized: str,
    work_context: WorkContext,
) -> RetrieveControlsResponse:
    controls_db = _load_controls()
    activity_lower = job_activity_normalized.lower()
    hazard_lower = hazard_normalized.lower()
    
    # Work context flaglerini tag setine dönüştür
    ctx_tags: set[str] = set()
    ctx_dict = work_context.model_dump()
    ctx_mapping = {
        "height_work":    "working_at_height",
        "electrical":     "electrical",
        "hot_work":       "hot_work",
        "confined_space": "confined_space",
        "lifting":        "lifting",
        "excavation":     "excavation",
    }
    for flag, tag in ctx_mapping.items():
        if ctx_dict.get(flag):
            ctx_tags.add(tag)

    # Hazard/activity keyword → tag eşleme
    keyword_tags = {
        "fall":           "working_at_height",
        "height":         "working_at_height",
        "electrical":     "electrical",
        "electric":       "electrical",
        "welding":        "welding",
        "excavation":     "excavation",
        "cave":           "excavation",
        "lifting":        "lifting",
        "crane":          "lifting",
        "scaffolding":    "scaffolding",
        "confined":       "confined_space",
        "fire":           "fire",
        "explosion":      "fire",
        "slip":           "slip_trip",
        "trip":           "slip_trip",
        "burn":           "hot_work",
    }
    for kw, tag in keyword_tags.items():
        if kw in hazard_lower or kw in activity_lower:
            ctx_tags.add(tag)

    if not ctx_tags:
        ctx_tags.add("general")

    # Eşleşen kontrol önlemlerini bul (puan tabanlı sıralama)
    scored: list[tuple[int, dict]] = []
    for ctrl in controls_db:
        ctrl_tags = set(ctrl.get("tags", []))
        overlap = len(ctx_tags & ctrl_tags)
        if overlap > 0:
            scored.append((overlap, ctrl))

    # En iyi 6 tanesini al
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [item for _, item in scored[:6]]

    if not top:
        # Fallback: genel önlemler
        top = [c for c in controls_db if "general" in c.get("tags", [])][:3]

    result = []
    for ctrl in top:
        result.append(ControlAction(
            text=ctrl["text"],
            type=ControlType(ctrl.get("type", "administrative")),
            source_refs=[ctrl.get("id", "unknown")],
        ))

    confidence = min(0.95, 0.5 + len(result) * 0.08)

    return RetrieveControlsResponse(
        controls=result,
        confidence=round(confidence, 2),
    )

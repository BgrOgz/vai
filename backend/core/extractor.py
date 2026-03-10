"""
Groq LLM kullanarak ham Türkçe transkripti yapılandırılmış risk girdisine dönüştürür.
"""
import json
import logging
from groq import AsyncGroq
from config import get_settings
from models.schemas import WorkContext, ExtractRiskResponse

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert in occupational health and safety (OHS/ISG).
Your task is to extract structured risk information from a Turkish speech transcript.

Return a JSON object with these exact fields:
{
  "job_activity_normalized": "short English description of the job activity",
  "hazard_normalized": "short English description of the main hazard",
  "work_context": {
    "height_work": true/false,
    "electrical": true/false,
    "hot_work": true/false,
    "confined_space": true/false,
    "lifting": true/false,
    "excavation": true/false,
    "environment": "indoor" or "outdoor" or "unknown"
  },
  "confidence": 0.0 to 1.0
}

Rules:
- Extract the MOST CRITICAL hazard if there are multiple
- height_work = true if any work above 2 meters is implied
- electrical = true if live circuits or electrical panels are involved
- hot_work = true if welding, cutting, or open flames are involved
- confined_space = true if pits, tanks, or enclosed areas are mentioned
- lifting = true if cranes, hoists, or heavy material handling is mentioned
- excavation = true if trenching or earthwork is involved
- Be concise. No extra explanation. Return ONLY the JSON."""


async def extract_risk_from_transcript(
    transcript: str,
    project_id: str = "default",
    site_id: str = "default",
) -> ExtractRiskResponse:
    settings = get_settings()
    
    # Groq API key yoksa mock response döndür
    if not settings.groq_api_key or settings.groq_api_key == "your_groq_api_key_here":
        return _mock_extraction(transcript)

    # BUG FIX 1: Groq → AsyncGroq kullanılarak await ile çağrılıyor
    client = AsyncGroq(api_key=settings.groq_api_key)

    response = await client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Transcript: {transcript}"},
        ],
        temperature=0.1,
        max_tokens=512,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content

    # BUG FIX 8: LLM parse hatalarını logla, sessizce maskeleme
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, ValueError) as exc:
        logger.error("LLM yanıtı JSON olarak ayrıştırılamadı: %s | Ham yanıt: %s", exc, raw)
        return _mock_extraction(transcript)

    try:
        return ExtractRiskResponse(
            job_activity_normalized=data.get("job_activity_normalized", "unspecified activity"),
            hazard_normalized=data.get("hazard_normalized", "unspecified hazard"),
            work_context=WorkContext(**data.get("work_context", {})),
            confidence=float(data.get("confidence", 0.75)),
        )
    except Exception as exc:
        logger.error("ExtractRiskResponse oluşturulamadı: %s | Veri: %s", exc, data)
        return _mock_extraction(transcript)


def _mock_extraction(transcript: str) -> ExtractRiskResponse:
    """API key yokken basit keyword tabanlı fallback."""
    t = transcript.lower()
    ctx = WorkContext()
    
    if any(k in t for k in ["çatı", "yüksek", "platform", "iskele", "merdiven"]):
        ctx.height_work = True
        ctx.environment = "outdoor"
    if any(k in t for k in ["elektrik", "pano", "kablo", "gerilim"]):
        ctx.electrical = True
    if any(k in t for k in ["kaynak", "alev", "sıcak"]):
        ctx.hot_work = True
    if any(k in t for k in ["kapalı alan", "baca", "tank", "kuyu"]):
        ctx.confined_space = True
    if any(k in t for k in ["vinç", "kaldırma", "yük"]):
        ctx.lifting = True
    if any(k in t for k in ["kazı", "hendek", "toprak", "zemin"]):
        ctx.excavation = True

    # Basit aktivite çıkarımı
    activity = "general construction work"
    if ctx.height_work:
        activity = "work at height"
    elif ctx.electrical:
        activity = "electrical installation work"
    elif ctx.excavation:
        activity = "excavation works"
    elif ctx.lifting:
        activity = "lifting operations"

    hazard = "fall from height" if ctx.height_work else \
             "electric shock" if ctx.electrical else \
             "cave-in" if ctx.excavation else \
             "struck by object" if ctx.lifting else \
             "general injury"

    return ExtractRiskResponse(
        job_activity_normalized=activity,
        hazard_normalized=hazard,
        work_context=ctx,
        confidence=0.6,
    )

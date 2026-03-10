"""
Deterministik risk puanlama motoru.
LLM kullanılmaz — kural tabanlı eşleme ile Severity, Likelihood ve Risk Score hesaplanır.

Severity × Likelihood = Risk Score
Risk Score eşikleri (PDF'den):
  1          → acceptable
  2-6        → acceptable_review
  8-12       → tolerable_periodic (ALARP)
  15-24      → tolerable_continuous (BUG FIX 4: 25 intolerable olduğundan üst sınır 24)
  25         → intolerable
"""
from models.schemas import WorkContext, RiskCategory, ScoreRiskResponse

# ─────────────────────────────────────────────
# Keyword eşleme tabloları
# ─────────────────────────────────────────────

# hazard → (severity, likelihood)
HAZARD_RULES: dict[str, tuple[int, int]] = {
    # Yüksekten düşme
    "fall from height":         (5, 3),
    "falling from height":      (5, 3),
    "fall":                     (4, 3),
    "yüksekten düşme":          (5, 3),
    # Elektrik
    "electrocution":            (5, 2),
    "electric shock":           (5, 2),
    "live circuit":             (5, 2),
    "electrical":               (5, 2),
    "canlı elektrik":           (5, 2),
    # Zemin / kazı
    "cave-in":                  (5, 2),
    "collapse":                 (5, 2),
    "excavation":               (4, 2),
    "göçük":                    (5, 2),
    "kazı":                     (4, 2),
    # Yangın / patlama
    "fire":                     (5, 2),
    "explosion":                (5, 2),
    "patlama":                  (5, 2),
    "yangın":                   (5, 2),
    # Kaldırma / vinç
    "struck by":                (4, 3),
    "falling object":           (4, 3),
    "lifting":                  (4, 2),
    "crane":                    (4, 2),
    "vinç":                     (4, 2),
    # Kesici / delici
    "puncture":                 (3, 3),
    "cut":                      (3, 3),
    "sharp":                    (2, 4),
    "kesik":                    (3, 3),
    # Kayma / takılma
    "slip":                     (2, 4),
    "trip":                     (2, 4),
    "kayma":                    (2, 4),
    # Kimyasal / boğulma
    "asphyxiation":             (5, 2),
    "toxic":                    (4, 2),
    "chemical":                 (3, 2),
    "kimyasal":                 (3, 2),
    # Sıcak iş / yanık
    "burn":                     (3, 3),
    "welding":                  (3, 3),
    "kaynak":                   (3, 3),
    "sıcak iş":                 (3, 3),
    # Malzeme düşmesi
    "falling material":         (4, 3),
    "malzeme düşmesi":          (4, 3),
    # Genel
    "injury":                   (2, 3),
    "accident":                 (3, 3),
}

# work_context flag → (severity_boost, likelihood_boost)
CONTEXT_BOOSTS: dict[str, tuple[int, int]] = {
    "height_work":    (1, 1),
    "electrical":     (1, 0),
    "hot_work":       (0, 1),
    "confined_space": (1, 1),
    "lifting":        (0, 1),
    "excavation":     (1, 0),
}

# Kritik iş türleri → her zaman review gerektirir
REVIEW_REQUIRED_FLAGS = {
    "height_work", "electrical", "confined_space", "hot_work"
}
REVIEW_REQUIRED_HAZARDS = {
    "fall from height", "electrocution", "electric shock",
    "explosion", "fire", "asphyxiation", "cave-in", "collapse"
}


# ─────────────────────────────────────────────
# Risk kategori eşiği
# ─────────────────────────────────────────────

# BUG FIX 4: Skor eşikleri PDF ile hizalandı.
# Maksimum skor = 5×5 = 25. 25 'intolerable', 15-24 arası 'tolerable_continuous'.
def score_to_category(score: int) -> RiskCategory:
    if score == 1:
        return RiskCategory.acceptable
    elif score <= 6:
        return RiskCategory.acceptable_review
    elif score <= 12:
        return RiskCategory.tolerable_periodic
    elif score <= 24:
        return RiskCategory.tolerable_continuous
    else:  # 25 (5x5 maksimum)
        return RiskCategory.intolerable


# ─────────────────────────────────────────────
# Ana fonksiyon
# ─────────────────────────────────────────────

def calculate_risk(
    job_activity_normalized: str,
    hazard_normalized: str,
    work_context: WorkContext,
) -> ScoreRiskResponse:
    hazard_lower = hazard_normalized.lower()
    activity_lower = job_activity_normalized.lower()

    # 1. Hazard tablosundan başlangıç skorunu bul
    base_severity, base_likelihood = 2, 2  # default: low
    for keyword, (s, l) in HAZARD_RULES.items():
        if keyword in hazard_lower or keyword in activity_lower:
            if s > base_severity or l > base_likelihood:
                base_severity, base_likelihood = s, l

    # 2. Context boost uygula
    ctx_dict = work_context.model_dump()
    for flag, (s_boost, l_boost) in CONTEXT_BOOSTS.items():
        if ctx_dict.get(flag):
            base_severity = min(5, base_severity + s_boost)
            base_likelihood = min(5, base_likelihood + l_boost)

    severity = base_severity
    likelihood = base_likelihood
    risk_score = severity * likelihood
    risk_category = score_to_category(risk_score)

    # 3. Review required kontrolü
    review_reasons: list[str] = []
    for flag in REVIEW_REQUIRED_FLAGS:
        if ctx_dict.get(flag):
            review_reasons.append(flag)
    for kw in REVIEW_REQUIRED_HAZARDS:
        if kw in hazard_lower:
            review_reasons.append("fatal_potential_hazard")
            break
    if risk_score >= 15:
        review_reasons.append("high_risk_score")

    return ScoreRiskResponse(
        severity=severity,
        likelihood=likelihood,
        risk_score=risk_score,
        risk_category=risk_category,
        review_required=len(review_reasons) > 0,
        review_reason=list(set(review_reasons)),
    )

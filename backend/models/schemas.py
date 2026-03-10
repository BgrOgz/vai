from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


# ─────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────

class RiskCategory(str, Enum):
    acceptable = "acceptable"
    acceptable_review = "acceptable_review"
    tolerable_periodic = "tolerable_periodic"
    tolerable_continuous = "tolerable_continuous"
    intolerable = "intolerable"


class ControlType(str, Enum):
    elimination = "elimination"
    engineering = "engineering"
    administrative = "administrative"
    ppe = "ppe"


class RecordStatus(str, Enum):
    draft = "draft"
    approved = "approved"
    rejected = "rejected"


# ─────────────────────────────────────────────
# Sub-models
# ─────────────────────────────────────────────

class WorkContext(BaseModel):
    height_work: bool = False
    electrical: bool = False
    hot_work: bool = False
    confined_space: bool = False
    lifting: bool = False
    excavation: bool = False
    environment: str = "unknown"  # indoor | outdoor | unknown


class ControlAction(BaseModel):
    text: str
    type: ControlType
    # BUG FIX 7: Mutable default yerine Field(default_factory=list) kullan
    source_refs: List[str] = Field(default_factory=list)


# ─────────────────────────────────────────────
# Extract Risk Input
# ─────────────────────────────────────────────

class ExtractRiskRequest(BaseModel):
    transcript: str = Field(..., description="Ham ses transkripsiyonu")
    project_id: str = "default"
    site_id: str = "default"
    user_role: str = "isg_specialist"

class ExtractRiskResponse(BaseModel):
    job_activity_normalized: str
    hazard_normalized: str
    work_context: WorkContext
    confidence: float


# ─────────────────────────────────────────────
# Score Risk
# ─────────────────────────────────────────────

class ScoreRiskRequest(BaseModel):
    job_activity_normalized: str
    hazard_normalized: str
    work_context: WorkContext = WorkContext()

class ScoreRiskResponse(BaseModel):
    severity: int = Field(..., ge=1, le=5)
    likelihood: int = Field(..., ge=1, le=5)
    risk_score: int
    risk_category: RiskCategory
    review_required: bool
    review_reason: List[str] = []


# ─────────────────────────────────────────────
# Retrieve Controls
# ─────────────────────────────────────────────

class RetrieveControlsRequest(BaseModel):
    job_activity_normalized: str
    hazard_normalized: str
    work_context: WorkContext = WorkContext()

class RetrieveControlsResponse(BaseModel):
    controls: List[ControlAction]
    confidence: float


# ─────────────────────────────────────────────
# Save Risk Row
# ─────────────────────────────────────────────

class SaveRiskRowRequest(BaseModel):
    project_id: str = "default"
    site_id: str = "default"
    created_by: str = "isg_specialist"
    job_activity_raw: str
    hazard_raw: str
    job_activity_normalized: str
    hazard_normalized: str
    work_context: WorkContext = WorkContext()
    severity: int
    likelihood: int
    risk_score: int
    risk_category: RiskCategory
    controls: List[ControlAction] = []
    confidence: float = 0.0
    review_required: bool = False
    review_reason: List[str] = []
    status: RecordStatus = RecordStatus.draft


class SaveRiskRowResponse(BaseModel):
    id: int
    message: str


# ─────────────────────────────────────────────
# Job Precautions (Worker Safety)
# ─────────────────────────────────────────────

class JobPrecautionsResponse(BaseModel):
    job_activity: str
    main_risks: List[str]
    precautions: List[str]
    required_ppe: List[str]
    stop_work: bool
    confidence: float
    review_note: Optional[str] = None


# ─────────────────────────────────────────────
# Risk Record (DB output)
# ─────────────────────────────────────────────

class RiskRecordOut(BaseModel):
    id: int
    project_id: str
    site_id: str
    created_by: str
    created_at: str
    job_activity_raw: str
    hazard_raw: str
    job_activity_normalized: str
    hazard_normalized: str
    severity: int
    likelihood: int
    risk_score: int
    risk_category: str
    controls_json: str
    confidence: float
    review_required: bool
    review_reason: str
    status: str

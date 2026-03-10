# Veri Modeli

## 1. Risk Record

```json
{
  "id": "uuid",
  "project_id": "string",
  "site_id": "string",
  "created_by": "user_id",
  "created_at": "datetime",
  "job_activity_raw": "string",
  "hazard_raw": "string",
  "job_activity_normalized": "string",
  "hazard_normalized": "string",
  "work_context": {
    "height_work": false,
    "electrical": false,
    "hot_work": false,
    "confined_space": false,
    "lifting": false,
    "excavation": false,
    "environment": "indoor|outdoor|unknown"
  },
  "severity": 1,
  "likelihood": 1,
  "risk_score": 1,
  "risk_category": "low|medium|high|extreme",
  "controls": [
    {
      "text": "string",
      "type": "elimination|engineering|administrative|ppe",
      "source_refs": ["source_id_1"]
    }
  ],
  "confidence": 0.0,
  "review_required": true,
  "review_reason": ["low_confidence"],
  "status": "draft|approved|rejected"
}
```

## 2. Source Document
```json
{
  "id": "uuid",
  "title": "string",
  "type": "procedure|risk_assessment|toolbox|method_statement|regulation_summary",
  "version": "string",
  "effective_date": "date",
  "tags": ["working_at_height", "electrical"],
  "status": "active|inactive|archived"
}
```

## 3. Audit Log
```json
{
  "id": "uuid",
  "event_type": "risk_created|risk_updated|risk_approved|assistant_called|tool_called",
  "actor_id": "string",
  "record_id": "string",
  "timestamp": "datetime",
  "details": {
    "assistant_name": "string",
    "tool_name": "string",
    "prompt_version": "string"
  }
}
```

## 4. Job Precaution Response
```json
{
  "job_activity": "string",
  "matched_records": ["risk_record_id_1"],
  "main_risks": ["string"],
  "precautions": ["string"],
  "required_ppe": ["helmet", "gloves"],
  "stop_work": false,
  "confidence": 0.0,
  "review_note": "string"
}
```

## 5. API Taslakları

### POST /extract-risk-input

**Request**
```json
{
  "transcript": "Çatı kenarında panel montajı yapacağız, düşme riski var.",
  "project_id": "p1",
  "site_id": "s1",
  "user_role": "isg_specialist"
}
```

**Response**
```json
{
  "job_activity_normalized": "roof edge panel installation",
  "hazard_normalized": "fall from height",
  "work_context": {
    "height_work": true,
    "electrical": false,
    "hot_work": false,
    "confined_space": false,
    "lifting": false,
    "excavation": false,
    "environment": "outdoor"
  },
  "confidence": 0.91
}
```

### POST /score-risk

**Request**
```json
{
  "job_activity_normalized": "roof edge panel installation",
  "hazard_normalized": "fall from height",
  "work_context": {
    "height_work": true
  }
}
```

**Response**
```json
{
  "severity": 5,
  "likelihood": 4,
  "risk_score": 20,
  "risk_category": "extreme",
  "review_required": true,
  "review_reason": ["fatal_potential"]
}
```

### POST /retrieve-controls

**Request**
```json
{
  "job_activity_normalized": "roof edge panel installation",
  "hazard_normalized": "fall from height",
  "work_context": {
    "height_work": true
  }
}
```

**Response**
```json
{
  "controls": [
    {
      "text": "Kenar koruma sistemi kurulmadan çalışma başlatılmamalıdır.",
      "type": "engineering",
      "source_refs": ["src_101"]
    },
    {
      "text": "Tam vücut emniyet kemeri ve yaşam hattı kullanılmalıdır.",
      "type": "ppe",
      "source_refs": ["src_102"]
    }
  ],
  "confidence": 0.88
}
```

### GET /job-precautions

**Response**
```json
{
  "job_activity": "roof edge panel installation",
  "main_risks": [
    "yüksekten düşme",
    "malzeme düşmesi"
  ],
  "precautions": [
    "Kenar koruma kurulmadan işe başlamayın.",
    "Emniyet kemeri ve yaşam hattı kullanın.",
    "Alt bölgeyi bariyerle ayırın."
  ],
  "required_ppe": [
    "baret",
    "tam vücut kemeri",
    "kaymaz ayakkabı"
  ],
  "stop_work": true,
  "confidence": 0.9
}
```

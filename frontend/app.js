// ─────────────────────────────────────────────────────────
// Configuration
// ─────────────────────────────────────────────────────────
const API_BASE = "http://localhost:8000";

// ─────────────────────────────────────────────────────────
// State
// ─────────────────────────────────────────────────────────
let currentPipelineResult = null;
let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;
let currentRecordingTarget = null; // 'risk' | 'worker'

// ─────────────────────────────────────────────────────────
// Tab switching
// ─────────────────────────────────────────────────────────
// BUG FIX 5: Implicit global `event` yerine explicit parametre — Firefox ve strict mode uyumlu
function switchTab(name, event) {
    document.querySelectorAll(".tab-content").forEach(el => el.classList.add("hidden"));
    document.querySelectorAll(".tab-btn").forEach(el => el.classList.remove("active"));
    document.getElementById(`tab-${name}`).classList.remove("hidden");
    document.getElementById(`tab-${name}`).classList.add("active");
    event.target.classList.add("active");

    if (name === "records") loadRecords();
}

// ─────────────────────────────────────────────────────────
// Health check
// ─────────────────────────────────────────────────────────
async function checkHealth() {
    const badge = document.getElementById("api-status");
    try {
        const res = await fetch(`${API_BASE}/health`);
        if (res.ok) {
            badge.textContent = "✓ API Bağlı";
            badge.className = "api-badge ok";
        } else {
            throw new Error();
        }
    } catch {
        badge.textContent = "✗ API Bağlantı Yok";
        badge.className = "api-badge error";
    }
}

// ─────────────────────────────────────────────────────────
// Audio recording
// ─────────────────────────────────────────────────────────
async function toggleRecord(target) {
    if (isRecording && currentRecordingTarget === target) {
        stopRecording();
    } else {
        if (isRecording) stopRecording();
        await startRecording(target);
    }
}

async function startRecording(target) {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];
        currentRecordingTarget = target;

        mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
        mediaRecorder.onstop = () => {
            stream.getTracks().forEach(t => t.stop());
            handleRecordingComplete(target);
        };

        mediaRecorder.start();
        isRecording = true;

        const btn = document.getElementById(`mic-${target}`);
        const status = document.getElementById(`rec-status-${target}`);
        btn.classList.add("recording");
        status.textContent = "🔴 Kaydediliyor… durdurmak için tıklayın";
        status.classList.add("recording");
    } catch (err) {
        showAlert("Mikrofon erişimi reddedildi veya tarayıcı desteklemiyor. Manuel giriş kullanın.", "warning");
    }
}

function stopRecording() {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        isRecording = false;
        const btn = document.getElementById(`mic-${currentRecordingTarget}`);
        const status = document.getElementById(`rec-status-${currentRecordingTarget}`);
        btn.classList.remove("recording");
        status.textContent = "Ses işleniyor…";
        status.classList.remove("recording");
    }
}

async function handleRecordingComplete(target) {
    const status = document.getElementById(`rec-status-${target}`);
    status.textContent = "Ses işleniyor (STT)...";

    if (audioChunks.length === 0) {
        status.textContent = "Hata: Ses kaydedilemedi.";
        return;
    }

    const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
    const formData = new FormData();
    formData.append("file", audioBlob, "audio.webm");

    try {
        const res = await fetch(`${API_BASE}/api/transcribe`, {
            method: "POST",
            body: formData,
        });

        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();
        
        status.textContent = "✓ Ses başarıyla metne çevrildi.";

        if (target === "risk") {
            const input = document.getElementById("transcript-input");
            input.value = data.text;
            // Optionally auto-submit: submitRiskEntry();
        } else {
            const input = document.getElementById("worker-activity-input");
            input.value = data.text;
            // Optionally auto-submit: submitWorkerQuery();
        }
    } catch (err) {
        console.error("Transcription error:", err);
        status.textContent = "✗ Ses çevirisi başarısız oldu. Manuel giriş yapın.";
        if (target === "risk") {
            document.getElementById("transcript-input").focus();
        } else {
            document.getElementById("worker-activity-input").focus();
        }
    }
}

// ─────────────────────────────────────────────────────────
// Risk Entry
// ─────────────────────────────────────────────────────────
async function submitRiskEntry() {
    const transcript = document.getElementById("transcript-input").value.trim();
    if (!transcript) {
        showAlert("Lütfen bir transkript veya iş tanımı girin.", "warning");
        return;
    }

    showLoading(true);
    try {
        const res = await fetch(`${API_BASE}/api/full-risk-pipeline`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                transcript,
                project_id: "default",
                site_id: "default",
                user_role: "isg_specialist",
            }),
        });

        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();
        currentPipelineResult = { ...data, transcript };
        renderPreview(data);
    } catch (err) {
        showAlert(`Hata: ${err.message}`, "danger");
    } finally {
        showLoading(false);
    }
}

function renderPreview(data) {
    const { extracted, scored, controls } = data;
    const cat = scored.risk_category;
    const catLabels = {
        acceptable: "Kabul Edilebilir",
        acceptable_review: "Kabul Edilebilir (Gözden Geçir)",
        tolerable_periodic: "Tolere Edilebilir (Periyodik)",
        tolerable_continuous: "Tolere Edilebilir (Sürekli İzlem)",
        intolerable: "Kabul Edilemez",
    };

    const ctrlHTML = controls.controls.map(c => `
        <li class="ctrl-${c.type}">
            <span class="ctrl-tag">${typeLabel(c.type)}</span>${c.text}
        </li>
    `).join("");

    const reviewWarning = scored.review_required
        ? `<div class="alert warning" style="margin:12px 0">⚠️ Bu kayıt manuel insan onayı gerektiriyor: ${scored.review_reason.join(", ")}</div>`
        : "";

    const html = `
        <div class="preview-grid">
            <div class="preview-item full">
                <div class="label">Ham Transkript</div>
                <div class="value" style="font-size:13px;font-weight:400">${data.transcript}</div>
            </div>
            <div class="preview-item">
                <div class="label">İş Faaliyeti</div>
                <div class="value">${extracted.job_activity_normalized}</div>
            </div>
            <div class="preview-item">
                <div class="label">Hazard</div>
                <div class="value">${extracted.hazard_normalized}</div>
            </div>
            <div class="preview-item">
                <div class="label">Severity</div>
                <div class="value">${scored.severity} / 5</div>
            </div>
            <div class="preview-item">
                <div class="label">Likelihood</div>
                <div class="value">${scored.likelihood} / 5</div>
            </div>
            <div class="preview-item">
                <div class="label">Risk Puanı</div>
                <div class="value" style="font-size:24px">${scored.risk_score}</div>
            </div>
            <div class="preview-item">
                <div class="label">Risk Kategorisi</div>
                <div class="value"><span class="badge ${cat}">${catLabels[cat] || cat}</span></div>
            </div>
            <div class="preview-item">
                <div class="label">Güven Skoru</div>
                <div class="value">${Math.round(extracted.confidence * 100)}%</div>
            </div>
        </div>
        ${reviewWarning}
        <div class="preview-item full" style="background:var(--bg);padding:12px;border-radius:8px">
            <div class="label" style="margin-bottom:8px">Kontrol Önlemleri</div>
            <ul class="controls-list">${ctrlHTML}</ul>
        </div>
    `;

    document.getElementById("preview-content").innerHTML = html;
    document.getElementById("preview-card").classList.remove("hidden");
    document.getElementById("save-success").classList.add("hidden");
    document.getElementById("preview-card").scrollIntoView({ behavior: "smooth" });
}

function typeLabel(t) {
    return { engineering: "MÜH", ppe: "KKD", administrative: "İDR", elimination: "ELM" }[t] || t;
}

async function saveRecord() {
    if (!currentPipelineResult) return;
    const { extracted, scored, controls, transcript } = currentPipelineResult;

    showLoading(true);
    try {
        const payload = {
            project_id: "default",
            site_id: "default",
            created_by: "isg_specialist",
            job_activity_raw: transcript,
            // BUG FIX 6: hazard_raw tramskript değil gerçek hazard değeri olmalı
            hazard_raw: extracted.hazard_normalized,
            job_activity_normalized: extracted.job_activity_normalized,
            hazard_normalized: extracted.hazard_normalized,
            work_context: extracted.work_context,
            severity: scored.severity,
            likelihood: scored.likelihood,
            risk_score: scored.risk_score,
            risk_category: scored.risk_category,
            controls: controls.controls,
            confidence: extracted.confidence,
            review_required: scored.review_required,
            review_reason: scored.review_reason,
            status: "draft",
        };

        const res = await fetch(`${API_BASE}/api/save-risk-row`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        if (!res.ok) throw new Error(await res.text());
        const result = await res.json();

        document.getElementById("preview-card").classList.add("hidden");
        const successEl = document.getElementById("save-success");
        successEl.textContent = `✅ ${result.message}`;
        successEl.classList.remove("hidden");
        document.getElementById("transcript-input").value = "";
        currentPipelineResult = null;

    } catch (err) {
        showAlert(`Kayıt hatası: ${err.message}`, "danger");
    } finally {
        showLoading(false);
    }
}

function discardRecord() {
    currentPipelineResult = null;
    document.getElementById("preview-card").classList.add("hidden");
    document.getElementById("save-success").classList.add("hidden");
    document.getElementById("transcript-input").value = "";
}

// ─────────────────────────────────────────────────────────
// Worker Safety
// ─────────────────────────────────────────────────────────
async function submitWorkerQuery() {
    const activity = document.getElementById("worker-activity-input").value.trim();
    if (!activity) {
        showAlert("Lütfen yapacağınız işi girin.", "warning");
        return;
    }

    showLoading(true);
    try {
        const url = `${API_BASE}/api/job-precautions?activity=${encodeURIComponent(activity)}`;
        const res = await fetch(url);
        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();
        renderWorkerResult(data);
    } catch (err) {
        showAlert(`Hata: ${err.message}`, "danger");
    } finally {
        showLoading(false);
    }
}

function renderWorkerResult(data) {
    const stopHTML = data.stop_work
        ? `<div class="worker-stop">🛑 UYARI: Bu iş için yüksek risk tespit edildi. Yetkili İSG uzmanı onayı olmadan başlamayın!</div>`
        : "";

    const risksHTML = data.main_risks.map(r => `<li>${r}</li>`).join("");
    const precHTML = data.precautions.map(p => `<li>${p}</li>`).join("");
    const ppeHTML = data.required_ppe.length
        ? data.required_ppe.map(p => `<span class="ppe-tag">${p}</span>`).join("")
        : "<span class='ppe-tag'>Standart KKD (baret, yelek, ayakkabı)</span>";

    const reviewNote = data.review_note
        ? `<div class="alert warning" style="margin-top:12px">📋 ${data.review_note}</div>`
        : "";

    const confidenceColor = data.confidence > 0.75 ? "var(--success)" : data.confidence > 0.5 ? "var(--warning)" : "var(--danger)";

    const html = `
        ${stopHTML}
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px">
            <h2 style="margin:0">Güvenlik Önlemleri</h2>
            <span style="font-size:12px;color:${confidenceColor};font-weight:700">Güven: %${Math.round(data.confidence * 100)}</span>
        </div>
        <p style="color:var(--muted);font-size:13px;margin-bottom:12px">İş: <strong>${data.job_activity}</strong></p>

        <div style="margin-bottom:16px">
            <div class="label" style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);margin-bottom:6px">Ana Riskler</div>
            <ul style="padding-left:20px;font-size:14px">${risksHTML}</ul>
        </div>

        <div style="margin-bottom:16px">
            <div class="label" style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);margin-bottom:6px">Alınması Gereken Önlemler</div>
            <ul class="precaution-list">${precHTML}</ul>
        </div>

        <div>
            <div class="label" style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);margin-bottom:6px">Gerekli KKD</div>
            <div class="ppe-tags">${ppeHTML}</div>
        </div>
        ${reviewNote}
    `;

    const resultDiv = document.getElementById("worker-result");
    document.getElementById("worker-result-content").innerHTML = html;
    resultDiv.classList.remove("hidden");
    resultDiv.scrollIntoView({ behavior: "smooth" });
}

// ─────────────────────────────────────────────────────────
// Records
// ─────────────────────────────────────────────────────────
async function loadRecords() {
    const wrap = document.getElementById("records-table-wrap");
    wrap.innerHTML = `<div class="hint">Yükleniyor…</div>`;
    try {
        const res = await fetch(`${API_BASE}/api/risk-records`);
        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();

        if (data.total === 0) {
            wrap.innerHTML = `<p class="hint">Henüz kayıtlı risk yok. Risk Girişi sekmesinden kayıt oluşturun.</p>`;
            return;
        }

        const catLabels = {
            acceptable: "Kabul Edilebilir",
            acceptable_review: "Kabul E. (Gözden Geçir)",
            tolerable_periodic: "Tolere E. (Periyodik)",
            tolerable_continuous: "Tolere E. (Sürekli)",
            intolerable: "Kabul Edilemez",
        };

        const rows = data.records.map(r => `
            <tr>
                <td>${r.id}</td>
                <td title="${r.job_activity_normalized}">${r.job_activity_normalized}</td>
                <td title="${r.hazard_normalized}">${r.hazard_normalized}</td>
                <td>${r.severity}</td>
                <td>${r.likelihood}</td>
                <td><strong>${r.risk_score}</strong></td>
                <td><span class="badge ${r.risk_category}">${catLabels[r.risk_category] || r.risk_category}</span></td>
                <td>${r.review_required ? "⚠️ Evet" : "✓ Hayır"}</td>
                <td>${r.created_at ? r.created_at.substring(0, 16) : "-"}</td>
            </tr>
        `).join("");

        wrap.innerHTML = `
            <div style="overflow-x:auto">
            <table class="records-table">
                <thead>
                    <tr>
                        <th>#</th>
                        <th>İş Faaliyeti</th>
                        <th>Hazard</th>
                        <th>Srv</th>
                        <th>Lik</th>
                        <th>Skor</th>
                        <th>Kategori</th>
                        <th>İnceleme</th>
                        <th>Tarih</th>
                    </tr>
                </thead>
                <tbody>${rows}</tbody>
            </table>
            </div>
            <p style="color:var(--muted);font-size:12px;margin-top:10px">Toplam ${data.total} kayıt</p>
        `;
    } catch (err) {
        wrap.innerHTML = `<p class="hint" style="color:var(--danger)">Kayıtlar yüklenemedi: ${err.message}</p>`;
    }
}

// ─────────────────────────────────────────────────────────
// Helpers
// ─────────────────────────────────────────────────────────
function showLoading(show) {
    document.getElementById("loading-overlay").classList.toggle("hidden", !show);
}

function showAlert(msg, type = "warning") {
    // Temporary inline alert at top of page
    const bar = document.createElement("div");
    bar.className = `alert ${type}`;
    bar.style.cssText = "position:fixed;top:64px;left:50%;transform:translateX(-50%);z-index:9999;min-width:300px;box-shadow:0 4px 12px rgba(0,0,0,.2)";
    bar.textContent = msg;
    document.body.appendChild(bar);
    setTimeout(() => bar.remove(), 4000);
}

// ─────────────────────────────────────────────────────────
// Init
// ─────────────────────────────────────────────────────────
checkHealth();

# Uygulama Checklist

## Altyapı
- [ ] Proje repository oluşturuldu
- [ ] Ortam değişkenleri tanımlandı
- [ ] Secret yönetimi kuruldu
- [ ] Geliştirme ve üretim ortamı ayrıldı

## Veri ve Kurallar
- [ ] Job activity taxonomy hazır
- [ ] Hazard taxonomy hazır
- [ ] Severity rubric hazır
- [ ] Likelihood rubric hazır
- [ ] Risk category mapping hazır
- [ ] Human review kuralları hazır

## Backend
- [ ] FastAPI servis açıldı
- [ ] `/extract-risk-input` hazır
- [ ] `/score-risk` hazır
- [ ] `/retrieve-controls` hazır
- [ ] `/save-risk-row` hazır
- [ ] `/job-precautions` hazır
- [ ] input validation eklendi
- [ ] audit log eklendi

## Retrieval
- [ ] Kaynak dokümanlar toplandı
- [ ] Doküman temizleme yapıldı
- [ ] Chunking tamamlandı
- [ ] Etiketleme yapıldı
- [ ] Arama kalitesi test edildi
- [ ] Çelişkili kaynak kuralı eklendi

## Vapi
- [ ] Risk Entry assistant oluşturuldu
- [ ] Worker Safety assistant oluşturuldu
- [ ] STT bağlandı
- [ ] LLM bağlandı
- [ ] TTS bağlandı
- [ ] Tool tanımları eklendi
- [ ] System promptlar eklendi
- [ ] Guardrail kuralları eklendi

## UI
- [ ] Risk giriş ekranı hazır
- [ ] Sonuç önizleme ekranı hazır
- [ ] Onay / düzelt / kaydet akışı hazır
- [ ] Worker sorgu ekranı hazır
- [ ] Role-based görünürlük eklendi

## Güvenlik
- [ ] RBAC aktif
- [ ] rate limit aktif
- [ ] log masking aktif
- [ ] secrets manager aktif
- [ ] prompt injection test edildi
- [ ] yetkisiz tool çağrısı test edildi

## Test
- [ ] STT test seti hazır
- [ ] extraction testleri yazıldı
- [ ] scoring testleri yazıldı
- [ ] retrieval testleri yazıldı
- [ ] worker response testleri yazıldı
- [ ] edge case testleri yazıldı

## Pilot
- [ ] pilot kullanıcılar seçildi
- [ ] eğitim verildi
- [ ] başarı metrikleri tanımlandı
- [ ] geri bildirim süreci açıldı
- [ ] prompt ve kural revizyon döngüsü tanımlandı

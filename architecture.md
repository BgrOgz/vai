# Sistem Mimarisi

## Genel Mimari

Sistem aşağıdaki ana bileşenlerden oluşur:

1. Kullanıcı istemcisi
2. Vapi assistant katmanı
3. STT sağlayıcısı
4. LLM sağlayıcısı
5. TTS sağlayıcısı
6. Backend API
7. Retrieval / knowledge katmanı
8. Veritabanı
9. Log / audit / monitoring katmanı

## Bileşenler

### 1. Kullanıcı İstemcisi
- web uygulaması
- mobil web
- ileride telefon hattı

### 2. Vapi Assistant Katmanı
İki ayrı assistant önerilir:
- `risk-entry-assistant`
- `worker-safety-assistant`

### 3. STT Katmanı
Görev:
- kullanıcı konuşmasını metne çevirmek
- mümkünse Türkçe domain terimlerini desteklemek
- düşük gecikme ile çalışmak

### 4. LLM Katmanı
Görev:
- activity ve hazard anlamlandırma
- yapılandırılmış veri çıkarımı
- retrieval sonucunu özetleme
- işçiye kısa cevap üretme

LLM, risk puanının tek sahibi değildir.

### 5. TTS Katmanı
Görev:
- işçiye doğal ve anlaşılır Türkçe sesli çıktı vermek
- kısa ve net dönüş üretmek

### 6. Backend API
İş mantığının merkezi burasıdır.

#### Temel endpoint'ler
- `POST /extract-risk-input`
- `POST /score-risk`
- `POST /retrieve-controls`
- `POST /save-risk-row`
- `GET /job-precautions`
- `GET /health`

### 7. Retrieval Katmanı
Kaynaklardan doğru önlemleri bulur.

#### Kaynak türleri
- risk analizleri
- prosedürler
- talimatlar
- toolbox notları
- method statements
- iş ekipmanı kullanım kuralları

### 8. Veritabanı
Tutulacak ana kayıtlar:
- risk kayıtları
- source references
- audit logs
- assistant sessions
- user actions

### 9. Monitoring
İzlenecek başlıklar:
- tool call latency
- STT error rate
- retrieval hit rate
- low-confidence response rate
- escalation count
- manual correction count

## Akış 1 — Risk Entry

1. Kullanıcı konuşur.
2. STT metni üretir.
3. Assistant metni normalize eder.
4. `extract-risk-input` çağrılır.
5. Backend yapılandırılmış giriş üretir.
6. `score-risk` çağrılır.
7. Severity / likelihood / score hesaplanır.
8. `retrieve-controls` çağrılır.
9. Kaynak tabanlı kontrol önlemi döner.
10. Assistant sonucu özetler.
11. Kullanıcı onaylarsa `save-risk-row` çağrılır.

## Akış 2 — Worker Safety

1. İşçi yapacağı işi söyler.
2. STT metni üretir.
3. Assistant iş tanımını normalize eder.
4. `GET /job-precautions` çağrılır.
5. Önce kayıtlı risk satırları aranır.
6. Gerekirse retrieval devreye girer.
7. En uygun önlem seti döner.
8. Assistant işçiye kısa güvenlik cevabı verir.

## Tasarım İlkeleri

1. LLM karar veren tek katman değildir.
2. Kritik güvenlik mantığı backend'te tutulur.
3. Kaynak dışı prosedür üretilmez.
4. Düşük güven senaryosu açıkça işaretlenir.
5. Tüm kritik işlemler audit log'a yazılır.

# ISG Voice Agent

Bu proje, İSG ekiplerinin risk matrisi girişini sesli olarak yapabilmesi ve sahadaki işçilerin yapacakları işe göre gerekli önlemleri yine sesli olarak öğrenebilmesi için tasarlanmış iki parçalı bir voice agent sistemidir.

## Amaç

Sistem iki ana kullanım senaryosunu destekler:

1. **Risk Entry Agent**
   - Kullanıcı sesli olarak `Job Activity` ve `Hazard` bilgisini girer.
   - Sistem bu girdiyi yapılandırılmış hale getirir.
   - `Severity`, `Likelihood`, `Risk Score` ve `Risk Category` alanlarını belirler.
   - Kaynak dokümanlara dayanarak `Activities and Procedures for Control and Elimination` alanını doldurur.
   - Sonucu tabloya kaydeder.

2. **Worker Safety Agent**
   - Şantiyedeki işçi yapacağı işi sesli olarak söyler.
   - Sistem ilgili risk kayıtlarını ve prosedürleri bulur.
   - İşçiye uygulanması gereken önlemleri sade, kısa ve sahaya uygun şekilde sesli olarak söyler.

## Temel Tasarım Kararları

- Voice orchestration: **Vapi**
- LLM: **Groq Llama 3.1 8B**
- STT ve TTS: Türkçe kalite ve operasyonel stabiliteye göre ayrı sağlayıcı
- Risk puanı hesaplama: **deterministik backend mantığı**
- Kontrol önlemleri üretimi: **kaynak tabanlı retrieval**
- İnsan onayı: ilk sürümlerde **zorunlu**

## Neden Bu Yaklaşım?

Risk puanlamasını tamamen LLM'e bırakmak denetlenebilirlik açısından uygun değildir. Bu nedenle:
- LLM yalnızca anlamlandırma, normalizasyon ve özetlemede kullanılır.
- Severity / Likelihood / Risk Score hesaplaması backend kuralları ile yapılır.
- Kontrol önlemleri yalnızca onaylı kaynaklardan türetilir.

## Dosya Yapısı

- `plan.md` — faz bazlı uygulama planı
- `skill.md` — agent davranış tanımı
- `architecture.md` — sistem mimarisi
- `rules.md` — iş kuralları ve agent kuralları
- `security.md` — güvenlik ve veri koruma yaklaşımı
- `data-model.md` — veri modeli ve API şemaları
- `prompts.md` — sistem promptları ve örnek istemler
- `implementation-checklist.md` — uygulanacak işler
- `evals.md` — test ve değerlendirme planı
- `references.md` — kaynak türleri ve entegrasyon notları

## MVP Hedefi

İlk sürümde amaç:
- sesli risk girişi yapmak,
- otomatik risk puanı üretmek,
- kontrol önlemleri önermek,
- tabloyu kaydetmek,
- işçiye iş bazlı kısa güvenlik cevabı verebilmek.

## MVP Dışı Konular

İlk sürümde zorunlu olmayanlar:
- telefon hattı entegrasyonu
- çoklu dil desteği
- tam otonom kayıt onayı
- ileri analitik raporlama
- saha görüntüsü veya kamera tabanlı risk analizi

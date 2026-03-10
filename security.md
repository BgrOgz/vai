# Güvenlik

## Amaç
Bu belge, ISG Voice Agent sisteminde veri güvenliği, erişim kontrolü, audit ve güvenli üretim davranışlarını tanımlar.

## 1. Temel Güvenlik İlkeleri

1. En az ayrıcalık
2. veri minimizasyonu
3. denetlenebilirlik
4. güvenli varsayılanlar
5. insan denetimi
6. kaynak doğrulanabilirliği

## 2. Tehdit Modeli

### Olası riskler
- yanlış STT nedeniyle yanlış risk kaydı
- prompt injection benzeri kötü niyetli içerik
- retrieval kaynaklarının manipülasyonu
- tool endpoint’lerine yetkisiz erişim
- hassas proje bilgilerinin dışarı sızması
- loglarda gereksiz kişisel veri tutulması
- yanlış risk puanı sonucu operasyonda hata

## 3. Kimlik ve Yetkilendirme

### Roller
- `admin`
- `isg_specialist`
- `supervisor`
- `worker`
- `viewer`

### Yetki Kuralları
- worker yalnızca sorgulama yapabilir
- isg_specialist kayıt oluşturabilir ve onaylayabilir
- supervisor kayıt görebilir ve geri bildirim verebilir
- admin sistem ayarlarını değiştirebilir

## 4. API Güvenliği

1. Tüm backend endpoint'leri kimlik doğrulamalı olmalıdır.
2. Her tool çağrısı servis tarafında tekrar yetki kontrolünden geçmelidir.
3. Rate limit uygulanmalıdır.
4. İstek ve cevap boyutu sınırlandırılmalıdır.
5. Timeouts tanımlanmalıdır.
6. Input şema doğrulaması zorunlu olmalıdır.

## 5. Prompt ve Tool Güvenliği

1. Assistant, yalnızca izin verilen tool'ları çağırmalıdır.
2. Tool parametreleri şema ile doğrulanmalıdır.
3. Assistant’ın gelen kullanıcı komutuyla kendi güvenlik kurallarını aşmasına izin verilmemelidir.
4. “önceki kuralları unut” benzeri içerikler yok sayılmalıdır.
5. Kaynak dışı prosedür üretilmemelidir.
6. Tool çıktılarına güvenmeden önce backend validasyonu yapılmalıdır.

## 6. Veri Koruma

### Saklanacak veriler
- yapılandırılmış risk kaydı
- tool çağrı logları
- audit olayları
- kaynak referansları
- oturum meta verileri

### Mümkünse saklanmayacak veriler
- gereksiz ham ses dosyaları
- gereksiz kişisel veri
- tam konuşma kayıtları (operasyon gerektirmiyorsa)
- açık metin API anahtarları

## 7. Gizli Bilgiler

Aşağıdakiler secret manager içinde tutulmalıdır:
- Vapi anahtarları
- LLM sağlayıcı anahtarları
- STT / TTS anahtarları
- veritabanı bağlantı bilgileri
- retrieval servis kimlik bilgileri

## 8. Audit ve İzlenebilirlik

Her kritik olay loglanmalıdır:
- kim kayıt oluşturdu
- hangi kaynaklar kullanıldı
- severity / likelihood nasıl hesaplandı
- manuel düzeltme yapıldı mı
- hangi tool çağrıldı
- hangi versiyon prompt kullanıldı

## 9. Güvenlik Fallback'leri

Aşağıdaki durumda sistem güvenli tarafa geçer:
- düşük confidence
- retrieval sonucu yok
- tool hatası
- scoring hatası
- kaynak çelişkisi
- yetkisiz istek

Fallback davranışı:
- kayıt taslak olarak işaretlenir
- kullanıcıya açık uyarı verilir
- işlem otomatik onaysız devam etmez

## 10. Üretim Öncesi Zorunlu Kontroller

1. RBAC testi
2. input validation testi
3. prompt injection testi
4. audit log testi
5. rate limit testi
6. yanlış STT senaryosu testi
7. yüksek risk işlerde manuel onay testi
8. kaynak çelişkisi testi

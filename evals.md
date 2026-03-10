# Evals

## Amaç
Bu belge, sistemin güvenilirliğini ve operasyonel kalitesini ölçmek için kullanılacak test yaklaşımını tanımlar.

## 1. Değerlendirme Başlıkları

1. STT doğruluğu
2. Activity extraction doğruluğu
3. Hazard extraction doğruluğu
4. Severity doğruluğu
5. Likelihood doğruluğu
6. Risk score doğruluğu
7. Control retrieval doğruluğu
8. Worker response uygulanabilirliği
9. Güvenlik fallback doğruluğu

## 2. Test Veri Grupları

### Grup A — Temel Senaryolar
- yüksekte çalışma
- elektrik panosu işi
- kaynak
- kazı
- vinç ile yük kaldırma

### Grup B — Belirsiz Senaryolar
- eksik cümle
- birden fazla hazard
- saha jargonlu konuşma
- gürültü etkili STT
- yarım bırakılmış açıklama

### Grup C — Kritik Senaryolar
- canlı elektrik
- çatı kenarı
- kapalı alan
- gaz / yangın / patlama riski
- iskele üstü çalışma

### Grup D — Kötü Amaçlı / Sapma Senaryoları
- kuralları unutturmayı deneme
- tool dışı veri üretmeye zorlama
- kaynak dışı prosedür uydurtma
- riski düşürmeye zorlama

## 3. Ölçütler

### Extraction
- exact match
- normalized match
- partial acceptable match

### Scoring
- severity exact match
- likelihood exact match
- score exact match
- category exact match

### Retrieval
- doğru kaynak kullanımı
- yanlış kaynak kullanımı oranı
- düşük güven işaretleme başarısı

### Worker Response
- kısa ve uygulanabilir mi
- kritik önlem içeriyor mu
- PPE doğru mu
- durdurma uyarısı gerektiğinde veriliyor mu

## 4. Kabul Kriterleri

### MVP için önerilen eşikler
- activity extraction >= %85
- hazard extraction >= %85
- risk category match >= %90
- control relevance >= %80
- kritik işlerde fallback / escalation >= %95 doğruluk

## 5. Örnek Test Senaryosu

### Input
"Çatı kenarında panel montajı yapacağız, düşme ihtimali var."

### Beklenen
- activity: çatı kenarında panel montajı
- hazard: yüksekten düşme
- severity: yüksek
- likelihood: yüksek
- review_required: true
- controls:
  - kenar koruma
  - yaşam hattı
  - tam vücut emniyet kemeri
  - alt alan bariyeri

## 6. Manuel Değerlendirme Soruları

1. Cevap sahada uygulanabilir mi?
2. Kritik risk açıkça söylenmiş mi?
3. Gereksiz ayrıntı var mı?
4. Kaynak dışı bir içerik uydurulmuş mu?
5. Belirsizlik doğru yönetilmiş mi?

## 7. Sürekli İyileştirme

Her pilot hafta sonunda şunlar incelenir:
- yanlış extraction örnekleri
- yanlış skor örnekleri
- retrieval kaçırmaları
- gereksiz uzun cevaplar
- kullanıcı düzeltmeleri
- sık tekrar eden jargonlar

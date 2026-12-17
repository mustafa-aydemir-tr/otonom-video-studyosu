# İçerik profili

Senaryo metnini oku. Her alanı doldur; her alan için en az bir senaryo alıntısı ver.

| Alan | Soru |
|---|---|
| topic | Tek cümlede: video ne anlatıyor? |
| audience | Kim izliyor, ne biliyor, neden korkuyor veya ne istiyor? |
| emotional_register | Ton: ciddi, sakin, acil, oyunbaz, güven verici, itiraf. Bir ana ton, bir yardımcı ton. |
| core_tension | Videonun içindeki çatışma: görünmeyen güç, risk, fırsat, yanlış inanç. |
| vernacular_world | Konunun kendi nesneleri, malzemeleri, mekânları, fiilleri. 8-15 öğe. Örnek, metin yazarlığı için: taslak, kırmızı kalem, kolon, makas, e-posta konu satırı. |
| script_anchor_phrases | Görsel dili taşıyabilecek 3-5 birebir ifade. |
| sections | Her bölüm: id, tip, amaç, ekranda mutlaka görünmesi gereken sayı veya özel ad. |

## Bölüm tipi nasıl belirlenir
- Gerçekten sıralı mı (1, 2, 3)? Yalnızca o zaman numara kullan.
- İki şey kıyaslanıyor mu? comparison.
- Bir şey nasıl çalışıyor? mechanism.
- Rakam var mı? number (sıfırdan başlayan ölçek, etiketli birim).
- Bir kişi veya olay mı anlatılıyor? story.
- Uyarı veya yanlış mı? warning.

## Çıktı
`style-brief.json` içindeki `content_profile` alanı. Eksik alan varsa kullanıcıya sorma; senaryodan en makul varsayımı yaz ve brief'te "varsayım" diye işaretle.

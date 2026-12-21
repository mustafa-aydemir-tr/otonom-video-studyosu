---
name: video-style-director
description: >-
  Eğitim videosu için senaryonun kendi nesnelerinden 6 uzak görsel yön üretir, önceki videolarla mesafe kontrolü (style_ledger) yapıp style-brief.json çıkarır. "Bu video nasıl bir görsel dünya taşımalı, bu stil başka videolara fazla mı benziyor, hangi bölüm gramerini seçmeliyim" gibi görsel karar ve yeni video başlangıçlarında kullan. Kare/PNG denetimi için video-style-critic kullan.
---

# Video Stil Direktörü

Amaç: bir stili kopyalamak değil, her senaryo için o senaryoya ait bir görsel dünya üretmek. Hazır stil adları (Swiss, blueprint, Vox vb.) hammaddedir, cevap değildir.

Akış her zaman bu sırayla çalışır. Kod yazmak 7. adımdır.

## 1. İçerik profilini çıkar
`references/content-profile.md` şablonunu doldur. Senaryodan birebir alıntı olmadan hiçbir alan geçerli sayılmaz. Çıktı: konu, hedef kitle, duygusal ton, çekirdek gerilim, konunun kendi nesneleri ve jargonu (vernacular_world), bölüm tipleri.

## 2. Zorunlu rastgelelik ve zevk kısıtlarını al
Model kendi başına rastgele seçemez; kendi varsayılanına döner. Önce `.agents/video-style/taste.md` kısıtlarını oku, ardından çalıştır:
`python .agents/skills/video-style-director/scripts/style_ledger.py suggest`
Dönen iki forced constraint eksenini, aşağıdaki 6 yönün en az ikisinde kullan. Ayrıca `banned_last_polarity` ile dönen son zemin polaritesini **seçme** (`recommended_ground_polarity` veya başka bir polarite seç) ve `recent_display_fonts` içindeki ana fontları tekrarlamaktan kaçın. Yalnızca içerik temelli yazılı gerekçeyle esnetebilirsin.

## 3. Altı yön üret
`references/divergence-protocol.md` protokolünü uygula. Her yön: bir dünya (world_family), bir `ground_polarity`, bir metafor, senaryodan bir alıntı ve olasılık tahmini. Kodlanabilir yüzey ve hareket mekaniği için `references/material-recipes.md` dosyasından **Tek Malzeme Disiplini** ile (video başına tek baskı/doku dili) yararlan; üç farklı efekti tek videoda karıştırma. En az 2 yön 0,10 altında olasılıklı "kuyruk" yön olsun. Yönler birbirinden en az 4 eksende farklı olsun. **Eşit ağırlık (simetri) kuralı:** 6 yönün tamamını eşit yapı ve uzunlukta yaz; tek bir yönü daha detaylı anlatarak örtük önyargı üretme.

## 4. Eleme testleri
Geçemeyen yönü at:
- Genericity: bu stil başka konulu bir videoya aynen uyar mı? Uyuyorsa at.
- Kutu testi: bölümlerin çoğu için çözüm eşit kartlarsa at.
- Klişe listesi: `references/design-space.md` sonundaki liste.
- Sessiz izleme: ekran metni sesin tekrarıysa sil; ekranda yalnızca sayı ve özel ad kalsın.
- Novelty: seçilen yönün brief'i için `python .agents/skills/video-style-director/scripts/style_ledger.py check style-brief.json`. 0,55 altındaysa veya `POLARITY_REPEAT` veriyorsa başka yön seç.

## 5. Tek yön seç ve gerekçelendir
Skor tablosu yapma. "Şu yönü seçtim çünkü ..." diye 2-3 cümlelik tek gerekçe yaz. Sonra `templates/style-brief.example.json` biçimiyle `style-brief.json` üret: `ground_polarity`, `material_recipe` (`references/material-recipes.md`), palet (4-6 adlı hex), font rolleri (Türkçe glif doğrulanmış çeşitli havuzdan), bölüm başına gramer, signature_move, yasaklar.

## 6. Bölüm gramerini ata
`references/section-grammars.md`: her bölüm tipi için uygun görsel yapı. Kural: bir bölümde tek gramer, ekran başına tek odak, her grafikte `Navigate`/`Clarify`/`Brand` görev etiketi ve aynı giriş hareketini art arda tekrarlamama.

## 7. İki anahtar kare üret, aynala, sonra kodla
Önce yalnızca iki kare: açılış ve en zor bölüm (genelde adım listesi veya sayı ekranı). Render et, `video-style-critic` skill'ini çalıştır ve `style_mirror.py` ile son videolarla yan yana kıyasla. En fazla 2 düzeltme turu. Beğenilmediyse veya gözle eski videolara benziyorsa 3. adıma dön ve yönü değiştir; aynı yönü cilalama.

## 8. Kaydet ve öğren
Video bitince açılış anahtar karesiyle birlikte kaydet:
`python .agents/skills/video-style-director/scripts/style_ledger.py add style-brief.json --keyframe acilis.png`

## Geri bildirim (eğitim döngüsü)
Kullanıcı düzeltme yaptığında `/learn` ile kaydet, ama şu kurala göre:
- Kaydet: sevilen ve sevilmeyen malzemeler ve kısıtlar ("kâğıt dokusu seviliyor", "ince çizgi okunmuyor", "eşit kutu istemiyorum").
- Kaydetme: bitmiş stil tarifleri ("Vox stili kullan"). Bunlar sonraki videoları aynı yere geri götürür.
- Kayıt yeri: `.agents/video-style/taste.md` (tarih, video_id, sinyal, neden).
- Brief yazarken taste.md'yi hedef değil, kısıt olarak oku.

## Dosyalar
- `references/content-profile.md`: içerik analizi şablonu
- `references/design-space.md`: eksenler, içerikten dünya çıkarma, klişe listesi
- `references/divergence-protocol.md`: 6 yön üretme ve eleme
- `references/section-grammars.md`: bölüm tipine göre görsel yapı, görev kapısı ve erişilebilirlik
- `references/material-recipes.md`: kodlanabilir yüzey, hareket mekaniği ve Türkçe font reçeteleri
- `scripts/style_ledger.py`: suggest, check, add, list

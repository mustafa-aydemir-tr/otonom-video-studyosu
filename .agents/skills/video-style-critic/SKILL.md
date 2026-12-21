---
name: video-style-critic
description: >-
  Render edilmiş video karelerini (PNG) ve HTML kompozisyonunu (frame_lint.py + gözle denetim) inceler; kutu/kart tekrarı, küçük yazı, taşma, kontrast ve sıradanlık sorunlarını yakalar. "Bu kare teslim edilebilir mi, çok mu kutulu/slayt gibi duruyor, yönü değiştirmeli miyim yoksa cilalamalı mıyım" gibi değerlendirme sorularında ve anahtar kare sonrasında kullan. Yeni yön için video-style-director kullan.
---

# Video Stil Eleştirmeni

Sıra: otomatik kontrol, görsel inceleme, içerik testleri, rapor. Otomatik kontrol görsel incelemenin yerini tutmaz.

## 1. Otomatik kontrol (GSAP Tepe Karesi & Kutu Geometri Denetimi)
`python .agents\skills\video-style-critic\scripts\frame_lint.py kompozisyon.html --seek-ratio 0.75 --png-dir shots/`
- FAIL: `CARD_REPEAT` (3+ benzer kutu), `CARD_COVER` (kutular karenin %45'inden fazlasını kaplıyor), `DARK_BOX` (yuvarlak köşeli koyu SaaS kutusu), `MIN_FONT` (<24px), `OVERFLOW`.
- WARN: `CONTRAST`, `OVERLAP` (PNG'de doğrula), `HAIRLINE` (<1.8px ince SVG çizgi, YouTube sıkıştırma riski), `UI_ZONE` (alt oynatıcı/UI bölgesinde metin), `LANG`.
- Render edilmiş `.mp4` için: `python araclar\denetim\video_denetle.py final.mp4` (ses, donuk/aykırı kare ve `goz.py` zaman-eksenli pano denetimi).

## 2. Görsel inceleme ve Yan Yana Mesafe Aynası (her PNG'yi aç)
- Taşma, kesilen yazı, üst üste binen metin var mı?
- Kareyi %30 küçült: hâlâ okunuyor mu?
- Tek odak var mı? Ana öğe ikincilin en az 3 katı mı?
- Yan Yana Mesafe Aynası ile son videolarla kıyasla:
  `python .agents/skills/video-style-critic/scripts/style_mirror.py --new acilis.png zor_bolum.png --brief style-brief.json --out style_mirror.png`
  Sayısal `style_ledger` puanı geçse bile gözle bakıldığında eski videolara benziyorsa **yönü değiştir**.

## 3. İçerik ve okunurluk testleri
- Görev testi (`Navigate` / `Clarify` / `Brand`): bu üç görevden birini yapmayan dekoratif grafik varsa sil.
- Tekrar testi: sesi kapat ve izle vs gözünü kapat ve dinle; aynı bilgiyi veriyorsa sil (harici `.srt` hariç).
- Genericity: bu kare başka konulu videoda da çalışır mı? Çalışıyorsa FAIL.
- Metafor: görsel metafor senaryodaki gerçek nesneye mi bağlı, yoksa dekor mu?
- Renk erişilebilirliği: kritik ayrım yalnızca renkle değil, desen (tarama/kesikli çizgi) veya etiketle de desteklenmiş mi?
- Numara: yalnızca gerçek sıralamada kullanılmış mı?
- Final `.mp4` **2x hızda izleme testi**: 2x hızda göz yorucu/kalabalık hissediliyorsa 1x'te de aşırı yüklüdür.
- Mesafe: `python .agents/skills/video-style-director/scripts/style_ledger.py check style-brief.json`

## 4. Rapor
Her kare için GEÇTİ veya KALDI ve en fazla 3 somut düzeltme (ne, nerede, neden). Yön sorunluysa cilalama önermek yerine "yönü değiştir" de ve director skill'in 3. adımına dön.

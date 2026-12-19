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
- WARN: `CONTRAST`, `OVERLAP` (PNG'de doğrula), `LANG`.
- Render edilmiş `.mp4` için: `python araclar\denetim\video_denetle.py final.mp4` (ses, donuk/aykırı kare ve `goz.py` zaman-eksenli pano denetimi).

## 2. Görsel inceleme (her PNG'yi aç)
- Taşma, kesilen yazı, üst üste binen metin var mı?
- Kareyi %30 küçült: hâlâ okunuyor mu?
- Tek odak var mı? Ana öğe ikincilin en az 3 katı mı?

## 3. İçerik testleri
- Genericity: bu kare başka konulu videoda da çalışır mı? Çalışıyorsa FAIL.
- Sessiz izleme: ekran metni sesin tekrarıysa sil.
- Metafor: görsel metafor senaryodaki gerçek nesneye mi bağlı, yoksa dekor mu?
- Numara: yalnızca gerçek sıralamada kullanılmış mı?
- Mesafe: `python3 .agents/skills/video-style-director/scripts/style_ledger.py check style-brief.json`

## 4. Rapor
Her kare için GEÇTİ veya KALDI ve en fazla 3 somut düzeltme (ne, nerede, neden). Yön sorunluysa cilalama önermek yerine "yönü değiştir" de ve director skill'in 3. adımına dön.

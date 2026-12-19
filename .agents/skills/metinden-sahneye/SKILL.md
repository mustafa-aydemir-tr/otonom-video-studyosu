---
name: metinden-sahneye
description: >-
  Makale, bülten veya düşünce metinlerini yatay 16:9 YouTube AV senaryosuna ve A-Roll + HyperFrames (HTML/CSS/GSAP) MP4 videoya dönüştürür. "Bu metin uzun video mu olmalı, ilk 60 saniye/açılış kancası tutar mı, A-Roll nereye girmeli, bu sahne/köprü akışı doğru mu, video/storyboard çıkar" gibi üretim ve karar sorularında kullan. Dikey 9:16 Reels/Shorts için metinden-reelse, kapak için youtube-thumbnail-generator kullan.
---

# Metinden Sahneye: 100% HyperFrames & A-Roll Yatay YouTube Video Kılavuzu

Bu skill, düşünce liderliği ve makale metinlerini **yatay (16:9 — 1920×1080 @ 30 FPS) YouTube** videosuna dönüştürme çekirdek iş akışıdır. Derin şablonlar, kod örnekleri ve protokoller `references/` altındadır; **yalnızca o anki adımın gerektirdiği 1–2 referansı oku.**

> [!NOTE]
> Dikey 9:16 Reels/Shorts istendiğinde **`metinden-reelse`**, kapak görseli/promptu istendiğinde **`youtube-thumbnail-generator`** kullanılır.

---

## Referans Yönlendirme (Reference Routing)

| Kullanıcı Sorusu / Aşama | Yerel Referans |
|---|---|
| Hangi yerel araçlar, yollar, `compositions/`, `uzman_rozeti.png` ve öğrenen referans havuzu (`OGRENILEN_STILLER.md`) kullanılıyor? | [Sistem ekosistemi](references/sistem-ekosistemi.md) |
| Difüzyon yasağı, A-Roll süresi (6–9 sn, max 10 sn), 5 yönetmenlik ilkesi, anti-literal kuralı ve V4 6 sütunlu storyboard şablonu nedir? | [Storyboard ve yönetmenlik](references/storyboard-ve-yonetmenlik.md) |
| İlk 10–60 sn açılış bütçesi, makale tersine çevirme, 3 başlık/arama köprüsü, tempo (105–120 WPM), nedensellik köprüsü ve C1 köprü modeli nedir? | [Açılış, tempo ve C1](references/acilis-tempo-ve-c1.md) |
| Hangi HyperFrames bloklarını (`code-diff`, `data-chart`, `flowchart` vb.) seçmeliyim, hibrit uyarlama ve HTML/GSAP şablonu nasıl? | [HyperFrames kodlama ve bloklar](references/hyperframes-kodlama-ve-bloklar.md) |
| Soyut kavramı (zıtlık, dönüşüm, matris, eylemsizlik) hangi yapısal arketiple sahnelemeliyim? | [Arketipler (Zero-Box uyarlamalı)](references/arketipler.md) |
| Render, `sahne_denetle.py`, `frame_lint.py`, SFX (`0.22 sn`), `kapanis_master.mp4`, FFT miksaj (`-16.0 LUFS`), `video_denetle.py` ve `__V07` kaydı nasıl yapılır? | [Render, miksaj ve teslim](references/render-miksaj-ve-teslim.md) |
| Bu açılış ilk 30 sn'de tutar mı, bu metin uzun video mu olmalı, storyboard'da zayıf/kopuk yer var mı? | [Muhalif inceleme](references/muhalif-inceleme.md) |

> **Yerel bütünlük kuralı:** Yukarıdaki dosyaları yalnızca yerel skill klasöründen oku; uzak URL'lerle ikame etme. Bir dosya eksikse eksikliğini açıkça belirt ve çekirdek akışla devam et.

---

## Değişmez Kırmızı Çizgiler

1. **Sıfır Difüzyon & Sıfır Kutu:** AI görsel/video difüzyon araçları (Midjourney, Kling, Runway, Flux vb.), `Math.random()` / `setTimeout`, gömülü altyazı ve yuvarlak köşeli koyu SaaS kartları (`DARK_BOX` / `CARD_REPEAT`) **yasaktır**.
2. **Analitik Ön-Okuma:** Senaryo/storyboard öncesinde `analitik\ogrenimler.md` okunur ve en az bir `watch` (`TEST EDİLİYOR`) hipotezi seçilir.
3. **A-Roll Doğal Hız & Süre:** Uzman Yazar kamera önü sahneleri `1.0x` doğal hızda, ideal `6–9 sn` (max `10 sn`), 3–10 dk videoda en fazla 2 adettir.
4. **Görsel Dünya & 2 Anahtar Kare:** Yeni videoda `video-style-director` + `style_ledger.py check` (`>= 0.55`) olmadan kod yazılmaz; önce yalnızca **2 anahtar kare** üretilip `frame_lint.py` ile doğrulanır.
5. **Eşit Ağırlık (Simetri):** Blok, stil yönü veya sahne arketipi önerilirken tek seçeneğe orantısız yer ayrılmaz.
6. **Zorunlu Kapanış & Ses Standardı:** Her yatay videonun sonuna `varliklar/kapanis_master.mp4` eklenir; miksaj `-16.0 LUFS` (`-1.5 dBFS TP`), konuşma aktifken müzik `-40.0 LUFS` (`0.8–3 kHz` `-5.5 dB` oyuk).

---

## Çekirdek İş Akışı (6 Adım)

1. **Karar & Muhalif Ön-İnceleme:** `ogrenimler.md` + kaynak metni oku; gerekirse [acilis-tempo-ve-c1.md](references/acilis-tempo-ve-c1.md) kurallarıyla makale girizgâhını kes, 3 başlık/arama köprüsü üret ve [muhalif-inceleme.md](references/muhalif-inceleme.md) ile ilk 60 sn / nedensellik köprülerini stres testinden geçir.
2. **Ses Analizi (`ses_analiz.py`):**
   `python araclar\ses\ses_analiz.py <ses_dosyasi> --hedef <proje_klasoru> --en-az-sn 0.65`
   (`ses.wav`, `zarf.json`, `kelimeler.json`, `transkript.txt`, `altyazi.srt` üretilir.)
3. **V4 Storyboard & Görsel Dünya:** [storyboard-ve-yonetmenlik.md](references/storyboard-ve-yonetmenlik.md) 6 sütunlu V4 şablonu + `video-style-director` ile `style-brief.json` hazırla; kapak için `youtube-thumbnail-generator` (3'lü A/B/C `16:9`) çalıştır.
4. **Hibrit Kodlama & 2 Anahtar Kare:** [hyperframes-kodlama-ve-bloklar.md](references/hyperframes-kodlama-ve-bloklar.md) ile katalog çekirdeğini (`npx hyperframes catalog/add`) seçip `style-brief.json` dünyasına giydir; önce 2 anahtar kareyi `frame_lint.py` ile doğrula.
5. **Render, QA & Otomatik SFX:** [render-miksaj-ve-teslim.md](references/render-miksaj-ve-teslim.md) adımlarını çalıştır (`sahne_ureticisi.py` / `npx hyperframes render`, `sahne_denetle.py --render-sonrasi`, `sfx_uret.py --manifest`).
6. **Master Montaj, Kapanış & DNA Kaydı:** `uzman_rozeti.png` + `gecis_yap.py` + `kapanis_master.mp4` + `master_miksaj.py` + `video_denetle.py` çalıştır; çıktıyı `__V07` koduyla mühürleyip `yt_analiz.py ekle` ile `katalog.json`'a işle.

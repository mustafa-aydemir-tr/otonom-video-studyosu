---
name: metinden-reelse
description: >-
  Metinleri 9:16 dikey formata uygun, sıfır avatarlı ve 100% HyperFrames kod güdümlü 1-3 bağımsız Reels/Shorts videosuna dönüştürür. "Bu metinden kaç Reels çıkar, ilk 3 saniye kırıcı kanca yeterince sert mi, 35-48 sn sınırı aşılıyor mu, ana videodan hangi parça kesilmeli, dikey reels/shorts üret" gibi karar ve üretim sorularında kullan. Yatay 16:9 YouTube videosu için metinden-sahneye kullan.
---

# Metinden Reelse: 100% HyperFrames Dikey Reels & Shorts Kılavuzu

Bu skill; makale, bülten veya düşünce metinlerini **dikey (9:16 — 1080×1920 @ 30 FPS)**, **sıfır avatarlı** ve kendi başına bütünlüklü **1–3 bağımsız Reels/Shorts** videosuna dönüştürme çekirdek iş akışıdır. Detaylı kurallar, şablonlar ve komutlar `references/` altındadır; **yalnızca ilgili adımın gerektirdiği 1–2 referansı oku.**

---

## Yönlendirme (Routing) ve Referans Tablosu

* **Yatay 16:9 YouTube videosu / A-Roll dahil** → **`metinden-sahneye`**
* **Dikey 9:16 Reels/Shorts (sıfır avatar, 1–3 bağımsız video)** → **`metinden-reelse`**
* **Dikey seri kapağı promptları** → **`youtube-thumbnail-generator`** (`9:16` seri modu)

| Kullanıcı Sorusu / Aşama | Yerel Referans |
|---|---|
| Bu metinden 1, 2 veya 3 Reels mı çıkar? İlk 3 sn kırıcı kuralı, 35–48 sn hedef, ElevenLabs düz metin, başlık/yayın kapısı ve ana video görsel dünya mirası nedir? | [Dramaturgi ve bölümleme](references/dramaturgi-ve-bolumleme.md) |
| 1080×1920 güvenli alanlar (üst 180 / alt 280 / sağ 140), mobil tipografi, 4 GSAP hareket standardı ve HTML/CSS/GSAP şablonu nasıl? | [Dikey tasarım ve kod şablonu](references/dikey-tasarim-ve-kod-sablonu.md) |
| V4 6 sütunlu dikey storyboard, hibrit katalog eşleştirmesi, `ses_analiz.py`, `sahne_denetle.py`, SFX, FFT miksaj ve `__V07-S01` kaydı nasıl yapılır? | [Hibrit render ve teslim](references/hibrit-render-ve-teslim.md) |
| İlk 3 sn kanca yeterince sert mi, parça tek başına anlaşılıyor mu, 48 sn üstü kesilmeli mi? | [Muhalif inceleme](references/muhalif-inceleme.md) |

> **Yerel bütünlük kuralı:** Yukarıdaki dosyaları yalnızca yerel skill klasöründen oku; uzak URL uydurma. Eksik dosya varsa eksikliğini belirtip çekirdek akışla devam et.

---

## Değişmez Kırmızı Çizgiler

1. **Sıfır Avatar:** Reels/Shorts videolarında Uzman Yazar konuşma sahnesi (A-Roll) **kesinlikle yer almaz**. %100 HyperFrames + Python + FFmpeg ile üretilir.
2. **Ana Video Mirası:** Ana videodan üretilen Shorts serisi, ana videonun `style-brief.json` görsel dünyasını aynen korur; bağımsız tekil Shorts'larda `video-style-director` çalışır.
3. **Analitik Ön-Okuma:** Her seri öncesi `analitik\ogrenimler.md` okunur ve en az bir `watch` (`TEST EDİLİYOR`) hipotezi seçilir.
4. **İlk 3 sn & Süre:** Ters köşe `0–3 sn`, klişe örnek `4–6 sn` kanıt, ilk kare `2.5–3.5 sn` ve max `2–5 kelime` tek odak; hedef süre **`35–48 sn`** (`60+ sn` bölünür).
5. **Sıfır Gömülü Altyazı & Sıfır Kutu:** Kalıcı altyazı ve yuvarlak köşeli koyu SaaS kartları (`DARK_BOX` / `CARD_REPEAT`) yasaktır; harici `.srt` üretilir.
6. **Doğal ElevenLabs Metni:** Yerel TTS (`seslendir.py`, Edge-TTS) ve `[pause]`/`[excited]` etiketleri yasaktır; `telaffuz_duzelt.py` ile fonetik düz metin teslim edilir.

---

## Çekirdek İş Akışı (6 Adım)

1. **Analiz, Bölümleme & Yayın Kapısı:** [dramaturgi-ve-bolumleme.md](references/dramaturgi-ve-bolumleme.md) ile 1/2/3 Reels kararı, 3 başlık/arama köprüsü, yayın notu ve `9:16` seri kapak promptu (`youtube-thumbnail-generator`) hazırla; [muhalif-inceleme.md](references/muhalif-inceleme.md) ile ilk 3 sn ve bağımsızlık testini çalıştır.
2. **V4 Storyboard & Hibrit Plan:** [hibrit-render-ve-teslim.md](references/hibrit-render-ve-teslim.md) 6 sütunlu V4 tablosunu (`3–6 sn` kesimler) ve katalog çekirdeklerini belirle.
3. **ElevenLabs Metin Teslimi:** Temiz, fonetik, düz Türkçe seslendirme metnini kullanıcıya teslim et (`reels_ses.mp3`).
4. **Ses Analizi (`ses_analiz.py`):** `>= 0.25 sn` jump-cut (`8 ms` crossfade), `zarf.json`, `kelimeler.json`, `altyazi.srt`.
5. **Dikey Kodlama, Denetim & Render:** [dikey-tasarim-ve-kod-sablonu.md](references/dikey-tasarim-ve-kod-sablonu.md) ile `1080×1920` kodla; `sahne_denetle.py --render-sonrasi` + `frame_lint.py` ile doğrula.
6. **SFX, Master Miksaj, QA & DNA Kaydı:** `sfx_uret.py` (`0.22 sn`) + `gecis_yap.py` + `master_miksaj.py` (`-16.0 LUFS`, `-40.0 LUFS` müzik yatağı) + `video_denetle.py`; çıktıyı `__V07-S01` (bağımsızsa `__S01`) koduyla `yt_analiz.py ekle` üzerinden kaydet.

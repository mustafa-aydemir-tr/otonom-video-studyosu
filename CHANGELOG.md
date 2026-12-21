# Sürüm Geçmişi (`CHANGELOG.md`)

## v2.3.0 — 2026-12-21 (Görsel Çeşitlilik Kilidi, Malzeme Reçeteleri ve Okunurluk Kapıları)
### Teknik İyileştirmeler
* **Zemin Polaritesi, Zemin Rengi ve Font Kilidi (`style_ledger.py`, `design-space.md`, `style-brief.example.json`):**
  * Yeni `ground_polarity` ekseni (`light-warm`, `light-cool`, `dark-ink`, `saturated-color`, `blueprint-deep`, `monochrome-1bit`) eklendi; son videoyla aynı polariteyi ardışık tekrarlamak `POLARITY_REPEAT` ile engellenir (`--allow-same-polarity` ile gerekçeli istisna).
  * `distance()` formülü `palette.base` zemin rengi mesafesini ve `display`/`body` font tekrarı cezasını dahil edecek şekilde güçlendirildi; `glass-blur` dokusu `AXES["texture"]` havuzundan tamamen kaldırıldı.
  * `suggest` çıktısına `banned_last_polarity`, `recommended_ground_polarity` ve `recent_display_fonts`; `add` komutuna `--keyframe` parametresi eklendi.
* **Koyu/Renkli Zemin Serbestisi & Kutu Yasağı Uyumu (`sahne_denetle.py`, `OGRENILEN_STILLER.md`, `video-style-guard.md`):**
  * Eski sabit `#F4F6F9` açık zemin dayatması kaldırılarak `style-brief.json` ile uyumlu koyu/renkli editoryal zeminlere izin verildi; yuvarlak köşeli koyu SaaS kutusu yasağı (`#0F172A` / `#1E293B` / `#111827` + `border-radius >= 10px`) aynen korundu.
  * `OGRENILEN_STILLER.md` kalıcı marka sabitleri (`Brand`/`Navigate`) ve değişken içerik dünyası (`Clarify`) olarak ayrıştırıldı.
* **Kodlanabilir Malzeme & Hareket Reçeteleri (`references/material-recipes.md`):**
  * Tek Malzeme Disiplini (video başına tek yüzey/doku dili, sabit `seed`) altında 10 HyperFrames yüzey reçetesi, 6 alternatif hareket mekaniği ve 8 Türkçe glif uyumlu tipografi çifti eklendi.
* **Yan Yana Mesafe Aynası (`style_mirror.py`):**
  * Yeni 2 anahtar kareyi geçmiş `keyframe_path` PNG'leriyle veya otomatik palet/tipografi özet karolarıyla (swatch tile) 2 sütunlu `1920px` PNG panoda yan yana karşılaştırır.
* **Okunurluk, Görev Kapısı & Erişilebilirlik (`frame_lint.py`, `section-grammars.md`, `video-style-critic/SKILL.md`):**
  * `frame_lint.py`: `WARN HAIRLINE` (`<1.8px` ince SVG çizgi, YouTube sıkıştırma riski) ve `WARN UI_ZONE` (alt oynatıcı/UI bölgesine taşan metin) kontrolleri eklendi.
  * `section-grammars.md`: `Navigate` / `Clarify` / `Brand` görev kapısı, 4 sn tekrar testi, karmaşık grafikte nefes boşluğu, yalnızca renkle kodlama yasağı, arşiv/portre **Dünya Filtresi** ve 9:16 `Stacked Vertical Split-Screen` eklendi.
* **Test ve CI (`tests/test_style_system.py`, `.github/workflows/ci.yml`):**
  * `style_ledger`, `style_mirror` ve `sahne_denetle` koyu zemin/SaaS kutu testleri eklendi; yeni stil betikleri CI `py_compile` adımına dahil edildi.

## v2.2.0 — 2026-12-19 (Çevrimdışı Motor, 9:16/Zero-Box Uyumu, Test ve CI Sürümü)
### Teknik İyileştirmeler
* **Çevrimdışı GSAP & Tipografi (`araclar/motor/sahne_ureticisi.py`):**
  * Yerel `araclar/motor/vendor/gsap.min.js` (`GSAP 3.15.0`) eklendi; tüm HTML şablonları `cdn.jsdelivr.net` ve `fonts.googleapis.com` bağımlılığından arındırıldı.
* **Zero-Box, `9:16` Dikey ve `style-brief.json` Uyumu (`sahne_ureticisi.py`):**
  * `YIRTIK_KAGIT_KART`, `ESKIZ_SUTUN_GRAFIK`, `IKON_INSAN_ORANI`, `BASAMAK_MERDIVEN` ve `NEDENSELLIK_KOPRUSU` gölgeli kutulardan arındırılıp açık tuvale taşındı.
  * `resolve_dimensions()` ile `16:9` / `9:16` çözünürlük ve dikey güvenli alan desteği; `load_style_tokens()` ile `style-brief.json` tema token desteği eklendi.
  * `escape_ffmpeg_drawtext()` içine `[` ve `]` kaçışları eklendi; `PROJ_ROOT` dinamikleştirildi.
* **Türkçe Kelime Kilidi & Açık Zaman Şeması (`sahne_ureticisi.py`, `sfx_uret.py`):**
  * Kısa kelimelerde yanlış pozitifleri önleyen Türkçe sınır-duyarlı eşleme (`İ`/`I` uyumlu) ve açık `beats_goreceli` / `zamanlar_mutlak` ayrımı eklendi.
* **QA & Paket Sağlamlaştırma (`video_denetle.py`):**
  * PEP 484 tip belirteçleri, `ffprobe` timeout, A/V drift kontrolü, çözünürlük doğrulaması, çift True Peak uyarısı temizliği ve `--max-uyari-pano` (varsayılan `6`) eklendi.
  * `araclar/` altına `__init__.py` dosyaları eklenerek gerçek Python paket yapısı kuruldu.
* **Açık Kaynak Olgunluğu:** `pyproject.toml`, `.gitattributes` (Linguist vendor işaretleme), `tests/` birim test paketi (`unittest`/`pytest` uyumlu) ve `.github/workflows/ci.yml` eklendi.

## v2.1.0 — 2026-12-18 (Sağlamlaştırma ve Güvenilirlik Sürümü)
### Teknik Yamalar ve İyileştirmeler
* **Motor & Zero-Box Tutarsızlığı Giderildi (`araclar/motor/sahne_ureticisi.py`):**
  * `CANLI_EDITOR` ve `FINANSAL_GRAFIK` kutusuz (Zero-Box) açık tuval tasarımına geçirildi; `width` yerine GPU `scaleX` animasyonu eklendi.
  * Eksik sahne parametrelerinde eski sabit yarışma verilerini (`%87,4`, `259 / 690 KİŞİ` vb.) basma davranışı kaldırıldı; eksik parametrede açık `ValueError` fırlatılır.
  * Eksik olan `G1_DEV_YAZI` üreticisi eklendi; HTML şablonlarına `html.escape()` ve FFmpeg metinlerine güvenli kaçış eklendi.
  * Tüm `shell=True` çağrıları kaldırıldı; `"python"` yerine `sys.executable`, sabit Windows font yolu yerine çapraz platform `find_system_font()` eklendi.
  * Stok medya sahne başına izole klasöre alındı (`stok_medya/<sid>`); `kelime_zamanlarini_coz` ses yokken varsayılanlarla manifesti kilitlemez.
* **Denetim ve Ses Eşikleri Hizalandı (`sahne_denetle.py`, `video_denetle.py`):**
  * `sahne_denetle.py`: `--render-sonrasi` ile eksik `.mp4` çıktıları kesin hata sayılır; tekrar eşiği `%35` ile hizalandı; geçerli JS `>>` operatörünü bozan regex düzeltildi (`>><`).
  * `video_denetle.py`: True Peak hedefi `<= -1.5 dBTP`, kritik tavan `> -1.0 dBTP` olarak hizalandı; eksik `--sfx`/`--konusma` dosyası uyarısı ve `ffprobe` yokluğu mesajı eklendi.
  * `stok_bul.py`: Coverr lisans etiketi düzeltildi; Wikimedia Commons `LicenseShortName` ve `Artist` metadata'sı kaydedilir.
* **Tekrarlanabilir Kurulum & Ortam Kontrolü:** `requirements.txt` ve `araclar/kurulum_kontrol.py` eklendi.
* **Kural, Lisans & Gizlilik Temizliği:** `LICENSE` saf MIT metnine çevrildi, `NOTICE.md` ayrıldı; `metinden-sahneye`, `metinden-reelse` ve `style_ledger.py` v1 çelişkileri temizlendi; `.env.ornek` içinde `DO_NOT_TRACK=1` eklendi; `README.md`'ye gerçek YouTube demo video kanıtı ve şeffaf teknik ifadeler eklendi.

## v2.0.0 — 2026-12-17
### Büyük Mimari Değişiklikler
* **Mutlak Kutu Yasağı (Zero-Box / Containerless Canvas):** Yuvarlak köşeli koyu lacivert/siyah SaaS kartları (`E-2 / E-3 / E-4 / E-6` şablonları) ve eşit 3'lü kart dizileri yasaklandı.
* **İçerikten Doğan Özgün Görsel Dünya (`video-style-director` & `video-style-critic`):** Her video `style_ledger.py` mesafe kontrolü (`>= 0.55`) ile kendi konusundan özgün `style-brief.json` türetir; tam üretim öncesi **2 Anahtar Kare** (`frame_lint.py` ile doğrulanmış) onay kapısından geçer.
* **Eski Numaralı Stil Kataloğu Kaldırıldı:** Eski sabit `1–9` stil paleti sistemi kaldırıldı.
* **YouTube Kapak Stüdyosu (`youtube-thumbnail-generator`):** `16:9` 3'lü A/B/C kapak paketleri ve `9:16` Shorts oynatma listesi seri kapak promptları için `referanslar/KAPAK_STIL_HAFIZASI.md` (`S-01..S-06`) eklendi.
* **7 Yeni Post-Render QA & Ses Hizalama Aracı:** `video_denetle.py`, `kare_denetle.py`, `goz.py`, `kelime_duzelt.py`, `kesim_denetim.py`, `ses_olc.py` ve `efekt_profil.py`.

## v1.0.0 — 2026-12-03
* İlk herkese açık başlangıç paketi: 14 yetenek, V4 6 sütunlu storyboard standardı, `sahne_ureticisi.py`, `sahne_denetle.py`, `ses_analiz.py`, `master_miksaj.py`, `sfx_uret.py`, `gecis_yap.py`, `stok_bul.py` ve 8 sayfalık v1 PDF kurulum kılavuzu.

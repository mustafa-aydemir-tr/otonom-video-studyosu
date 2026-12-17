# Sürüm Geçmişi (`CHANGELOG.md`)

## v2.0.0 — 2026-12-17
### Büyük Mimari Değişiklikler
* **Mutlak Kutu Yasağı (Zero-Box / Containerless Canvas):** Yuvarlak köşeli koyu lacivert/siyah SaaS kartları (`E-2 / E-3 / E-4 / E-6` şablonları) ve eşit 3'lü kart dizileri yasaklandı. Tüm sahneler dokulu açık tuval üzerine özgürce çizilir.
* **İçerikten Doğan Özgün Görsel Dünya (`video-style-director` & `video-style-critic`):** Her video `style_ledger.py` mesafe kontrolü (`>= 0.55`) ile kendi konusundan özgün `style-brief.json` türetir; tam üretim öncesi **2 Anahtar Kare** (`frame_lint.py` ile doğrulanmış) onay kapısından geçer.
* **Eski Numaralı Stil Kataloğu Kaldırıldı:** Eski sabit `1–9` stil paleti sistemi kaldırıldı; dikey Reels/Shorts serileri doğrudan bağlı oldukları ana videonun görsel dünyasını miras alır.
* **YouTube Kapak Stüdyosu (`youtube-thumbnail-generator`):** `16:9` 3'lü A/B/C kapak paketleri ve `9:16` Shorts oynatma listesi seri kapak promptları için `referanslar/KAPAK_STIL_HAFIZASI.md` (`S-01..S-06`) eklendi.
* **7 Yeni Post-Render QA & Ses Hizalama Aracı:** `video_denetle.py`, `kare_denetle.py`, `goz.py`, `kelime_duzelt.py` (5 ms RMS hizalama), `kesim_denetim.py` (jump-cut kalite kontrolü), `ses_olc.py` ve `efekt_profil.py`.
* **Anlatı & Kurgu Disiplini:** Nedensellik Köprüsü ("pat diye geçiş" yasağı), Açılış Tutma (ilk 3–60 sn) yasaları ve A-Roll videolar için `1.0x` doğal hız kilidi (`setpts != 1.0` yasağı) eklendi.
* **Açık Kaynak Yayın Dosyaları:** `README.md`, `CREDITS.md`, `LICENSE`, `CHANGELOG.md` ve `.gitignore` eklendi; `Adim_Adim_Video_Studyo_Kilavuzu_v2.pdf` v2 olarak güncellendi.

## v1.0.0 — 2026-12-03
* İlk herkese açık başlangıç paketi: 14 yetenek, V4 6 sütunlu storyboard standardı, `sahne_ureticisi.py`, `sahne_denetle.py`, `ses_analiz.py`, `master_miksaj.py`, `sfx_uret.py`, `gecis_yap.py`, `stok_bul.py` ve 8 sayfalık v1 PDF kurulum kılavuzu.

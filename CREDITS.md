# Açık Kaynak Atıflar ve Üçüncü Parti Bildirimler (`CREDITS.md`)

Bu çalışma alanı paketi, özgün prodüksiyon kuralları ve yerel Python araçlarının yanında açık kaynak topluluğunun değerli projelerini bir araya getirir. Şeffaflık ve lisans uyumu gereği tüm üçüncü parti bileşenler, ilham alınan projeler ve bunların kendi lisansları aşağıda listelenmiştir.

---

## 1. Paket İçerisinde Yer Alan Üçüncü Parti Yetenekler ve Bileşenler

### HyperFrames (`heygen-com/hyperframes`)
* **Lisans:** Apache License 2.0 (`https://www.apache.org/licenses/LICENSE-2.0`)
* **Kapsam (`.agents/skills/`):** `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `motion-doctrine`, `cut-the-curve`, `seam-craft`, `oversized-cursor`, `captions-overlay`, `media-use`, `style-sampling`, `reverse-any-video` yetenek dosyaları ve referans betikleri.
* **Not:** Apache License 2.0 bu bileşenlerin kaynak kodları ve dokümantasyonu için geçerlidir. `media-use` yeteneğinin kendi dokümantasyonunda belirtildiği üzere, paket içindeki üçüncü parti ses/medya varlıkları kendi lisanslarına tabidir.

### Pixabay Ses Efektleri (`.agents/skills/media-use/audio/assets/sfx/`)
* **Lisans:** Pixabay Content License
* **Kapsam:** `media-use` yeteneğiyle birlikte gelen `.mp3` ses efekti arşivi (ayrıntılı dosya listesi ve koşullar için `.agents/skills/media-use/audio/assets/sfx/CREDITS.md` dosyasına bakınız).

### Kare Ustası (`.agents/skills/kare-ustasi/`)
* **Lisans:** MIT License (`Copyright (c) 2026 Kare Ustası`)
* **Kapsam:** 2B açıklamalı animasyon ve Türkçe yerel seslendirme yeteneği (`.agents/skills/kare-ustasi/LICENSE.txt`).
* **Alt Bileşenler:**
  * Supertonic 3 model ağırlıkları ayrı indirilir ve **OpenRAIL-M** lisansına tabidir (`speech/supertonic/LICENSE.txt`, `NOTICE.txt`).
  * `sherpa-onnx` **Apache License 2.0** kapsamındadır.
  * `speech/kokoro/` yardımcıları kendi yazar haklarını ve `NOTICE.txt` bildirimlerini korur.
  * Natural Earth coğrafi verileri (`world-110m.geojson`) **Public Domain** kapsamındadır.

### İçerikten Doğan Stil Sistemi (`video-style-director` & `video-style-critic`)
* **Referans Mimari:** `antigravity-video-style-pack` konseptinden uyarlanmıştır.
* **Kapsam:** `.agents/skills/video-style-director/` (`style_ledger.py`), `.agents/skills/video-style-critic/` (`frame_lint.py`) ve `.agents/rules/video-style-guard.md` doğrulama akışı.

### GL Transitions (`araclar/gecisler/gl-transitions.json`)
* **Lisans:** MIT License (GL Transitions topluluğu açık kaynak geçiş shader ve parametre tanımları).

### GSAP (`araclar/motor/vendor/gsap.min.js`)
* **Lisans:** Standard GreenSock License (`https://gsap.com/licensing/`)
* **Kapsam:** Çevrimdışı deterministik zaman çizelgesi render'ı için yerel paketlenen `GSAP 3.15.0` çekirdeği.

---

## 2. Yaklaşımından İlham Alınan Açık Kaynak Projeler

### Edit Motoru (`fornhere/edit-motoru` & `fornhere/cop-adam-short`)
* **Lisans:** MIT License
* **Etkisi:** Paketimizdeki `araclar/denetim/` (`goz.py`, `kare_denetle.py`, `video_denetle.py`) ve `araclar/ses/` (`ses_olc.py`, `efekt_profil.py`, `kelime_duzelt.py`, `kesim_denetim.py`) Post-Render QA ve 5 ms çözünürlüklü ses hizalama araçlarının tasarım yaklaşımında ve ölçüm metriklerinde referans alınmıştır.

---

## 3. Çekirdek Çalışma Zamanı ve API Ekosistemi (Harici Kurulumlar)

Bu araçlar paketin içine gömülü değildir; kullanıcı tarafından kendi bilgisayarına kurulur veya isteğe bağlı API anahtarıyla kullanılır:
* **Node.js** (OpenJS Foundation), **Python** (PSF License), **FFmpeg** (LGPL/GPL), **Playwright** (Apache 2.0), **GSAP** (Standard GreenSock License), **Faster-Whisper** (MIT License)
* **İsteğe Bağlı Medya/Ses Servisleri:** Wikimedia Commons, Coverr (`coverr.co/license`), Pexels API, Pixabay API, ElevenLabs API

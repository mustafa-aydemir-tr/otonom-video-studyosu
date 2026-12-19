# Otonom Video Stüdyosu v2.2 — Adım Adım Kurulum ve Kullanım Kılavuzu

> **Amaç:** Kod yazmadan, tasarım programlarıyla boğuşmadan; kendi bilgisayarınızda yerel render odaklı çalışarak yatay (`16:9` YouTube) ve dikey (`9:16` Reels/Shorts) eğitim videoları üretmek.
> **Desteklenen Yapay Zeka Arayüzleri:** Google Antigravity, Cursor, Windsurf, Claude Code, VS Code (Cline / Roo Code / Copilot).
> **Test Edilen Platform:** Windows 10/11 *(macOS/Linux uyumluluğu için `shell=True` kaldırılmış ve sistem fontu otomatik algılaması eklenmiştir).*

---

## v2.2 İLE NELER YENİLENDİ VE SAĞLAMLAŞTIRILDI?
- **Mutlak Kutu Yasağı (Zero-Box) & Motor Uyumu:** Tekdüze koyu yuvarlak köşeli SaaS/PowerPoint kartları yasaklandı; `CANLI_EDITOR`, `FINANSAL_GRAFIK` ve `G1_DEV_YAZI` dahil tüm üretici motorlar kutusuz açık tuvalle ve `html.escape()` korumasıyla hizalandı.
- **Sahte Varsayılan Veriler Temizlendi:** Eksik sahne parametrelerinde artık uydurma rakam basılmaz; motor açık hata vererek durur ve `--render-sonrasi` ile eksik `.mp4` çıktıları kesin `FAIL` sayılır.
- **İçerikten Doğan Özgün Görsel Dünya (`video-style-director` & `video-style-critic`):** Her video `style_ledger.py` mesafe kontrolü (`>= 0.55`) ile kendi konusundan özgün bir `style-brief.json` türetir; tam üretime geçmeden önce **2 Anahtar Kare** (`frame_lint.py` denetimli) sizin onayınıza sunulur.
- **Tekrarlanabilir Kurulum (`requirements.txt` + `kurulum_kontrol.py`):** Sabitlenen Python bağımlılıkları ve tek komutluk ortam doğrulama aracı eklendi.
- **7 Post-Render QA & Ses Hizalama Aracı:** `video_denetle.py` (`<= -1.5 dBTP` hedefi, `> -1.0 dBTP` kritik tavan), `kare_denetle.py`, `goz.py`, `ses_olc.py`, `efekt_profil.py`, `kelime_duzelt.py` (5 ms çözünürlüklü ses enerjisi hizalaması) ve `kesim_denetim.py`.
- **Gizlilik / Telemetri Koruması:** `.env.ornek` içinde `DO_NOT_TRACK=1` ve `HYPERFRAMES_NO_TELEMETRY=1` varsayılan önerisi eklendi.

---

## 1. BİLGİSAYARINIZA KURULACAK 4 ÜCRETSİZ TEMEL PROGRAM (TEK SEFERLİK)

### Adım 1: Node.js (LTS Sürümü)
1. **[nodejs.org](https://nodejs.org/)** adresine girin ve yeşil renkli **LTS** kurulum dosyasını indirip çalıştırın.
2. `Next -> Install` adımlarıyla kurulumu tamamlayın.
3. Doğrulama (PowerShell / Komut İstemi): `node -v`

### Adım 2: Python (`Add python.exe to PATH` İşaretli!)
1. **[python.org/downloads](https://www.python.org/downloads/)** adresinden kurulum dosyasını indirin ve açın.
2. **KRİTİK ADIM:** Kurulum penceresinin en altındaki **`[x] Add python.exe to PATH`** kutucuğunu **mutlaka işaretleyin** ve ardından **Install Now** butonuna tıklayın.
3. Doğrulama: `python --version`

### Adım 3: FFmpeg (Ücretsiz Ses ve Görüntü Birleştirici)
1. Windows Başlat menüsüne **PowerShell** yazıp açın ve şu komutu yapıştırıp Enter'a basın:
   ```powershell
   winget install Gyan.FFmpeg
   ```
2. Kurulum bitince pencereyi kapatıp yeniden açın ve doğrulayın: `ffmpeg -version`

### Adım 4: Yapay Zeka Çalışma Alanı
* **Google Antigravity**, **Cursor**, **Windsurf**, **Claude Code** veya **VS Code** programlarından dilediğinizi kurup açın.

---

## 2. BU PAKETİ BAŞLATMA ADIMLARI

1. İndirdiğiniz `video-studyo-paketi-v2.zip` dosyasını bilgisayarınızda kolay ulaşacağınız bir klasöre (örneğin `D:\video-studyo-v2` veya `Masaüstü\video-studyo-v2`) çıkartın.
2. Klasör içinde PowerShell/terminal açıp Python bağımlılıklarını ve ortam kontrolünü çalıştırın (veya AI editöründen yaptırın):
   ```powershell
   pip install -r requirements.txt
   playwright install chromium
   python araclar/kurulum_kontrol.py
   ```
3. Kullandığınız yapay zeka editöründe **`File -> Open Folder`** (Klasör Aç) menüsünden bu klasörü seçip sohbet ekranına şu komutu gönderin:
   > *"Çalışma alanındaki kuralları oku ve `araclar/kurulum_kontrol.py` ile ortamın hazır olduğunu doğrula."*
4. *(İsteğe Bağlı API ve Gizlilik Ayarı)* `.env.ornek` dosyasının adını `.env` yaparak Pexels/Pixabay/ElevenLabs anahtarlarınızı ekleyebilir ve `DO_NOT_TRACK=1` ile telemetriyi kapalı tutabilirsiniz. *(Not: Video render işlemi yereldir; ancak HTML şablonları GSAP/font CDN'i ve seçtiğiniz AI editörü internet/plan kotası gerektirir.)*

---

## 3. İLK VİDEONUZU ÜRETMEK İÇİN KOPYALA-YAPIŞTIR KOMUTLAR

* **Hızlı Örnek Test İçin:**
  > `"ornek-proje/ornek_storyboard.md dosyasındaki örnek senaryoyu v2 kurallarına göre 16:9 YouTube videosuna dönüştür."`
* **Yatay 16:9 YouTube Eğitim Videosu (İçerikten Doğan Stille) İçin:**
  > `"Bu metinden 16:9 yatay YouTube eğitim videosu üreteceğiz. Önce klişe ve nedensellik köprüsü kontrolü yap; style-brief.json ile 2 anahtar kareyi ve 6 sütunlu V4 storyboard tablosunu onayımıza sun."`
* **Dikey 9:16 Reels / Shorts Üretmek İçin:**
  > `"Bu metinden (veya mevcut ana videomun görsel dünyasını miras alarak) 9:16 dikey Reels/Shorts videosu üret."`
* **YouTube 16:9 / 9:16 Kapak Görseli Promptu Üretmek İçin:**
  > `"youtube-thumbnail-generator yeteneğini kullanarak bu video için 16:9 3'lü A/B/C kapak paketi (veya 9:16 Shorts seri kapak promptları) üret."`
* **Post-Render Kalite Kontrol & Ses Yaması İçin:**
  > `"Üretilen videoyu video_denetle.py ile denetle ve raporla."`

---

## 4. PAKET İÇİNDEKİ GÜNCEL v2 KLASÖR VE ARAÇ MİMARİSİ

* **`AGENTS.md` / `GEMINI.md` / `CLAUDE.md` & `.agents/rules/`:**
  - `produksiyon-anayasasi.md` (v2 Zero-Box, Açılış Tutma, Nedensellik Köprüsü ve QA anayasası)
  - `video-style-guard.md` (Her videoda özgün görsel dünya ve 2 anahtar kare koruyucusu)
* **`.agents/video-style/`:** `ledger.json` (tekrar önleme defteri) ve `taste.md` (kısıt/malzeme hafızası).
* **`.agents/skills/` (17 Uzman Yetenek Klasörü):**
  - `metinden-sahneye`, `metinden-reelse`, `video-style-director`, `video-style-critic` (`frame_lint.py`), `youtube-thumbnail-generator`, `hyperframes`, `hyperframes-cli`, `hyperframes-registry` (450+ bileşen), `motion-doctrine`, `cut-the-curve`, `seam-craft`, `oversized-cursor`, `captions-overlay`, `media-use`, `style-sampling`, `reverse-any-video`, `kare-ustasi`.
* **`araclar/` (Otomatik Python Motorları & QA):**
  - `denetim/`: `kelime_denetle.py`, `telaffuz_duzelt.py` & `telaffuz_sozlugu.json`, `sahne_denetle.py`, `video_denetle.py`, `kare_denetle.py`, `goz.py`.
  - `motor/`: `sahne_ureticisi.py` (kutusuz çoklu sahne fabrikası).
  - `ses/`: `ses_analiz.py`, `kelime_duzelt.py` (5 ms RMS hizalama), `kesim_denetim.py` (jump-cut denetimi), `ses_olc.py` (EBU R128/SNR), `efekt_profil.py`, `master_miksaj.py` (`-16 LUFS` + FFT konuşma oyuğu), `muzik_uret.py`.
  - `sfx/`: `sfx_uret.py` (16 prosedürel ses efekti motoru).
  - `gecisler/`: `gecis_yap.py` & `gl-transitions.json` (69 sinematik geçiş).
  - `stok/`: `stok_bul.py` (Wikimedia, Pexels, Pixabay kanıt medyası bulucu).
  - `referans/`: `sahne_bul.py` & `html_yap.py`.
  - `doktrin/`: `swiss_motion.md`.
* **`referanslar/`:** `OGRENILEN_STILLER.md`, `KAPAK_STIL_HAFIZASI.md` (16:9 çapa & S-01..S-06 9:16 seri havuzu).
* **`varliklar/`:** İsteğe bağlı kendi logonuz (`uzman_rozeti.png`), müziğiniz (`arkaplan_muzik.mp3`) veya kapanış videonuz (`kapanis_master.mp4`) için hazır klasör.

---

## 5. 12 ADIMLIK v2 İŞ AKIŞI KONTROL LİSTESİ

- [ ] **1.** `nodejs.org` üzerinden ücretsiz Node.js (LTS) kuruldu (`node -v`).
- [ ] **2.** `python.org` üzerinden **`Add python.exe to PATH`** işaretlenerek Python kuruldu (`python --version`).
- [ ] **3.** PowerShell'de `winget install Gyan.FFmpeg` komutuyla FFmpeg kuruldu (`ffmpeg -version`).
- [ ] **4.** Google Antigravity (veya Cursor / Windsurf / VS Code) açıldı.
- [ ] **5.** `video-studyo-paketi-v2.zip` klasöre çıkartıldı ve **`File -> Open Folder`** ile açıldı.
- [ ] **6.** `pip install -r requirements.txt`, `playwright install chromium` ve `python araclar/kurulum_kontrol.py` ile ortam doğrulandı.
- [ ] **7.** *(İsteğe Bağlı)* `.env.ornek` dosyası `.env` yapılarak API anahtarları ve `DO_NOT_TRACK=1` kaydedildi.
- [ ] **8.** *(İsteğe Bağlı)* Kendi rozetiniz/müziğiniz `varliklar/` klasörüne, örnek videolar `referanslar/` klasörüne eklendi.
- [ ] **9.** Uzmanlık metniniz yapıştırıldı; klişe, anlamsal akış köprüsü ve Türkçe TTS fonetik telaffuz kontrolü yapıldı.
- [ ] **10.** Ses kaydı eklendi; `ses_analiz.py` + `kelime_duzelt.py` (5 ms çözünürlüklü enerji analizi) ile kelime zamanları hizalandı.
- [ ] **11.** `video-style-director` ile konuya özgü `style-brief.json` ve `frame_lint.py` onaylı **2 Anahtar Kare** + V4 Storyboard onaylandı.
- [ ] **12.** Tüm sahneler render edilip `sahne_denetle.py --render-sonrasi` ve `video_denetle.py` ile doğrulandı; `-16.0 LUFS` Master MP4 + `.srt` + kapak promptları teslim alındı!

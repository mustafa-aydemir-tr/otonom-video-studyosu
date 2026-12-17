# Otonom Video Stüdyosu v2

> **Metin yazarları, danışmanlar, eğitmenler ve kendi alanının uzmanları için:** Tek satır kod yazmadan, tasarım programlarıyla boğuşmadan ve aylık abonelik ücreti ödemeden; kendi bilgisayarınızda bilgi ve uzmanlığınızı televizyon kalitesinde yatay (`16:9` YouTube) ve dikey (`9:16` Reels/Shorts) videolara dönüştüren `%100` yerel üretim sistemi.

---

## Tek Tıkla Ücretsiz İndir (v2.0)

GitHub arayüzü veya komut satırıyla uğraşmak istemiyorsanız aşağıdaki doğrudan indirme bağlantılarını kullanabilirsiniz *(üyelik veya bülten aboneliği şartı yoktur)*:

* **Hazır Stüdyo Paketi (ZIP — Her Zaman En Güncel Sürüm):**  
  `https://github.com/mustafa-aydemir-tr/otonom-video-studyosu/releases/latest/download/video-studyo-paketi.zip`
* **8 Sayfalık Görselli Kurulum ve Kullanım Kılavuzu (PDF):**  
  `https://github.com/mustafa-aydemir-tr/otonom-video-studyosu/releases/latest/download/Adim_Adim_Video_Studyo_Kilavuzu_v2.pdf`

*(Geliştiriciler için alternatif: `git clone https://github.com/mustafa-aydemir-tr/otonom-video-studyosu.git`)*

---

## Bu Sistem Nedir ve Kimler İçindir?

İçeriklerinizin kalitesine yakışır eğitim videoları üretmek için programcı ya da grafik tasarımcı olmanıza gerek yoktur. Bu paket; yapay zeka çalışma alanınıza (**Google Antigravity, Cursor, Windsurf, Claude Code veya VS Code**) profesyonel bir video yönetmeni anayasası, 17 uzman yetenek ve 21 otomatik Python ses/denetim aracı kazandırır:

* **%100 Ücretsiz Temel Altyapı:** Node.js, Python, FFmpeg, HyperFrames ve Playwright tabanlıdır; render başına kredi veya aylık kira maliyeti yoktur.
* **Jilet Gibi Türkçe Tipografi:** Difüzyon tabanlı video araçları gibi ekrandaki tabloları ve Türkçe karakterleri (`ı İ ğ Ğ ş Ş ç Ç ö Ö ü Ü`) eritmez; tüm başlık ve diyagramlar vektörel HTML5/CSS/GSAP ile Full HD (`1080p`, `30 FPS`) çizilir.
* **Konuşmaya Kilitli Akış & Dikişsiz Ses Yaması:** Ses kaydınızdaki kelime anlarını 5 ms hassasiyetle ölçer, grafikleri konuşma ritminize kilitler ve beğenmediğiniz tek bir cümleyi baştan ses almadan dikişsiz yamalama imkânı verir.

---

## v2.0 ile Neler Yenilendi?

| Alan | v1.0 | v2.0 Yeniliği |
| :--- | :--- | :--- |
| **Görsel Tasarım Felsefesi** | Sabit kartlar ve numaralı stil paleti | **Mutlak Kutu Yasağı (Zero-Box)** & `video-style-director` ile her videonun kendi konusundan doğan özgün görsel dünya (`style-brief.json`) |
| **Ön Onay & Kalite Kapısı** | Tüm sahneler tek seferde üretiliyordu | Tam üretime geçmeden **2 Anahtar Kare** (`frame_lint.py` geometri ve taşma denetimi) ile görsel onay kapısı |
| **Uzman Yetenek Sayısı** | 14 yetenek | **17 yetenek** (`video-style-director`, `video-style-critic`, `youtube-thumbnail-generator` eklendi) |
| **Post-Render QA & Ses** | Temel sahne ve ses kontrolü | **7 yeni araç:** `video_denetle.py`, `kare_denetle.py`, `goz.py`, `kelime_duzelt.py` (5 ms RMS), `kesim_denetim.py`, `ses_olc.py`, `efekt_profil.py` |
| **Anlatı & Kamera Disiplini** | Temel storyboard kuralları | **Nedensellik Köprüsü** ("pat diye geçiş" yasağı), **Açılış Tutma (3–60 sn)** ve **A-Roll `1.0x` Doğal Hız Kilidi** |
| **Kapak Stüdyosu** | Manuel kapak kurgusu | `youtube-thumbnail-generator` ile `16:9` A/B/C ve `9:16` Shorts oynatma listesi seri kapak promptları |

---

## 15 Dakikada Kurulum (4 Ücretsiz Program)

### 1. Bilgisayarınıza Kurulacak 4 Temel Araç (Tek Seferlik)
1. **Node.js (LTS):** [nodejs.org](https://nodejs.org/) üzerinden LTS sürümünü kurun (`node -v` ile doğrulayın).
2. **Python:** [python.org/downloads](https://www.python.org/downloads/) üzerinden indirirken kurulum ekranının en altındaki **`[x] Add python.exe to PATH`** kutucuğunu **mutlaka işaretleyin** (`python --version` ile doğrulayın).
3. **FFmpeg:** Windows PowerShell açıp `winget install Gyan.FFmpeg` komutunu çalıştırın; pencereyi yeniden açıp `ffmpeg -version` ile doğrulayın.
4. **Yapay Zeka Çalışma Alanı:** [Google Antigravity](https://antigravity.google/), [Cursor](https://www.cursor.com/), Windsurf, Claude Code veya [VS Code](https://code.visualstudio.com/) programlarından birini açın.

### 2. Paketi Başlatma (ZIP veya `git clone`)
1. Üstteki bağlantıdan `video-studyo-paketi.zip` arşivini indirip bilgisayarınızda bir klasöre çıkartın (veya `git clone` yapın).
2. Editörünüzde **`File -> Open Folder`** ile bu klasörü açın.
3. Sohbet penceresine ilk kez şunu yazın:
   > *"Çalışma alanındaki kuralları oku ve sistemin çalışması için gereken Python, Playwright veya HyperFrames paketleri eksikse kurulumunu tamamla."*
4. *(İsteğe Bağlı)* Ücretsiz Pexels/Pixabay stok medya veya ElevenLabs seslendirme anahtarınız varsa `.env.ornek` dosyasının adını `.env` yapıp anahtarlarınızı ekleyin.

Detaylı ekran görüntülü anlatım için paketin içindeki `KURULUM_REHBERI.md` ve `Adim_Adim_Video_Studyo_Kilavuzu_v2.pdf` dosyalarını inceleyebilirsiniz.

---

## Klasör Mimarisi

```text
video-studyo-paketi-v2/
├── AGENTS.md / GEMINI.md / CLAUDE.md          # Evrensel özerk yönetmenlik anayasası
├── KURULUM_REHBERI.md                         # Çevrimdışı adım adım kurulum kılavuzu
├── Adim_Adim_Video_Studyo_Kilavuzu_v2.pdf     # 8 sayfalık görselli PDF kılavuz
├── CREDITS.md / LICENSE / CHANGELOG.md        # Açık kaynak atıflar, lisans ve sürüm geçmişi
├── .env.ornek                                 # İsteğe bağlı Pexels, Pixabay, ElevenLabs şablonu
├── .agents/
│   ├── rules/                                 # produksiyon-anayasasi.md & video-style-guard.md
│   ├── video-style/                           # ledger.json & taste.md (tekrar önleme hafızası)
│   └── skills/                                # 17 uzman video, stil, hareket ve kapak yeteneği
├── araclar/
│   ├── denetim/                               # kelime_denetle, telaffuz_duzelt, sahne_denetle, video_denetle, kare_denetle, goz
│   ├── motor/                                 # sahne_ureticisi.py (kutusuz çoklu sahne fabrikası)
│   ├── ses/                                   # ses_analiz, kelime_duzelt, kesim_denetim, ses_olc, efekt_profil, master_miksaj, muzik_uret
│   ├── sfx/                                   # sfx_uret.py (16 prosedürel ses efekti motoru)
│   ├── gecisler/                              # gecis_yap.py & gl-transitions.json (69 geçiş)
│   ├── stok/                                  # stok_bul.py (Wikimedia, Pexels, Pixabay)
│   ├── referans/                              # sahne_bul.py & html_yap.py
│   └── doktrin/                               # swiss_motion.md
├── referanslar/                               # OGRENILEN_STILLER.md & KAPAK_STIL_HAFIZASI.md
├── varliklar/                                 # İsteğe bağlı marka rozeti, müzik ve kapanış klibi
└── ornek-proje/                               # Zero-Box uyumlu V4 örnek storyboard
```

---

## Kopyala-Yapıştır Başlangıç Komutları

* **Kurulum Sonrası İlk Test:**  
  `"ornek-proje/ornek_storyboard.md dosyasındaki örnek senaryoyu v2 kurallarına göre 16:9 YouTube videosuna dönüştür."`
* **Yatay 16:9 YouTube Videosu:**  
  `"Bu metinden 16:9 yatay YouTube eğitim videosu üreteceğiz. Önce klişe ve nedensellik köprüsü kontrolü yap; style-brief.json, 2 anahtar kare ve 6 sütunlu V4 storyboard tablosunu onayımıza sun."`
* **Dikey 9:16 Reels / Shorts:**  
  `"Bu metinden (veya mevcut ana videomun style-brief.json görsel dünyasını miras alarak) ilk 3 sn kırıcılı 9:16 dikey Reels/Shorts videosu üret."`
* **YouTube Kapak Promptları:**  
  `"youtube-thumbnail-generator yeteneğini kullanarak bu video için 16:9 3'lü A/B/C kapak paketi (veya 9:16 Shorts seri kapak promptları) üret."`
* **Post-Render Kalite Kontrol:**  
  `"Üretilen videoyu video_denetle.py ile denetle ve raporla."`

---

## Açık Kaynak Atıf ve Lisans

Bu projenin özgün kuralları, orkestrasyon betikleri ve dokümantasyonu **MIT Lisansı** (`LICENSE`) altındadır. Pakete dahil edilen veya uyarlanan açık kaynak yeteneklerin, ses varlıklarının ve teknik yaklaşımların eksiksiz lisans ve atıf listesi için [CREDITS.md](CREDITS.md) dosyasını inceleyin.

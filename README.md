# Otonom Video Stüdyosu v2.3

> **Metin yazarları, danışmanlar, eğitmenler ve kendi alanının uzmanları için:** Yapay zekâ kodlama ortamlarını (`Google Antigravity`, `Cursor`, `Windsurf`, `Claude Code`, `VS Code`) bir video yönetmeni çalışma alanına dönüştüren; yerel render odaklı, açık kaynaklı yatay (`16:9` YouTube) ve dikey (`9:16` Reels/Shorts) video prodüksiyon sistemi.

---

## Gerçek Çıktı Kanıtı (Bu Sistemle Üretilen Örnek Video)

Kurgu ve görselleştirme kalitesini teknik doküman okumadan doğrudan görmek için bu sistemle üretilmiş gerçek videoyu izleyebilirsiniz:

* **Örnek YouTube Videosu (`16:9`):** https://www.youtube.com/watch?v=ZGIHr24zHv4

---

## Tek Tıkla Ücretsiz İndir (v2.3)

Git veya komut satırıyla uğraşmak istemiyorsanız aşağıdaki doğrudan indirme bağlantılarını kullanabilirsiniz *(üyelik veya bülten aboneliği şartı yoktur)*:

* **Hazır Stüdyo Paketi (ZIP — Her Zaman En Güncel Sürüm):**  
  `https://github.com/mustafa-aydemir-tr/otonom-video-studyosu/releases/latest/download/video-studyo-paketi.zip`
* **8 Sayfalık Görselli Kurulum ve Kullanım Kılavuzu (PDF):**  
  `https://github.com/mustafa-aydemir-tr/otonom-video-studyosu/releases/latest/download/Adim_Adim_Video_Studyo_Kilavuzu_v2.pdf`

*(Geliştiriciler için alternatif: `git clone https://github.com/mustafa-aydemir-tr/otonom-video-studyosu.git`)*

---

## Bu Sistem Nedir ve Ne Değildir?

Bu proje klasik bir masaüstü video montaj programı değildir; **metninizi ve ses kaydınızı alan, yapay zekâ ajanı aracılığıyla sahne kurgusunu planlayan ve yerel render motorlarıyla video üreten bir prodüksiyon çalışma alanıdır.**

* **Çevrimdışı Render Odaklı Açık Mimari:** Render motoru (`HyperFrames` + `FFmpeg` + `Python`), yerel GSAP (`araclar/motor/vendor/gsap.min.js`) ve çevrimdışı Türkçe uyumlu tipografi yığınıyla bilgisayarınızda çalışır ve render başına kredi almaz. *(İlk kurulum, isteğe bağlı stok medya/TTS API çağrıları ve seçtiğiniz AI editörünün kendi model planı/kotası internet erişimi gerektirir.)*
* **Jilet Gibi Türkçe Tipografi:** Difüzyon tabanlı video araçları gibi ekrandaki tabloları ve Türkçe karakterleri (`ı İ ğ Ğ ş Ş ç Ç ö Ö ü Ü`) eritmez; tüm başlık ve diyagramlar vektörel HTML5/CSS/GSAP ile Full HD (`1080p`, `30 FPS`, `16:9` ve `9:16`) çizilir.
* **5 ms Çözünürlüklü Ses Enerjisi Analizi:** `ses_analiz.py` (`Faster-Whisper`) ile çıkarılan kelime zamanlarını `kelime_duzelt.py` aracılığıyla 5 ms çözünürlüklü ses enerjisi analiziyle iyileştirir, animasyonları Türkçe sınır-duyarlı konuşma eşlemesiyle akışa bağlar.

---

## v2.3 ile Neler Eklendi?

| Alan | v2.2 → v2.3 İyileştirmesi |
| :--- | :--- |
| **Polarite, Zemin & Font Kilidi** | `style_ledger.py` içine `ground_polarity` ardışık tekrar kilidi (`POLARITY_REPEAT`), `palette.base` mesafesi, font tekrarı cezası ve `add --keyframe` eklendi; `glass-blur` havuzdan kaldırıldı. |
| **Koyu/Renkli Zemin Uyumu** | `sahne_denetle.py` içindeki sabit `#F4F6F9` zorunluluğu kaldırıldı; koyu/renkli zeminler `style-brief.json` ile serbest bırakılırken koyu yuvarlak SaaS kutu yasağı korundu. |
| **Malzeme Reçeteleri** | Tek Malzeme Disipliniyle 10 kodlanabilir HyperFrames yüzey reçetesi, 6 hareket mekaniği ve 8 Türkçe tipografi çifti (`references/material-recipes.md`) eklendi. |
| **Yan Yana Mesafe Aynası** | `style_mirror.py`, yeni anahtar kareleri geçmiş PNG veya palet/tipografi özet karolarıyla `1920px` panoda yan yana karşılaştırır. |
| **Okunurluk & Görev Kapıları** | `frame_lint.py` içine `HAIRLINE` ve `UI_ZONE` uyarıları; `section-grammars.md` içine `Navigate/Clarify/Brand`, 9:16 `Stacked Vertical Split-Screen` ve Dünya Filtresi eklendi. |

## v2.2 ile Neler Sağlamlaştırıldı?

| Alan | v2.1 → v2.2 İyileştirmesi |
| :--- | :--- |
| **Çevrimdışı GSAP & Tipografi** | Tüm HTML şablonlarından `cdn.jsdelivr.net` ve `fonts.googleapis.com` bağımlılıkları kaldırıldı; yerel `araclar/motor/vendor/gsap.min.js` ve çevrimdışı Türkçe font yığınları bağlandı. |
| **Zero-Box + `9:16` + `style-brief.json`** | Kalan 5 şablon (`YIRTIK_KAGIT_KART`, `ESKIZ_SUTUN_GRAFIK`, `IKON_INSAN_ORANI`, `BASAMAK_MERDIVEN`, `NEDENSELLIK_KOPRUSU`) kutusuz açık tuvale taşındı; `16:9` / `9:16` çözünürlük ve `style-brief.json` tema desteği eklendi. |
| **Türkçe Kelime Kilidi & Zaman Şeması** | `kelime_zamanlarini_coz()` kısa kelimelerdeki yanlış pozitifleri önleyen Türkçe sınır-duyarlı eşlemeye ve açık `beats_goreceli` / `zamanlar_mutlak` şemasına geçti (`sfx_uret.py` ile uyumlu). |
| **QA & Paket Sağlamlaştırma** | `video_denetle.py` PEP 484 tip belirteçleri, `ffprobe` timeout, A/V drift kontrolü, çözünürlük doğrulaması, çift True Peak uyarı temizliği ve `--max-uyari-pano` (varsayılan `6`) eklendi; `araclar/` Python paketi hâline getirildi. |
| **Test, CI & Depo Hijyeni** | `pyproject.toml`, `.gitattributes` (Linguist vendor işaretleme), `tests/` birim test paketi (`unittest`/`pytest` uyumlu) ve GitHub Actions CI iş akışı eklendi. |

---

## Kurulum (Test Edilen Platform: Windows 10/11)

> *Not: Paket `shell=True` bağımlılığından ve sabit Windows font kilidinden arındırıldığı için macOS/Linux'ta da çalışacak şekilde düzenlenmiştir; uçtan uca test edilmiş ana ortam **Windows 10/11**'dir.*

### 1. Ön Gereksinimler (4 Ücretsiz Program)
1. **Node.js (LTS):** [nodejs.org](https://nodejs.org/) üzerinden LTS sürümünü kurun (`node -v`).
2. **Python (3.10+):** [python.org/downloads](https://www.python.org/downloads/) üzerinden indirirken **`[x] Add python.exe to PATH`** kutusunu mutlaka işaretleyin (`python --version`).
3. **FFmpeg:** Windows PowerShell'de `winget install Gyan.FFmpeg` çalıştırın; pencereyi yeniden açıp `ffmpeg -version` ile doğrulayın.
4. **Yapay Zeka Çalışma Alanı:** [Google Antigravity](https://antigravity.google/), [Cursor](https://www.cursor.com/), Windsurf, Claude Code veya [VS Code](https://code.visualstudio.com/).

### 2. Python Bağımlılıkları, Ortam Kontrolü ve Testler
Paketi klasöre çıkarttıktan (veya `git clone` yaptıktan) sonra proje klasöründe şu komutları çalıştırın:

```powershell
pip install -r requirements.txt
playwright install chromium
python araclar/kurulum_kontrol.py
python -m unittest discover -s tests -v
```

`SONUÇ: Tüm zorunlu bağımlılıklar hazır!` çıktısını gördüğünüzde stüdyonuz kurulmuştur.

---

## Gizlilik ve Telemetri Şeffaflığı

Paket içindeki `.agents/skills/media-use/` betikleri üst kaynak HyperFrames mimarisinden gelir ve kapatılmadığında varsayılan olarak ABD'deki PostHog sunucusuna anonim kullanım verisi gönderebilir. Bunu tamamen kapatmak için `.env.ornek` dosyasını `.env` olarak kopyalayıp şu iki satırı etkin tutmanız önerilir (örnek dosyada hazır gelir):

```env
DO_NOT_TRACK=1
HYPERFRAMES_NO_TELEMETRY=1
```

---

## Motor ve Klasör Mimarisi

```text
otonom-video-studyosu/
├── AGENTS.md / GEMINI.md / CLAUDE.md          # Evrensel yönetmenlik anayasası
├── KURULUM_REHBERI.md                         # Çevrimdışı adım adım kurulum kılavuzu
├── Adim_Adim_Video_Studyo_Kilavuzu_v2.pdf     # 8 sayfalık görselli PDF kılavuz
├── pyproject.toml / requirements.txt          # Python paket ve bağımlılık tanımları
├── .gitattributes                             # Linguist vendor işaretlemeleri
├── .github/workflows/ci.yml                   # GitHub Actions CI (Linux + Windows)
├── tests/                                     # Birim testleri (unittest / pytest)
├── LICENSE / NOTICE.md / CREDITS.md           # Saf MIT lisansı & üçüncü parti bildirimleri
├── .env.ornek                                 # API anahtarları ve DO_NOT_TRACK=1 şablonu
├── .agents/
│   ├── rules/                                 # produksiyon-anayasasi.md & video-style-guard.md
│   ├── video-style/                           # ledger.json & taste.md
│   └── skills/                                # 17 beceri paketi (material-recipes.md, style_mirror.py dahil)
├── araclar/
│   ├── kurulum_kontrol.py                     # Ortam ve bağımlılık doğrulayıcı (doctor)
│   ├── denetim/                               # kelime_denetle, telaffuz_duzelt, sahne_denetle, video_denetle, kare_denetle, goz
│   ├── motor/                                 # sahne_ureticisi.py + vendor/gsap.min.js (10 motor, 16:9 & 9:16)
│   ├── ses/                                   # ses_analiz, kelime_duzelt, kesim_denetim, ses_olc, efekt_profil, master_miksaj, muzik_uret
│   ├── sfx/                                   # sfx_uret.py (16 prosedürel ses efekti motoru)
│   ├── gecisler/                              # gecis_yap.py & gl-transitions.json (69 geçiş)
│   ├── stok/                                  # stok_bul.py (Coverr, Wikimedia Commons, Pexels, Pixabay + lisans metadata)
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
  `"Bu metinden 16:9 yatay YouTube eğitim videosu üreteceğiz. Önce klişe ve akış kontrolü yap; style-brief.json, 2 anahtar kare ve 6 sütunlu V4 storyboard tablosunu onayımıza sun."`
* **Dikey 9:16 Reels / Shorts:**  
  `"Bu metinden (veya mevcut ana videomun style-brief.json görsel dünyasını miras alarak) ilk 3 sn kırıcılı 9:16 dikey Reels/Shorts videosu üret."`
* **YouTube Kapak Promptları:**  
  `"youtube-thumbnail-generator yeteneğini kullanarak bu video için 16:9 3'lü A/B/C kapak paketi (veya 9:16 Shorts seri kapak promptları) üret."`
* **Post-Render Kalite Kontrol:**  
  `"Üretilen videoyu video_denetle.py ile denetle ve raporla."`

---

## Lisans ve Üçüncü Parti Bildirimleri

Bu projenin özgün kodları ve dokümantasyonu saf **MIT Lisansı** ([LICENSE](LICENSE)) altındadır. Pakette yer alan üçüncü parti açık kaynak bileşenlerin lisansları için [NOTICE.md](NOTICE.md) ve [CREDITS.md](CREDITS.md) dosyalarını inceleyin.

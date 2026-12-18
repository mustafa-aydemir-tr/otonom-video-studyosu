# Otonom Video Stüdyosu v2.1

> **Metin yazarları, danışmanlar, eğitmenler ve kendi alanının uzmanları için:** Yapay zekâ kodlama ortamlarını (`Google Antigravity`, `Cursor`, `Windsurf`, `Claude Code`, `VS Code`) bir video yönetmeni çalışma alanına dönüştüren; yerel render odaklı, açık kaynaklı yatay (`16:9` YouTube) ve dikey (`9:16` Reels/Shorts) video prodüksiyon sistemi.

---

## Gerçek Çıktı Kanıtı (Bu Sistemle Üretilen Örnek Video)

Kurgu ve görselleştirme kalitesini teknik doküman okumadan doğrudan görmek için bu sistemle üretilmiş gerçek videoyu izleyebilirsiniz:

* **Örnek YouTube Videosu (`16:9`):** https://www.youtube.com/watch?v=ZGIHr24zHv4

---

## Tek Tıkla Ücretsiz İndir (v2.1)

Git veya komut satırıyla uğraşmak istemiyorsanız aşağıdaki doğrudan indirme bağlantılarını kullanabilirsiniz *(üyelik veya bülten aboneliği şartı yoktur)*:

* **Hazır Stüdyo Paketi (ZIP — Her Zaman En Güncel Sürüm):**  
  `https://github.com/mustafa-aydemir-tr/otonom-video-studyosu/releases/latest/download/video-studyo-paketi.zip`
* **8 Sayfalık Görselli Kurulum ve Kullanım Kılavuzu (PDF):**  
  `https://github.com/mustafa-aydemir-tr/otonom-video-studyosu/releases/latest/download/Adim_Adim_Video_Studyo_Kilavuzu_v2.pdf`

*(Geliştiriciler için alternatif: `git clone https://github.com/mustafa-aydemir-tr/otonom-video-studyosu.git`)*

---

## Bu Sistem Nedir ve Ne Değildir?

Bu proje klasik bir masaüstü video montaj programı değildir; **metninizi ve ses kaydınızı alan, yapay zekâ ajanı aracılığıyla sahne kurgusunu planlayan ve yerel render motorlarıyla video üreten bir prodüksiyon çalışma alanıdır.**

* **Yerel Render Odaklı Açık Mimari:** Render motoru (`HyperFrames` + `FFmpeg` + `Python`) bilgisayarınızda çalışır ve render başına kredi almaz. *(Şeffaflık notu: HTML sahne şablonlarındaki GSAP/Google Fonts CDN bağlantıları, ilk kurulum ve seçtiğiniz AI editörünün kendi model planı/kotası internet erişimi gerektirir.)*
* **Jilet Gibi Türkçe Tipografi:** Difüzyon tabanlı video araçları gibi ekrandaki tabloları ve Türkçe karakterleri (`ı İ ğ Ğ ş Ş ç Ç ö Ö ü Ü`) eritmez; tüm başlık ve diyagramlar vektörel HTML5/CSS/GSAP ile Full HD (`1080p`, `30 FPS`) çizilir.
* **5 ms Çözünürlüklü Ses Enerjisi Analizi:** `ses_analiz.py` (`Faster-Whisper`) ile çıkarılan kelime zamanlarını `kelime_duzelt.py` aracılığıyla 5 ms çözünürlüklü ses enerjisi analiziyle iyileştirir, animasyonları konuşma akışına bağlar.

---

## v2.1 ile Neler Yenilendi ve Sağlamlaştırıldı?

| Alan | v2.0 → v2.1 İyileştirmesi |
| :--- | :--- |
| **Motor & Zero-Box Uyumu** | `sahne_ureticisi.py` içindeki eski yarışma varsayılan verileri silindi (eksik parametrede açık hata verir); `CANLI_EDITOR` ve `FINANSAL_GRAFIK` kutusuz açık tuvale taşındı; `G1_DEV_YAZI` üreticisi eklendi. |
| **Güvenlik & Platform** | Tüm HTML metinlerine `html.escape()`, FFmpeg metinlerine güvenli kaçış eklendi; `shell=True` kaldırıldı ve sistem fontu otomatik algılaması eklendi. |
| **QA & Ses Hizalama** | `sahne_denetle.py --render-sonrasi` ile eksik `.mp4` çıktıları kesin `FAIL` sayılır; `video_denetle.py` True Peak hedefi (`<= -1.5 dBTP`, kritik tavan `> -1.0 dBTP`) hizalandı. |
| **Tekrarlanabilir Kurulum** | Sabitlenmiş `requirements.txt` ve tek komutluk ortam doğrulayıcısı `araclar/kurulum_kontrol.py` eklendi. |
| **Lisans & Gizlilik Şeffaflığı** | `LICENSE` saf MIT metnine çevrildi, üçüncü parti bildirimleri `NOTICE.md` / `CREDITS.md` dosyalarına ayrıldı ve `DO_NOT_TRACK=1` telemetri koruması belgelendi. |

---

## Kurulum (Test Edilen Platform: Windows 10/11)

> *Not: Paket `shell=True` bağımlılığından ve sabit Windows font kilidinden arındırıldığı için macOS/Linux'ta da çalışacak şekilde düzenlenmiştir; uçtan uca test edilmiş ana ortam **Windows 10/11**'dir.*

### 1. Ön Gereksinimler (4 Ücretsiz Program)
1. **Node.js (LTS):** [nodejs.org](https://nodejs.org/) üzerinden LTS sürümünü kurun (`node -v`).
2. **Python (3.10+):** [python.org/downloads](https://www.python.org/downloads/) üzerinden indirirken **`[x] Add python.exe to PATH`** kutusunu mutlaka işaretleyin (`python --version`).
3. **FFmpeg:** Windows PowerShell'de `winget install Gyan.FFmpeg` çalıştırın; pencereyi yeniden açıp `ffmpeg -version` ile doğrulayın.
4. **Yapay Zeka Çalışma Alanı:** [Google Antigravity](https://antigravity.google/), [Cursor](https://www.cursor.com/), Windsurf, Claude Code veya [VS Code](https://code.visualstudio.com/).

### 2. Python Bağımlılıkları ve Ortam Kontrolü
Paketi klasöre çıkarttıktan (veya `git clone` yaptıktan) sonra proje klasöründe şu 3 komutu çalıştırın:

```powershell
pip install -r requirements.txt
playwright install chromium
python araclar/kurulum_kontrol.py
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
video-studyo-paketi-v2/
├── AGENTS.md / GEMINI.md / CLAUDE.md          # Evrensel yönetmenlik anayasası
├── KURULUM_REHBERI.md                         # Çevrimdışı adım adım kurulum kılavuzu
├── Adim_Adim_Video_Studyo_Kilavuzu_v2.pdf     # 8 sayfalık görselli PDF kılavuz
├── requirements.txt                           # Python paket bağımlılıkları
├── LICENSE / NOTICE.md / CREDITS.md           # Saf MIT lisansı & üçüncü parti bildirimleri
├── .env.ornek                                 # API anahtarları ve DO_NOT_TRACK=1 şablonu
├── .agents/
│   ├── rules/                                 # produksiyon-anayasasi.md & video-style-guard.md
│   ├── video-style/                           # ledger.json & taste.md
│   └── skills/                                # 17 beceri paketi (yönlendirme, stil, hareket, kapak)
├── araclar/
│   ├── kurulum_kontrol.py                     # Ortam ve bağımlılık doğrulayıcı (doctor)
│   ├── denetim/                               # kelime_denetle, telaffuz_duzelt, sahne_denetle, video_denetle, kare_denetle, goz
│   ├── motor/                                 # sahne_ureticisi.py (10 yerleşik motor + özel HyperFrames HTML sahneleri)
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

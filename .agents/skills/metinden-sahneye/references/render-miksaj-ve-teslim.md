# Render, Otomatik SFX, Master Miksaj ve Teslimat Protokolü (16:9)

## 1. Yerel Deterministik Render, Mekanik Denetim ve SFX
1. **Sahne Render:** Her sahne `python araclar\motor\sahne_ureticisi.py <proje_klasoru>` veya HyperFrames CLI ile doğrudan MP4'e dönüştürülür:
   ```bash
   npx hyperframes render . -c sahne02.html -o sahne02_motion.mp4
   ```
2. **Zorunlu Mekanik Denetim & QA:** Render sonrası mutlaka:
   ```bash
   python araclar\denetim\sahne_denetle.py <proje_klasoru> --render-sonrasi
   python .agents\skills\video-style-critic\scripts\frame_lint.py kompozisyon.html --seek-ratio 0.75 --png-dir shots/
   ```
   Bu kapı merkezlemeyi, eksiksiz MP4 üretimini ve kutusuz tuval kurallarını doğrular.
3. **Otomatik Çakışmasız SFX Üretimi (`0.22 sn` Çakışma Korumalı):**
   ```bash
   python araclar\sfx\sfx_uret.py --manifest visual_manifest.json sfx_auto.wav
   ```
   16 prosedürel ses motorundan sahne adımlarına (`zamanlar`) kilitli SFX kanalı üretilir.

---

## 2. Master Montaj ve FFT Konuşma Oyuklu Akustik Miksaj

1. **A-Roll Sahnesi:** Konuşmacı kamera klibi (`1.0x` doğal hız; açılış kancası / uygun yüzleşme anları).
2. **HyperFrames B-Roll & Yazar Rozeti:** Hareketli grafik sahneleri uç uca eklenir, sağ alta `uzman_rozeti.png` bindirilir (`overlay=1920-w-60:1080-h-40`).
3. **Otomatik Sinematik Sahne Geçişleri (`gecis_yap.py`):** Problemden çözüme `smoothleft`, yeni bölüme/ilkeye `BookFlip`, detay veriye `zoomin`.
4. **Standart Kapanış Sahnesi (Zorunlu Outro Kuralı):**
   - **HER YATAY VİDEONUN SONUNA İSTİSNASIZ** `varliklar/kapanis_master.mp4` eklenir.
   - Bu videoda Uzman / konuşmacı doğrudan kameraya bakarak: *"Videoyu faydalı bulduysanız beğenmeyi ve kanala abone olmayı unutmayın. Bir sonraki videoda görüşmek üzere!"* cümlesini söyler; konuşmayla eşzamanlı **Beğen • Abone Olundu • Zil Bildirimi** rozeti yer alır.
   - **Önemli Kural:** Kapanıştan önceki son hareketli grafik sahnesinde (ör. S14) tekrar "Abone Ol / Beğen" butonları koyulmaz; o sahne kilit özete, topluluk/yorum davetine ve **bitiş ekranındaki sıradaki videoya tek cümlelik yönlendirme köprüsüne** odaklanır.
5. **FFT Konuşma Oyuklu & Dinamik Ducking Master Miksaj (`master_miksaj.py`):**
   ```bash
   python araclar\ses\master_miksaj.py --konusma ses.wav --sfx sfx_auto.wav --zarf zarf.json --video birlesik_goruntu.mp4 --cikis final_master.mp4
   ```
   Arka plan müziğinde (`varliklar/arkaplan_muzik.mp3`) **`0.8–3 kHz` konuşma bandı FFT ile `-5.5 dB` oyulur (`konusma_oyugu`)**, konuşma varken müzik **`-40.0 LUFS` fısıltı yatağına** kısılır ve nihai video **`-16.0 LUFS` / `-1.5 dBFS TP`** EBU R128 standardında mühürlenir.

---

## 3. Render Sonrası QA ve Eşsiz Üretim Kodu (`__V07`) Kaydı

1. **Fiziksel & Görsel QA (`video_denetle.py`):**
   ```bash
   python araclar\denetim\video_denetle.py final_master.mp4 --sfx sfx_auto.wav --konusma ses.wav
   ```
   EBU R128, ses kırpılması, donuk/aykırı kareler ve açılış zaman-eksenli panosu (`goz_acilis.jpg`) doğrulanır.
2. **Eşsiz Üretim Kodu (`__V07`):** Sıradaki kod `analitik\katalog.json` (`sonraki_ana_kod`) dosyasından alınır; teslim edilen `.mp4` ve `.srt` sonuna `__V07` (kapak adayları `__V07-K1/K2/K3`) eklenir.
3. **Analitik DNA Kaydı:**
   ```bash
   python araclar\analitik\yt_analiz.py ekle --kod <V07> --seri <seri> --format long --mp4 <yol> --srt <yol> --test-hipotezi "..."
   ```
   Taslak DNA kaydı `durum: "yayin_bekliyor"` olarak işlenir.

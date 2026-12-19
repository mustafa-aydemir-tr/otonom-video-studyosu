# Dikey V4 Storyboard, Hibrit Mimari, Render ve Teslimat (9:16)

## Adım 2: Zorunlu V4 Storyboard Standardı ve Hibrit Mimari

* Her bölüm başlığında ses dosyası adı, süresi ve **tam seslendirme metni** yer alır.
* Uzun cümleler **3–6 saniyelik** hızlı kesimlere (`r01_a1.mp4`, `r01_a2.mp4`) bölünür.
* Değişmez 6 sütunlu tablo:
  `| Süre (sn) | O Anda Okunan Seslendirme Metni | Tür (🎥/🖼️/🖥️/✏️ G1_DEV_YAZI/CIZGI_ILLUSTRASYON) | Ne Bulacaksınız / İçerik | Dosya Adı | Ekrandaki Başlık & Alt Vurgu |`
* Sonunda `<proje>/varliklar/` için işaretlenebilir (`- [ ]`) toplama kontrol listesi verilir.

### Hibrit Mimari Kuralı
1. **Katalog Çekirdeği:** Önce `npx hyperframes catalog --query "<ingilizce_terim>" --json` ile ara, `npx hyperframes add <isim>` ile ekle (**Eşit Ağırlık / Simetri Kuralı** — seçim yalnızca sahnenin anlam yapısına göre yapılır):
   - *"Kod farkı / yazılım karşılaştırması"* ➔ `code-diff`
   - *"Yarışan çubuk grafik / büyüme"* ➔ `bar-chart-race` / `data-chart`
   - *"AI sohbet ekranı / mesajlaşma"* ➔ `ai-chat-reveal` / `chatgpt-exchange`
   - *"Öncesi / Sonrası karşılaştırması"* ➔ `before-after-wipe`
   - *"Para sayacı / gelir artışı"* ➔ `apple-money-count`
   - *"Mobil uygulama vitrini"* ➔ `app-showcase`
   - *"Spot ışığı / imleç hareketi"* ➔ `yt-feather-highlight` / `agent-cursor`
2. **Özgün Marka Giydirmesi:** İndirilen bileşeni `9:16` güvenli alana (`y=170px`–`y=1620px`) yerleştir; ana videonun `style-brief.json` dünyasına (bağımsızsa `video-style-director` çıktısına) uyarla; ilk 3 sn'de max 2–5 kelime tek odak, sıfır kart kalabalığı ve sıfır O-1..O-3 paragrafıyla konuşmaya milisaniyelik kilitle.
3. **Sıfırdan Kodlama:** Yalnızca katalogda karşılığı olmayan yüzleşme/kanca sahneleri (`✏️ G1_DEV_YAZI` / `CIZGI_ILLUSTRASYON` / `KAGIT_MUREKKEP_ESKIZ`) sıfırdan kutusuz dikey DOM olarak kodlanır.

---

## Adım 3: ElevenLabs Doğal Seslendirme Metni Teslimi
* Yerel TTS scriptiyle sentez önerilmez.
* ElevenLabs'a yapıştırılmaya hazır, etiketlerden arındırılmış, fonetik telaffuzlu temiz Türkçe düz metin teslim edilir; kullanıcı sesi `reels_ses.mp3` olarak bırakır.

---

## Adım 4: Akıllı Jump-Cut, Ses Zarfı ve Faster-Whisper (`ses_analiz.py`)
```bash
python araclar\ses\ses_analiz.py <reels_ses.mp3> --hedef <proje_klasoru>
python araclar\ses\ses_analiz.py --goster kelimeler.json
```
1. `>= 0.25 sn` nefes boşluklarını `8 ms` crossfade ile keser (`sessizlik_kes`),
2. 30 FPS ses şiddeti zarfını (`zarf.json`) çıkarır,
3. `faster-whisper` ile kelime başlangıç/bitiş saniyelerini (`kelimeler.json`) ve `altyazi.srt` dosyasını üretir.
* `visual_manifest.json` içindeki `zamanlar` / `vurgu_kelimeleri` doğrudan bu milisaniyelere kilitlenir.

---

## Adım 5: Dikey Kodlama, Geometri Denetimi ve Render
* Her sahne `1080×1920` kodlanır; GSAP süreleri ve `window.__sceneBeats` adımları `kelimeler.json`'a kilitlenir.
* Render sonrası zorunlu denetimler:
  ```bash
  python araclar\denetim\sahne_denetle.py <proje_klasoru> --render-sonrasi
  python .agents\skills\video-style-critic\scripts\frame_lint.py kompozisyon.html --seek-ratio 0.75 --png-dir shots/
  ```

---

## Adım 6: SFX, FFT Master Miksaj, QA ve Eşsiz Kod (`__V07-S01`) Kaydı
1. **Çakışmasız 16-Motorlu SFX (`0.22 sn` koruma):**
   ```bash
   python araclar\sfx\sfx_uret.py --manifest visual_manifest.json sfx_auto.wav
   ```
2. **Geçiş & Yazar Rozeti:** Dramaturjiye göre `gecis_yap.py` uygulanır ve dikey yazar rozeti eklenir.
3. **FFT Konuşma Oyuklu Master Miksaj (`0.8–3 kHz` `-5.5 dB` oyuk, `-40.0 LUFS` müzik yatağı, `-16.0 LUFS` master):**
   ```bash
   python araclar\ses\master_miksaj.py --konusma ses.wav --sfx sfx_auto.wav --zarf zarf.json --video birlesik_goruntu.mp4 --cikis Reels_01_Master.mp4
   ```
4. **Render Sonrası QA (`video_denetle.py`):**
   ```bash
   python araclar\denetim\video_denetle.py Reels_01_Master.mp4 --sfx sfx_auto.wav --konusma ses.wav
   ```
5. **Eşsiz Üretim Kodu & DNA Kaydı:** Sıradaki kod `analitik\katalog.json` dosyasından alınır (ana videodan türetilen `__V07-S01`, bağımsız tekil `__S01`):
   - `Reels_01_[Konu_Basligi]__V07-S01.mp4` (+ `.srt`)
   - `Reels_02_[Konu_Basligi]__V07-S02.mp4` (+ `.srt`)
   - `Reels_03_[Konu_Basligi]__V07-S03.mp4` (+ `.srt`)
   ```bash
   python araclar\analitik\yt_analiz.py ekle --kod <V07-S01> --ana-video <V07> --seri <seri> --format shorts --mp4 <yol> --srt <yol> --test-hipotezi "..."
   ```

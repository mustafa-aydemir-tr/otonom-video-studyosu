# Sistem Ekosistemi ve Öğrenen Referans Mimarisi

`metinden-sahneye` çağrıldığında yapay zeka aşağıdaki bileşenleri tek bir ekosistem olarak yürütür:

## 0. Sistem ve Klasör Köprüsü (Otomatik Çalışma Mekanizması)

1. **Ana Yönetici Anayasa:** `.agents\skills\metinden-sahneye\SKILL.md`. Senaryo akışını, süreleri ve montaj kurallarını yönetir.
2. **Resmi Hareket & Tasarım Motoru:** `.agents\skills\hyperframes\SKILL.md` (ve içindeki `look.md`, `motion.md`, `sound.md`, `presets/`).
3. **Gelişmiş Hareket, Doktrin ve Denetim Becerileri:**
   - `swiss-motion`: 12-kolonlu ızgara, kutusuz organik tuval (`video-style-director` & `video-style-critic`), başlık + alt vurgu hiyerarşisi, `uzman_rozeti`, O-1..O-3 küçük puntolu paragraf yasağı, tek sinyal rengi ve kararlı ease fiziği (`araclar/doktrin/swiss_motion.md`).
   - `kelime-denetle`: Senaryodaki yapay zeka klişelerini ve ucuz satış jargonunu sessizce temizleyen jüri filtresi (`araclar/denetim/kelime_denetle.py`).
   - `telaffuz-duzelt`: Seslendirme öncesi yabancı marka, platform ve teknoloji terimlerini (YouTube, AI, API, LLM, ElevenLabs vb.) TTS için Türkçe fonetik okunuşuna çeviren sözlük motoru (`araclar/denetim/telaffuz_duzelt.py`).
   - `stok-ve-kanit`: Tezi somutlaştıran düşünür portresi, arşiv belgesi veya 1080p atmosferik stok video arayıp Swiss karta kilitleyen motor (`araclar/stok/stok_bul.py`).
   - `gecis-motoru`: Sahneler arası anlamsal ilişkiye göre otomatik uygulanan 40+ xfade ve 208 WebGL geçişi (`araclar/gecisler/gecis_yap.py`).
   - `ses-analiz-motoru`: Ham sesi `-16 LUFS` normalize eden, akıllı jump-cut (`8 ms` crossfade), 30 FPS ses zarfı (`zarf.json`), `faster-whisper` kelime zaman damgaları (`kelimeler.json`) ve harici `.srt` altyazı üreten motor (`araclar/ses/ses_analiz.py`).
   - `sfx-motoru`: 16 prosedürel ses motoru (`tik`, `vurus`, `whoosh`, `fis`, `kut`, `sayac`, `zil`, `pop`, `para`, `kasa`, `karalama`, `cizgi`, `yukselis`, `dusus`, `gum`, `pirilti`, `yagmur`) ve `0.22 sn` öncelik bazlı çakışma önleyici (`araclar/sfx/sfx_uret.py`).
   - `master-miksaj-motoru`: Arka plan müziğinde `0.8–3 kHz` konuşma bandını FFT ile oyan (`konusma_oyugu`), `zarf.json` ile dinamik ducking (`-40.0 LUFS` fısıltı yatağı) uygulayan ve `-16.0 LUFS` EBU R128 master çıktı üreten motor (`araclar/ses/master_miksaj.py` & `araclar/ses/muzik_uret.py`).
   - `sahne-denetim-ve-qa`: Kutu boyutu, merkezleme, üst-alt boşluk ve mikro punto denetimi (`araclar/denetim/sahne_denetle.py --render-sonrasi`), tepe anı geometri kontrolü (`frame_lint.py`) ve post-render zaman panosu (`video_denetle.py` / `goz_acilis.jpg`).
   - `motion-doctrine`: Hollywood kamera sürekliliği, vektör yasası ve boşta sallanma (idle wobble) yasağı.
   - `cut-the-curve`: Hız eşlemeli 5 sinematik geçiş dikişi (zoom-through, waterfall cut, rack-focus) ve kademeli şelale tipografi girişi.
   - `oversized-cursor`: Arayüz, terminal ve kod demolarında izleyicinin gözünü yönlendiren macOS imleç protogonisti.
   - `captions-overlay`: Editoryal altyazı entegrasyonu (drop/rail/embed modeli).
   - `style-sampling`: Özel video türleri (Finance, Science, Collage Explainer) tarz şablonları.
   - `reverse-any-video`: Beğenilen herhangi bir videoyu kare kare inceleyip koda dökme kılavuzu.
   - `youtube-thumbnail-generator`: Yatay 16:9 YouTube ve dikey 9:16 Shorts kapak görselleri için CTR odaklı doğal dil promptları üreten beceri (`.agents/skills/youtube-thumbnail-generator/SKILL.md`).
4. **Hazır Blok Kütüphanesi:** `hyperframes_motion\compositions\` klasörü. Her sahne burada kurulu hazır bloklardan (`code-typing`, `flowchart`, `data-chart`, `kinetic-type`, `mk-specs-list`, `mk-progress-stat`, `cinematic-zoom`) birine dayanarak üretilir.
5. **Çalışma ve Render Alanı:** `hyperframes_motion\` klasörüdür. HTML kodları burada derlenir ve `npx hyperframes render` burada çalıştırılır.
6. **Yazar Rozeti:** `uzman_rozeti.png` doğrudan ana dizindedir ve montajda video üzerine bindirilir.
7. **Analitik Hafıza Ön-Okuması (`ogrenimler.md`):** Yeni bir yatay video planlamasına başlamadan önce `analitik\ogrenimler.md` tam okunur ve aktif `watch` (`TEST EDİLİYOR`) maddelerinden **en az biri** bu videonun `test_hipotezi` olarak seçilir.

---

## Öğrenen Referans Sistemi: Artımlı Damıtma ve Önbellek (Incremental Learning Hub)

Sistem `referanslar\` havuzunu **token israfı yapmadan ve sıfır gecikmeyle** çalışan akıllı bir önbellekleme mimarisiyle kullanır:
* `referanslar/videolar/`: Beğenilen video kurguları, geçiş dinamikleri, HyperFrames motion hareket ritimleri (Örn: `referans1.mp4`).
* `referanslar/grafikler/`: Beğenilen infografik, şema, tipografi, grid ve tablo tasarımları.
* `referanslar/gorseller/`: Beğenilen renk, kontrast ve editoryal kompozisyon örnekleri.
* `referanslar/OGRENILEN_STILLER.md`: Çıkarılan kuralların, renk kodlarının, hareket ilkelerinin tek bir yerde biriktiği yaşayan hafıza dosyası.
* `referanslar/.reference_index.json`: Hangi dosyaların daha önce incelendiğini tutan takip manifestosu.

### Akıllı Çalışma Prensibi (Token & Hız Optimizasyonu):
1. **Her Seferinde Tüm Klasör Taranmaz (Sıfır Token İsrafı):** Antigravity her sahne tasarımında klasördeki eski video ve dosyaları baştan açıp token tüketmez. Doğrudan `OGRENILEN_STILLER.md` içindeki damıtılmış kuralları baz alır.
2. **Tek Seferlik İnceleme (Inspect Once, Remember Forever):** Klasöre yeni bir referans dosyası eklendiğinde manifestodan kontrol edilir. Yalnızca **yeni eklenen o tek dosya** incelenir; renk paleti, hareket dinamiği veya kurgu kuralı `OGRENILEN_STILLER.md` dosyasına kalıcı kural olarak eklenir ve dosya manifestoya kaydedilir.
3. **Maksimum Hız ve Tutarlılık:** Bu sayede yeni bir video senaryosu yazılırken sistem hafızadaki güncel kurallarla en optimize HyperFrames tasarımlarını ve kurumsal renk standartlarını üretir.

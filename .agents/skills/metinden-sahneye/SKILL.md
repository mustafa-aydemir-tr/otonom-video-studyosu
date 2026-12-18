---
name: metinden-sahneye
description: >-
  Metin yazarlığı, düşünce liderliği, bülten veya makale metinlerini profesyonel bir
  yatay 16:9 YouTube AV (Audio/Visual) senaryosuna dönüştürür; uygun yere Uzman Yazar doğrudan
  kameraya bakarak konuşma sahneleri (A-Roll) ve 100% HyperFrames kod güdümlü motion graphics
  (HTML/CSS/GSAP) ile sesli MP4 videoya render edilmesini sağlar. Kullanıcı metin verip
  "video üreteceğiz", "sahneleştir", "storyboard çıkar", "metni videoya çevir", "görsel senaryo yap"
  veya "bu metinden video üret" dediğinde yatay video için mutlaka kullan. (Dikey reels/shorts
  istendiğinde metinden-reelse skill'i kullanılır).
---

# Metinden Sahneye: 100% HyperFrames & A-Roll Yatay YouTube Video Kılavuzu

Bu skill, metin yazarlığı ve düşünce liderliği içeriklerini **yatay (16:9 - 1920x1080) YouTube formatında**, kelimelerden vektörel hareketli grafiklere ve uygun yerlerde doğrudan kameraya bakan yazar sahnelerine dönüştürme anayasasıdır.

> [!NOTE]
> Kullanıcı "Dikey reels videosu üret", "reels yap", "reels çıkar" dediğinde bu skill yerine **`metinden-reelse`** skill'i devreye girer.

---

## 0. SİSTEM VE KLASÖR KÖPRÜSÜ (OTOMATİK ÇALIŞMA MEKANİZMASI)

Bu skill çağrıldığında yapay zeka şu bileşenleri birbiriyle bağlantılı tek bir ekosistem olarak okur ve yürütür:
1. **Ana Yönetici Anayasa:** Bu dosya (`.agents\skills\metinden-sahneye\SKILL.md`). Senaryo akışını, süreleri ve montaj kurallarını yönetir.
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

---

## 1. TEMEL KURAL: GÖRSEL VE VİDEO YAYIN KURALLARININ İPTALİ (100% HYPERFRAMES MİMARİSİ)

### A. Yapay Zeka Görsel & Video Difüzyon Yasağı (Kesin ve Kalıcı Olarak İptal Edildi)
* **İptal Edilenler:** Midjourney, Flux, Google Flow, Kling, Runway, Vibes.ai vb. yapay zeka görsel üretim ve Image-to-Video difüzyon araçları bu iş akışında **TAMAMEN İPTAL EDİLMİŞTİR**.
* **İptal Gerekçesi (Neden Yasaklandı?):**
  1. **Eriyen Harfler ve Uzaylı Alfabesi:** Video difüzyon modelleri grafik ve metinleri deforme eder, okunaksız hale getirir.
  2. **Karakter ve Yaş Tutarsızlığı:** Profesyonel dijital pazarlamacı yerine rastgele melankolik, yaşlı veya tutarsız figürler üretir.
  3. **Katı Süre Uyuşmazlığı:** AI video araçlarının sabit 5s/8s/10s süreleri gerçek konuşma sesinin dalga boylarına asla uymaz, senkronu bozar.
  4. **İstenmeyen Ses/Müzik Kirliliği:** AI video motorları arka plana istenmeyen müzik basar.
* **Sonuç:** Kullanıcıya kesinlikle görsel üretim promptu (Midjourney/Flux) veya video üretim promptu (Kling/Flow vb.) **VERİLMEZ**.

---

### B. İki Meşru Sahne Türü

Videodaki tüm sahneler yalnızca aşağıdaki 2 türden biri olabilir:

#### 1. Tür A: A-Roll (Uzman / Konuşmacı Doğrudan Kameraya Bakarak Konuşma Sahnesi)
* **Ne Zaman ve Nerede Kullanılır:**
  - Yalnızca **uygun yere**: Açılış kancasında (Hook) veya izleyiciyle derin bağ kurulan, doğrudan meydan okunan kilit güven/yüzleşme anlarında.
* **Karakter ve Duruş:**
  - Uzman / konuşmacı doğrudan kameraya, izleyicinin göz hizasına bakarak konuşur.
  - Otoriter, net, modern dijital pazarlama profesyoneli duruşu.
  - Senkron dudak hareketi ve temiz stüdyo ses kaydı.
* **Katı Süre Sınırı:**
  - Konuşma süresi **ideal olarak 6-9 saniye** olmalı, **asla 10 saniyeyi geçmemelidir**.
* **Sıklık:**
  - 0–3 dakikalık videolarda: Yalnızca 1 adet (genellikle Açılış Hook).
  - 3–10 dakikalık videolarda: En fazla 2 adet (Açılış + Kapanış/Zirve yüzleşmesi).
  - Doğal olarak 10 saniyenin altına bölünemiyorsa avatar kullanılmaz; o sahne de HyperFrames'e devredilir.

#### 2. Tür B: 100% HyperFrames Motion Graphics (Kod Güdümlü Dinamik Sahne)
* **Kapsam:** Avatar sahnesi hariç, videodaki **GERİYE KALAN TÜM SAHNELER** istisnasız HyperFrames ile üretilir.
* **Render Motoru:** `npx hyperframes` (Yerel Chrome & FFmpeg destekli, deterministik, HTML5/CSS/GSAP MP4 render).
* **Neleri İçerir:**
  - Kavramsal modeller, zihin matrisleri (2x2 Quadrant).
  - Stratejik dönüşüm çerçeveleri (A noktasından B noktasına köprü).
  - Çoklu sütun mimarisi (Sağlık, Kariyer, Servet gibi 3 Temel Sütun).
  - Kitle modelleri, rezonans şemaları, yüzleşme kartları.
  - Kinetik tipografi, dinamik sayaçlar, yükselen grafik barları.
* **Teknik Standart:**
  - Çözünürlük: **1920x1080** (Landscape, 16:9).
  - Kare Hızı: **30 FPS**.
  - Renk Paleti: Her video için `video-style-director` (`style-brief.json`) tarafından türetilen kutusuz açık/dokulu yüzey ve kontrollü tek sinyal rengi (varsayılan açık çalışma zemini `#F4F6F9` + mikro-grid). Asla yuvarlak köşeli koyu lacivert/siyah SaaS kartı (`#0F172A + border-radius`) veya çiğ mor/neon kullanılmaz.
  - Tipografi: Swiss / Editorial typography (`Segoe UI`, `-apple-system`, `Roboto`).
  - Dil: Doğrudan kusursuz Türkçe tipografi (`lang="tr"`, Latin-ext desteği).

---

## 2. GÖRSEL TEKDÜZELİK YASAĞI VE RESMİ HYPERFRAMES BLOK KATALOĞU (ANTI-MONOTONY RULE)

> [!CAUTION]
> **"İki Koyu Kart / Slayt Tekrarı" Yasağı:**  
> Art arda gelen sahnelerde veya aynı videoda sürekli "koyu ızgara zemin üzerinde iki tane yuvarlak köşeli kutu" şablonunu tekrar etmek KESİNLİKLE YASAKTIR. Bu durum videoyu hazır slayt gösterisine çevirir ve izleyiciyi sıkar. Her sahne metnin yapısına uygun farklı bir görsel blok mimarisiyle kodlanmalıdır.

### A. Sahne Türlerine Göre Kullanılacak Resmi HyperFrames Blokları

HyperFrames motorundaki hazır bloklar ve tasarım dilleri projemize entegre edilmiştir (`compositions/` ve `.agents\skills\hyperframes\`):

| Blok Adı | Ne İşe Yarar? | Hangi Sahnelerde Kullanılır? |
| :--- | :--- | :--- |
| **`code-typing`** | Terminalde kod ve komutların harf harf canlı yazıldığı, yanıp sönen imleçli gerçekçi hacker/IDE arayüzü. | Kurulum adımları, Python/Node komutları, kod mimarisi, Antigravity komut satırı sahneleri. |
| **`flowchart`** | Birbirine hareketli SVG hatları ve parlayan veri nabızlarıyla bağlı akış şeması. | Sistemin genel mimarisi, 4 temel aracın birbirine veri aktarımı, süreç adımları. |
| **`decision-tree`** | Dallanan hiyerarşik ağaç yapısı ve karar noktaları. | Klasör düzeni (`├── .agents`, `├── sesim.wav`), karar matrisleri, strateji ağaçları. |
| **`kinetic-type`** | Cesur, devasa ve dinamik tipografi; harflerin patlayarak ekrana kilitlenmesi. | Zıtlıklar (Dichotomy), açılış kancaları, iddialı sloganlar, büyük kavramsal sorular. |
| **`data-chart` & `nyt-graph`** | New York Times editoryal veri estetiği; matematiksel netlikte SVG eğrileri ve grafikler. | Ses frekans/dalga formu analizleri, büyüme grafikleri, karşılaştırmalı istatistikler. |
| **`mk-specs-list`** | Apple tarzı minimalist teknik özellikler ve parametre listesi. | Sistem gereksinimleri, kurallar listesi, dosya formatları. |
| **`mk-progress-stat`** | Dinamik canlı sayaçlar ve milisaniyelik ilerleme çubukları. | Zaman damgaları, ses senkron sayaçları (`0.00s -> 21.24s`), başarı yüzdeleri. |
| **`cinematic-zoom`** | Derinlikli kamera zumu ve optik odak kayması. | Detaydan bütüne geçişler, kilit anlara odaklanma. |

---

### B. Resmi Hareket & Tasarım Anayasası (`look.md` & `motion.md` Standartları)

1. **"Arrive Slow, Leave Clean":**
   - Ekrana girişler uzun kuyruklu güçlü yaylanmalarla (`expo.out`, `power4.out`, `back.out(1.4)`) kararlı iner.
   - Çıkışlar ise girişten %40-50 daha kısa ve temiz olur (`power3.in`).
   - Her nesnenin aynı hızda (0.5s) girip çıkması ("flat default") yapay zeka işi gibi hissettirdiği için yasaklanmıştır.
2. **Kelime Bazlı Tipografi Odaklanması:**
   - Düz slayt metni yerine; kelimeler konuşmanın ritmine göre `blur(6px) -> 0` ve opaklık `0 -> 1` ile hece hece netleşir (`mk-callout-highlight`).
3. **Deterministik Kodlama Kuralı:**
   - Asla unseeded `Math.random()`, `Date.now()`, CSS transition veya zamanlayıcı (`setTimeout`) kullanılmaz.
   - Her kare timeline zamanının (`t`) deterministik bir fonksiyonu olmalıdır.
4. **Bileşen Kök Sözleşmesi:**
   - Her HTML dosyası kök div'inde şu nitelikleri taşımak zorundadır:
     `<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="TAM_SURE">`

---

## 3. DÖRT TEMEL DİNAMİK HAREKET UNSURU (HYPERFRAMES STANDARDI)

HyperFrames ile üretilen her sahnede aşağıdaki 4 dinamik hareket unsuru konuşmanın ritmine göre kodlanır:

1. **Sonsuz Tuvalde Akıcı Kamera Hareketi (Infinite Canvas Camera Flow):**
   Açık gri (`#F4F6F9`), mikro-grid dokulu editoryal uzayda kameranın ilgili kartlara doğru yumuşak kayması veya ölçeklenmesi (`gsap.to(..., { scale, x, y })`).
2. **Akan Enerji ve Bağlantı Hatları (Flowing Splines & Data Pulses):**
   Kavramları ve kutuları bağlayan vektörel SVG hatları üzerinde saniyeye göre çizilen konturlar (`strokeDashoffset: 0`) ve parlayan enerji akışları.
3. **Öğe Vurgulama ve Dinamik Odak (Focus Box & Breathing Glow):**
   Konuşmacı metinde ilgili kavrama geldiğinde (örneğin *"sağlıkta..."* dediğinde), o kart altın sarısı bir ışıma (`box-shadow: 0 0 45px rgba(255, 222, 67, 0.45)`) ile parlar ve öne çıkar.
4. **Dinamik Sayaçlar ve Kinetik Grafikler (Kinetic Counters & Growth Bars):**
   Rakamlar konuşmayla senkron olarak sıfırdan hedefe sayar; grafik barları ve büyüme eğrileri cümlenin vurgu anında yükselir.

---

## 3. SİNEMATİK GÖRSEL BÜTÜNLÜK VE ALTYAZI KURALLARI

### A. Gömülü Altyazı YASAĞI (No Burned-in Subtitles)
* **Kalıcı Kural:** Video görüntüsünün üzerine asla kalıcı (hardcoded/burned-in) altyazı basılmaz!
* **Gerekçe:** İzleyicinin zihinsel yorgunluğu sıfırlanır, odak doğrudan hareketli grafiklere ve sese verilir. Ekran saf Netflix/Apple belgeseli kalitesinde kalır.
* **Harici Altyazı (.SRT):** Montaj sırasında ses dalga boylarıyla tam örtüşen harici bir `.srt` dosyası otomatik üretilir.
* **Yazar Rozeti:** Her sahnede sağ alt köşede minimalist yazar rozeti (`uzman_rozeti.png` - Uzman Yazar / Dijital Pazarlama Uzmanı / Yazar) yer alır.

### B. Anti-Literal Kuralı (Mecaz Algılama)
* Fikir ve strateji kavramları fiziksel nesnelerle karıştırılamaz:
  - ❌ *"Dönüşüm köprüsü"* denilince halat köprü çizilmez; A ve B durumları arasındaki stratejik aşamalar kodlanır.
  - ❌ *"Dönüşüm çerçevesi"* denilince inşaat/bina çizilmez; editoryal analitik kartlar kodlanır.
  - ❌ *"Herkese seslenmek"* denilince dünya haritası çizilmez; tek odak vs. dağınık kalabalık zıtlığı kodlanır.

### C. AV Storyboard Kalite Anayasası: 5 Yönetmenlik İlkesi
1. **"Kelime Eşleme" Yasağı — "Çatışma ve Alt Metin" Kuralı:** Görsel, kelimenin kendisine değil; cümlenin altındaki iç çatışmaya ve dramaturjiye hizmet eder.
2. **"Parfüm / Borsa Reklamı" Testi (Klişe & "Ne Alaka?" Turnusolü):** Sahne bir banka, borsa veya parfüm reklamında sırıtmadan kullanılabiliyorsa o sahne derhal reddedilir. Yalnızca yazarın özgün fikrine ait olmalıdır.
3. **V4 Storyboard Tablosunda ZORUNLU "O Anda Okunan Seslendirme Metni" Sütunu ve 4–7 Saniye Klip Kuralı:** Her satırda o saniyelerde okunan birebir cümle yer alır; böylece seçilen klip/görsel ile konuşulan cümlenin uyumu anında doğrulanır ve hiçbir klip ekranda 15–30 saniye sabit kalmaz.
4. **Retorik Sorularda ve Yüzleşmelerde Kamera Kuralı:** Yazar izleyiciye soru yönelttiğinde sahne iki zıt kutbu (dichotomy) karşılaştırır ve sorunun ağırlığını ekranda hissettirir.
5. **Dört Somut Görsel Arketip:** Mikro-Eylem, Görsel Zıtlık (Dichotomy), Kavramsal Netlik (Diyagram/Şema), Psikolojik Yüzleşme.

---

## 4. ÖĞRENEN REFERANS SİSTEMİ: ARTIMLI DAMITMA VE ÖNBELLEK (INCREMENTAL LEARNING HUB)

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

---

## 4B. AÇILIŞ (İLK 10–60 SN), MAKALE TERSİNE ÇEVİRME VE YAYIN/SEO KAPISI

Bu bölümdeki kurallar hem senaryo yazımında hem sahneleme/kurguda **zorunludur** (makale mantığıyla uzun girizgâh yapıp ilk dakikada izleyici kaybetmeyi engeller):

### A. Makale Tersine Çevirme (Girizgâh & Yol Haritası Yasağı)
* Kaynak metin makale, bülten veya düşünce yazısıysa; giriş paragrafı, tarihçe, *"ben kimim / 25 yıllık deneyim"* ve *"bugün şunları göreceğiz / bu videonun yol haritası"* bölümleri **senaryodan kesilir**.
* Otorite veya deneyim vurgusu gerekiyorsa, yalnızca **ilk somut değer verildikten sonra** içeride en fazla **1 kısa cümle** olarak geçirilir.

### B. İlk 10 Saniye & İlk 60 Saniye Bütçesi (Zorunlu Açılış Mimarisi)
1. **`0–5 sn` (Tık Doğrulama & Kanca):** İzleyicinin başlığa neden tıkladığını ilk cümlede doğrula; doğrudan onun yaşadığı problem, iç çatışma veya şaşırtıcı gerçekle başla.
2. **`5–15 sn` (Bedel / Gerilim):** Bu hatanın veya sorunun izleyiciye neye mal olduğunu tek net cümleyle somutlaştır (**yol haritası listesi yasaktır**).
3. **`15–60 sn` (İlk Somut Değer / 1. Madde):** 1. dakikaya gelmeden mutlaka **ilk uygulanabilir içgörüye, canlı örneğe veya 1. maddeye** girilmiş olur. İlk 60 saniyede en az **8–12 görsel değişim / sahne kesmesi** planlanır (hiçbir kare 5–6 saniyeden uzun sabit kalmaz).

### C. Üretim Öncesi Başlık / Arama Köprüsü & Yayın Kontrol Kapısı
* Storyboard ve seslendirme metni onaylanmadan önce **3 başlık adayı** üretilir; en az biri **yüksek hacimli arama köprüsü** (`dijital pazarlama`, `içerik üretmek`, `sosyal medya yönetimi`, `kişisel marka`, `youtube eğitim` vb.) ile **somut engel kaldırma / süre-sonuç vaadini** birleştirir (gerektiğinde vidIQ üzerinden skor/hacim kontrolü yapılır).
* Seçilen başlık ve gerçek kanıt (`Proof`) üzerinden `youtube-thumbnail-generator` becerisiyle doğrudan bu çalışma alanında **3'lü A/B/C `16:9` kapak görseli promptları** üretilir.
* Teslimat çıktısına mutlaka kısa bir **Yayın Kontrol Notu** eklenir: önerilen **oynatma listesi** + bitiş ekranında yönlendirilecek **hedef video**.

---

## 5. ÇALIŞMA İŞ AKIŞI

### Adım 1: Milisaniyelik Ses Analizi (`ses_analiz.py`) ve Zorunlu V4 Storyboard Standardı (6 Sütunlu & Cümle Zamanlı)
Ses dosyası geldiğinde ilk iş olarak `python araclar\ses\ses_analiz.py <ses_dosyasi> --hedef <proje_klasoru> --en-az-sn 0.65` çalıştırılır (`ses.wav`, `zarf.json`, `kelimeler.json`, `transkript.txt` ve `altyazi.srt` otomatik üretilir). Kelime zamanlarını görmek için `--goster kelimeler.json` kullanılır ve her sahnenin `visual_manifest.json` içindeki `zamanlar` / `vurgu_kelimeleri` dizisi doğrudan bu kelime saniyelerine kilitlenir.

> [!IMPORTANT]
> **Değişmez V4 Storyboard Formatı (`produksiyon-anayasasi.md` Bölüm 9):**
> Kullanıcıya sunulan her storyboard **her seferinde aşağıdaki V4 Storyboard yapısında** olmak zorundadır:
> 1. **Mevcut Ses Dosyalarına Göre Bölümleme (`S01.mp4`, `S02.mp3` – `SXX.mp3`):** Yeniden seslendirme yaptırılmaz. Her sahne başlığının altında o ses dosyasının **tam seslendirme metni** yer alır (`> **Tam Seslendirme (S02.mp3):** "..."`).
> 2. **Hızlı Kurgu (Maksimum 4–7 Saniye Klip Süresi) & Çoklu Klip Desteği:** Hiçbir klip ekranda 15–30 saniye sabit kalmaz; uzun cümleler bile **4–7 saniyelik** alt kesimlere (`s02_a1.mp4`, `s02_a2.mp4`, `s02_a3.mp4`) bölünür. Kullanıcı tek satır için `s08_c1.mp4`, `s08_c2.mp4` şeklinde birden fazla klip bırakırsa süre otomatik eşit bölünür.
> 3. **Özgün Görsel Dünya & Kutusuz Sahne Mimarisi (`video-style-director` & `video-style-critic`):**
>    - Yuvarlak köşeli koyu lacivert/siyah SaaS kartları (`E-2..E-6` kutuları), kutu içinde çerçeveli kutular ve `01-02-03` eşit kart dizileri **kesinlikle yasaktır**.
>    - Her yeni videoda görsel dünya `.agents\skills\video-style-director\SKILL.md` iş akışıyla doğrudan senaryonun kendi nesnelerinden (`vernacular_world`) türetilir, `style_ledger.py check` (`>= 0.55`) ile önceki videolardan uzaklığı doğrulanır ve tüm sahneler kodlanmadan önce **yalnızca 2 anahtar kare** üretilip `frame_lint.py` (`--seek-ratio 0.75`) ile denetlenir.
>    - Hikâye/metafor anlarında (`story` grameri) jenerik stok insan klibi yerine konuya özel sinematik çizgi/illüstrasyon sahneleri ve kutusuz tipografi kullanılır; A-Roll konuşma videolarının hızı (`setpts != 1.0`) asla değiştirilmez.
> 4. **Değişmez 6 Sütunlu Sahne Tablosu:**

| Süre (sn) | O Anda Okunan Seslendirme Metni | Tür | Ne Bulacaksınız / İçerik (Görsel / Klip) | Dosya Adı | Ekrandaki Başlık & Sarı Alt Başlık |
|---|---|---|---|---|---|
| **0.0 – 5.0** *(5.0s)* | *"Eğer bir şirkette gün boyunca e-postalar yazıyor, raporlar hazırlıyor..."* | 🎥 | Ofiste bilgisayarda hızlıca e-posta/rapor yazan kurumsal çalışan | `s02_a1.mp4` | — |
| **5.0 – 10.2** *(5.2s)* | *"...sunumlar kurguluyor ve yöneticilerinizi ikna etmeye çalışıyorsanız..."* | 🎥 | Toplantı odasında ekranda sunum yapan kişi | `s02_a2.mp4` | — |
| **15.3 – 19.8** *(4.5s)* | *"Tek eksik parça, o kelimelerin arkasına kaldıraç koymamış olmanızdır."* | ✏️ G1_DEV_YAZI | *(Kutusuz dokulu açık tuval üzerinde dev editoryal tipografi — Zero-Box)* | — | **Kelimelerin Arkasına Kaldıraç** / alt vurgu: *1x Efor ➔ 100x Etki* |

5. **Toplama Kontrol Listesi:** Storyboard'un sonunda `<proje>/varliklar/` klasörüne bırakılacak `🎥 Klipler`, `🖼️ Görseller` ve `🖥️ Ekran Kayıtları` işaretlenebilir (`- [ ]`) kontrol listesi olarak verilir.

---

### Adım 2: HİBRİT MİMARİ PROTOKOLÜ (Katalog Çekirdeği + Özgün Marka Giydirmesi)
**Zorunlu Kural:** Video sahneleri üretilirken "körlemesine sıfırdan yazma" veya "ham hazır şablon kullanma" hatalarına düşülmez; **HİBRİT MODEL** bağlayıcı kuraldır:
1. **Katalog Çekirdeği (Ne Zaman Katalog?):** Matematiksel hesaplamalar, yarışan grafikler (`bar-chart-race`), kod farkları (`code-diff`), 3D mock-up (`app-showcase`), WebGPU shader'ları ve sinematik geçişler için tekerlek yeniden icat edilmez; katalogdan çağrılır (`npx hyperframes add <isim>`).
2. **Özgün Marka Giydirmesi (Zorunlu Aşama):** İndirilen bileşen asla varsayılan yabancı/koyu şablon haliyle bırakılmaz; videonun `style-brief.json` görsel dünyasına (kutusuz dokulu açık yüzey, kontrollü sinyal rengi, editoryal tipografi, konuşma ritmine tam kilitli GSAP timeline) giydirilir.
3. **Sıfırdan Kodlama (Ne Zaman Sıfırdan?):** Yalnızca soru-cevap kartları, konuşmacı diyalog panelleri ve editoryal anlatım sahneleri sıfırdan hafif DOM olarak kodlanır.

#### Otomatik Tetikleme & Eşleştirme Tablosu:
| Kullanıcı / Senaryo İfadesi | Tetiklenen HyperFrames Yapıtaşı | Tür | Açıklama |
| :--- | :--- | :---: | :--- |
| **"Kod farkı", "iki kod arasındaki fark", "kod değişimi"** | `code-diff` | Block | İki kod bloğu arasındaki farkları satır satır yeşil/kırmızı diff ile animasyonlu gösterir. |
| **"Yarışan çubuk grafik", "sıralama değişimi", "zaman serisi"** | `bar-chart-race` | Block | Zaman aktıkça sıralaması değişen dinamik çubuk grafik. |
| **"Veri grafiği", "istatistik", "çizgi grafik"** | `data-chart` / `mk-line-graph` | Block | NYT tarzı tipografi ve animasyonlu veri eğrileri. |
| **"AI sohbet ekranı", "yapay zeka cevap versin", "chat akışı"** | `ai-chat-reveal` / `chatgpt-exchange` | Block | Kelime kelime akan yapay zeka mesajlaşma simülasyonu. |
| **"Öncesi ve sonrası", "karşılaştırma sürgüsü"** | `before-after-wipe` | Component | İki görsel veya arayüz arasında interaktif silme/karşılaştırma efekti. |
| **"Para sayacı", "finansal artış", "kazanç patlaması"** | `apple-money-count` | Block | $0'dan hedef rakama Apple tarzı dinamik sayaç ve patlama. |
| **"Mobil uygulama", "3D telefon ekranı", "app vitrini"** | `app-showcase` | Block | 3 boyutlu süzülen telefon ekranlarında uygulama gösterimi. |
| **"Film greni", "ekran çizgileri", "CRT / retro doku"** | `grain-overlay` / `yt-screen-warp` | Component | Görüntüye analog ekran ve doku derinliği katan katman. |
| **"Spot ışığı", "belirli bir yeri aydınlat"** | `yt-feather-highlight` | Component | Odaklanılan alan dışını karartıp hedefe yumuşak ışık düşürür. |
| **"Kartın içine dalış", "derinlikli geçiş"** | `zoom-through-transition` | Component | Odak kartının içine zoom yaparak bir sonraki sahneye dikişsiz geçer. |

#### Protokol İş Akışı:
1. **Arama:** Eşleşme aramak için: `npx hyperframes catalog --query "<ingilizce_terim>" --json`
2. **Projeye Ekleme:** `npx hyperframes add <bilesen_adi>`
3. **Markaya Uyarlama:** İndirilen bileşenin renk değişkenleri `#F4F6F9` açık tema veya kurumsal altın/zümrüt paletine bağlanır, sahne süresine göre kilitlenir.
4. **Sıfırdan Kodlama:** Yalnızca katalogda birebir karşılığı olmayan özgün editoryal sahneler için sıfırdan HTML/GSAP yazılır.

---

### Adım 3: HyperFrames HTML5/CSS/GSAP Kodlama ve Uyarlama
Her Tür B sahnesi bağımsız bir HTML dosyası olarak kodlanır veya eklenen yapıtaşları monte edilir (`sahne02.html`, `sahne03.html`...):

* **Konteyner Standardı:**
```html
<div
  id="root"
  data-composition-id="main"
  data-start="0"
  data-duration="SURE_SANIYE"
  data-width="1920"
  data-height="1080"
  data-fps="30"
>
  <!-- Kartlar, SVG Şemalar, Sayaçlar -->
</div>
```

* **GSAP Timeline Standardı:**
```javascript
const tl = gsap.timeline({ paused: true });
// Konuşmayla milisaniyelik senkron animasyonlar...
tl.to({}, { duration: 0.01 }, EXACT_DURATION); // Tam süre kilidi
window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;
tl.seek(0);
```

---

### Adım 3: Yerel Deterministik Render, Otomatik SFX ve Kontak Sayfası Denetimi (`sahne_ureticisi.py` & `sahne_denetle.py`)
1. Her sahne `python araclar\motor\sahne_ureticisi.py <proje_klasoru>` veya HyperFrames CLI ile doğrudan MP4'e dönüştürülür:
   ```bash
   npx hyperframes render . -c sahne02.html -o sahne02_motion.mp4
   ```
2. **Zorunlu Mekanik Denetim & QA:** Render sonrası mutlaka `python araclar\denetim\sahne_denetle.py <proje_klasoru> --render-sonrasi` ve `frame_lint.py` çalıştırılır. Bu kapı tüm sahnelerin merkezlemesini, eksiksiz MP4 üretimini ve kutusuz tuval kurallarını doğrular.
3. **Otomatik Çakışmasız SFX Üretimi:** `python araclar\sfx\sfx_uret.py --manifest visual_manifest.json sfx_auto.wav` komutuyla 16 prosedürel ses motorundan sahne adımlarına (`zamanlar`) kilitli ve `0.22 sn` çakışma korumalı SFX kanalı üretilir.

---

### Adım 4: Master Montaj ve FFT Konuşma Oyuklu Akustik Miksaj (`master_miksaj.py`)
Tüm parçalar birleştirilir:
1. **A-Roll Sahnesi:** Konuşmacı kamera klibi (açılış kancası / uygun yüzleşme anları).
2. **HyperFrames B-Roll & Otomatik Kareye Kilitli SFX:** Tüm hareketli grafik sahneleri uç uca eklenir, sağ alta `uzman_rozeti.png` bindirilir (`overlay=1920-w-60:1080-h-40`).
3. **Otomatik Sinematik Sahne Geçişleri:** Sahneler arası geçişte yapay zeka metnin bağlamına göre geçişi kendisi seçer (Problemden Çözüme geçişte `smoothleft`, yeni bölüme/ilkeye geçişte `BookFlip`, detay veriye inişte `zoomin`) ve `gecis_yap.py` ile bağlar.
4. **Standart Kapanış Sahnesi (Zorunlu Outro Kuralı):**
   * **HER VİDEONUN SONUNA İSTİSNASIZ** `varliklar/kapanis_master.mp4` eklenir.
   * Bu videoda Uzman / konuşmacı doğrudan kameraya bakarak:  
     *"Videoyu faydalı bulduysanız beğenmeyi ve kanala abone olmayı unutmayın. Bir sonraki videoda görüşmek üzere!"*  
     cümlesini söyler ve konuşmayla eşzamanlı tıklanan, yazar rozetiyle kusursuz uyumlu hareketli **Beğen &bull; Abone Olundu &bull; Zil Bildirimi** rozeti yer alır.
   * **Önemli Kural:** Kapanış videosundan önceki son hareketli grafik sahnesinde (örneğin S14) gereksiz yere tekrar "Abone Ol / Beğen" butonları koyulmaz; o sahne konunun kilit özetine, topluluk/yorum davetine ve **bitiş ekranındaki ilgili sıradaki videoya tek cümlelik yönlendirme köprüsüne** odaklanır, hemen peşinden `kapanis_master.mp4` gelir.
5. **FFT Konuşma Oyuklu & Dinamik Ducking Master Miksaj (`master_miksaj.py`):**
   * Görüntü birleştirildikten sonra ses miksajı zorunlu olarak `python araclar\ses\master_miksaj.py --konusma ses.wav --sfx sfx_auto.wav --zarf zarf.json --video birlesik_goruntu.mp4 --cikis final_master.mp4` komutuyla yapılır.
   * Bu motor arka plan müziğinde (`varliklar/arkaplan_muzik.mp3`) **`0.8–3 kHz` konuşma bandını FFT ile `-5.5 dB` oyar (`konusma_oyugu`)**, `zarf.json` üzerinden konuşma varken müziği **`-40.0 LUFS` fısıltı yatağına** kısar ve nihai videoyu sıkı EBU R128 (`-16.0 LUFS`, `-1.5 dBFS TP`) standardında mühürler.
6. **Render Sonrası Fiziksel & Görsel QA (`video_denetle.py`):**
   * Teslim öncesi son `.mp4` üzerinde `python araclar\denetim\video_denetle.py final_master.mp4 --sfx sfx_auto.wav --konusma ses.wav` çalıştırılarak EBU R128, ses kırpılması, donuk/aykırı kareler ve açılış zaman-eksenli panosu (`goz_acilis.jpg`) doğrulanır.

---

## 6. YOUTUBE UZUN VİDEO TEMPO, NEFES PAYI VE ÇOK BÖLÜMLÜ DERLEME PROTOKOLÜ (C1 MİMARİSİ)

Reels/Shorts videoları mobil kaydırma hızına göre (`0.05–0.25 sn` boşluklu, yoğun bilgi sıkıştırmalı) kurgulanır; ancak **yatay uzun YouTube videosu bambaşka bir dinleme psikolojisine sahiptir.** Uzun videolarda izleyicinin bilgi altında ezilmemesi ve anlatımın "koştur koştur" olmaması için aşağıdaki kurallar kalıcı olarak uygulanır:

### A. Akustik Tempo ve Nefes Payı Standartları
* **Sohbet Temposu Hedefi:** Uzun YouTube anlatımlarında ve geçiş yorumlarında ideal konuşma temposu **`~105–120 WPM`** aralığındadır; kesintisiz konuşma blokları kısa tutulur.
* **Nefes & Sindirme Oranı:** Toplam video süresinin yaklaşık **`%16–20`’si** doğal nefes ve cümle sonu boşluklarından oluşmalıdır. Dakikada en az **`1.5–2.5` kez `≥ 1.0 saniye`** süreli zihinsel sindirme duraklaması bırakılır.
* **Alt Sahne Boşluk Enjeksiyonu:** Eğer kaynak sahneler (örneğin Reels klipleri) başı/sonu tıraşlanmış halde geliyorsa, her alt sahne (`s01 → s02 → s03`) geçişinin ek yerine mutlaka **`0.7–1.0 sn` görsel yerleşme ve nefes payı** eklenir; sahne `0.15 sn` içinde kesilip yenisine atlanmaz.
* **Kontrollü Ama Hızlı Açılış Kuralı:** YouTube uzun videosu `00:00`’da yapay şok/alarm ile başlamaz; ancak asla uzun "yol haritası" veya "bugün şunları göreceğiz" girizgâhı da yapmaz. İlk **`0.50 sn`** temiz ses/görüntü girişinin hemen ardından ilk 5–15 saniyede doğrudan tık doğrulaması ve izleyicinin problemi verilir, 15–60. saniye içinde ilk somut maddeye/örneğe girilir (bkz. Bölüm 4B).
* **Nedensellik Köprüsü & "Pat Diye Geçiş" Yasağı:** Bir gözlem veya durumdan yeni bir kavrama, terime ya da istatistiğe asla doğrudan ("pat diye") atlanmaz. Önce `6–12` kelimelik tek bir nedensellik köprüsü (*"Bunun nedeni..."*, *"Çünkü..."*, *"Bu yüzden..."*) ile neden-sonuç bağı kurulur, ardından veri/terim verilir (`❌ "...verileriniz hatalı değil. Sıfır tıklama %68'e dayandı."` → `✅ "...verileriniz hatalı değil. Bunun nedeni, kullanıcıların siteye girmeden yanıtı arama ekranında okuması. Sıfır tıklama oranı %68'e dayandı."`). Her bölüm son cümlesiyle sonraki bölümü açar (Domino Köprüsü) ve ana tezi dağıtan yan argümanlar (ör. ilgisiz reklam/detay cümleleri) ElevenLabs üretimi öncesinde kesilir.

### B. Çok Bölümlü / Shorts Derlemelerinde ZORUNLU "C1 Mentor Köprü Modeli"
Birden fazla kısa videoyu veya ayrı mekanizmayı tek bir uzun YouTube videosunda birleştirirken klipler **ASLA ardı ardına ham şekilde yapıştırılmaz**. Google Flow/dudak senkronu zorlukları nedeniyle uzun ara kamera çekimleri yerine pratik ve yüksek kaliteli **C1 (Yalnızca Ses + 16:9 Tam Ekran Köprü Sahnesi)** modeli uygulanır:

1. **Bölüm Açılış & Ön Hazırlık Köprüsü (`8–15 sn`):**
   - Sağdaki dikey oynatıcı çerçevesi ekrandan kalkar; 16:9 tam ekranda sade, ferah **Bölüm Başlığı + 1 Temel Soru** gösterilir.
   - Anlatıcı, sakin sohbet tonunda (`~105 WPM`) konuyu çerçeveler ve vaka klibine pas atar.
2. **Vaka / Analiz Gösterimi (`45–90 sn`):**
   - Stüdyo yan panelli sahne (`16:9` sol indeks + sağ `576x1024` oynatıcı) açılır ve ilgili analiz klibi nefes payları korunarak oynatılır.
3. **Sindirme & Geçiş Köprüsü (`10–15 sn` + `1.0–1.5 sn` sessiz/müzikli durak):**
   - Analiz biter bitmez hemen sonraki bölüme geçilmez; **`1.0–1.5 sn` sindirme sessizliği** verilir.
   - Ardından tekrar tam ekran köprü kartına dönülerek `1–2` cümlelik çıkarım ve sonraki mekanizmaya doğal merak bağlantısı kurulur.
* **ElevenLabs / Seslendirme Metni Kuralı:** Köprü metinleri konuşmacıya tamamen **düz, temiz, akıcı Türkçe** olarak verilir; `[pause]` gibi yapay etiketler yazılmaz, cümle aralarındaki nefes durakları paragraf kırılımlarıyla ve montajda bırakılan gerçek sessizliklerle sağlanır.


---
name: metinden-reelse
description: >-
  Metin yazarlığı, düşünce liderliği veya makale metinlerini 9:16 dikey formata uygun,
  her biri kendi başına bağımsız ve bütünlüklü 1, 2 veya 3 adet profesyonel Reels/Shorts
  videosuna dönüştürür; konuşmacı avatarı olmadan, 100% kod güdümlü HyperFrames
  (HTML/CSS/GSAP), Python ve FFmpeg ile render edilmesini sağlar. Kullanıcı "dikey reels videosu üret",
  "reels yap", "reels çıkar", "metinden reels üret" veya dikey video istediğinde mutlaka kullan.
---

# Metinden Reelse: 100% HyperFrames Dikey Reels & Shorts Kılavuzu

Bu skill; makale, bülten veya düşünce liderliği metinlerini **dikey formata (9:16 - 1080x1920)** uyarlayarak, metnin uzunluğuna ve tematik kırılımlarına göre **1, 2 veya 3 adet bağımsız ve bütünlüklü Reels/Shorts videosu** üreten profesyonel üretim motorudur.

---

## 1. YÖNLENDİRME VE TETİKLENME KURALI (ROUTING PROTOKOLÜ)

* **Kullanıcı "Video üreteceğiz", "metni videoya çevir", "storyboard çıkar" dediğinde:**
  👉 **[`metinden-sahneye`](.agents/skills/metinden-sahneye/SKILL.md)** devreye girer (Yatay 16:9, YouTube formatı, uygun yere konuşan avatar dahil).
* **Kullanıcı "Dikey reels videosu üret", "reels yap", "reels üret", "bu metinden reels çıkar", "shorts yap" dediğinde:**
  👉 **`metinden-reelse`** devreye girer (Dikey 9:16, 1080x1920, 1-3 adet bağımsız Reels, **SIFIR AVATAR**, 100% HyperFrames).

---

## 2. TEMEL ANAYASA: DİKEY REELS İLKELERİ

### A. SIFIR AVATAR KURALI (Konuşmacı Sahnesi Olmayacak)
* **Kesin Kural:** Reels videolarında Uzman / konuşmacı doğrudan kameraya bakarak konuşma sahnesi (A-Roll avatar) **KESİNLİKLE YER ALMAZ**.
* **Gerekçe:** Mobil dikey tüketimde izleyici dikkat süresi çok kısadır. İlk saniyeden son saniyeye kadar dikkat dinamik, zengin, hipnotize edici editoryal hareketli grafikler, şemalar ve kinetik tipografi ile tutulur.
* **Üretim Motoru:** Videonun **%100'ü istisnasız HyperFrames** (HTML5 / CSS / GSAP) ile kodlanır; Python ve FFmpeg ile deterministik olarak MP4'e render edilir.

### B. TAM ANLAMSAL BAĞIMSIZLIK İLKESİ (Autonomy Principle)
* **Kritik Kural:** Üretilen her bir Reels videosu, orijinal makaleyi hiç okumamış ve diğer videolardan tamamen habersiz bir izleyici için **kendi başına eksiksiz, anlaşılır ve tatmin edici bir bütünlükte** olmak zorundadır.
* **Yasaklar:**
  - ❌ *"Bir önceki videoda bahsettiğimiz gibi..."* diyerek başlamak YASAKTIR.
  - ❌ Fikri yarıda kesip *"Devamı bir sonraki videoda"* demek YASAKTIR.
  - ❌ Bağlamsız, havada kalan ara paragrafları video yapmak YASAKTIR.
* **Doğrusu (Her Reels İçin 3'lü Mikro-Dramaturgi — İlk 3 Saniye Kırıcı Kuralı):**
  1. **Kanca ve Ters Köşe Önce (`0–3 sn`):** Eleştirilecek klişe veya yanlış örnek **asla 0. saniyede söylenmez** (izleyici tık tuzağı sanıp anında kaydırır). İlk cümlede ters köşe veya izleyicinin kendi deneyimini/hissini yakalayan gerilim verilir; klişe/yanlış örnek `4–6. saniyede` **kanıt** olarak gösterilir. Makale girizgâhı ve *"bugün şunu anlatacağım"* girişi yasaktır.
  2. **Gelişme & Gövde (`3–32 sn`):** Tek bir mekanizma, zıtlık veya somut örnekle meseleyi netleştirir.
  3. **Vuruş & Kapanış (`32–48 sn`):** İzleyicinin cebine koyacağı tek ve net bir ana fikirle biter.
  4. **Nedensellik Köprüsü ("Pat Diye Geçiş" Yasağı):** `35–48 sn`'lik hızlı dikey kurgularda bile bir kanca veya durumdan yeni bir terime/istatistiğe doğrudan ("pat diye") atlanmaz; arada mutlaka `5–10` kelimelik tek bir nedensellik köprüsü (*"Bunun nedeni..."*, *"Çünkü..."*, *"Bu yüzden..."*) kurulur.

* **İlk 3 Saniye Görsel Disiplini (Scroll-Stopper Karesi) & Süre Sınırı:**
  - İlk sahne **en fazla `2.5–3.5 saniye`** sürer (asla `10–13 sn` tek kare sabit kalmaz).
  - İlk karede **maksimum 2–5 kelime**, **tek odak noktası** yer alır; bildirim kartı yığını, mekanizma etiketi veya alt açıklama satırı kalabalığı **kesinlikle yasaktır**.
  - **Ana Video Görsel Dünyası Mirası:** Shorts bir ana YouTube videosundan tek başına anlamlı parça olarak kesilip/uyarlanıp üretiliyorsa, **ana videonun görsel dünyasını (`style-brief.json`) aynen korur** (zorla başka bir temaya/renge çevrilmez; bağımsız tekil Reels üretiliyorsa `video-style-director` ile konuya özgü kutusuz görsel dünya türetilir). İlk karede bu görsel dünya içinde güçlü tipografik kontrast ve tek odak sağlanır.
  - **İdeal Süre:** Hedef Short/Reels süresi **`35–48 saniye`**dir (`60+` saniyeye sarkan "mini makale" anlatımları bölünür).

### C. ELEVENLABS SESLENDİRME PROTOKOLÜ (DOĞAL VE DÜZ METİN STANDARDI)
* **Yerel TTS Yasağı:** Bu çalışma alanında robotik yerel TTS araçları (`seslendir.py`, Edge-TTS vb.) KESİNLİKLE KULLANILMAZ ve kullanıcıya asla "seslendirme sentezini ben yapacağım / seslendir.py çalıştıracağız" denilmez.
* **Kullanıcı Klon Sesi:** Seslendirme, kullanıcının ElevenLabs'taki kendi ses klonu ile yapılır.
* **Doğal ve Düz Metin İlkesi (Yapay Etiket Yasağı):**
  - ElevenLabs'ın yapay, abartılı veya reklam spikeri gibi aşırı coşkulu konuşmasına yol açan köşe parantezli etiketler (`[challenging]`, `[excited]`, `[confident]`, `[pause]` vb.) ve SSML kodları KESİNLİKLE KULLANILMAZ.
  - Metin; düşünce liderliği, sakin, güven veren ve samimi bir editoryal anlatıma uygun, tamamen **doğal, akıcı, temiz ve sade Türkçe** olarak verilir.
  - Vurgular yapay komutlarla değil; cümlenin kendi anlam gücü, doğal virgüller ve nokta duraklamalarıyla sağlanır.
  - **Fonetik Telaffuz Standardı:** Seslendirme metninde geçen yabancı marka, platform ve teknik kısaltmalar (`araclar/denetim/telaffuz_duzelt.py`) sözlüğüyle ElevenLabs'a Türkçe fonetik okunuşuyla (Yutup, Ey Ay, Ey Pi Ay, İlevın Lebs, Klod) verilir; ekrandaki kinetik tipografi ve altyazıda ise özgün yazılışları korunur.
* **İş Akışı:** Temiz ve düz metin kullanıcıya verilir -> Kullanıcı sesi ElevenLabs'ta üretip `reels_ses.mp3` olarak bırakır -> Sistem ses dalgasını ve sürelerini ölçer -> HyperFrames animasyon süreleri bu sese milisaniyelik kilitlenir.

---

## 3. METİN UZUNLUĞUNA GÖRE BÖLÜMLEME MATRİSİ (1, 2 veya 3 REELS)

Kullanıcı bir metin paylaştığında, sistem metnin uzunluğunu ve mantıksal sütunlarını analiz ederek kaç adet Reels üretileceğine **otomatik** karar verir:

| Metin Uzunluğu | Ses Süresi | Reels Sayısı | Tematik Dağılım & Yapı |
| :--- | :--- | :---: | :--- |
| **Kısa** (< 150 kelime) | 35 - 48 sn (hedef) | **1 REELS** | **Tekil Vuruş:** Tek bir ana fikir, net bir problem-çözüm çerçevesi ve güçlü bir kapanış. |
| **Orta** (150 - 300 kelime) | 60 - 120 sn | **2 REELS** | **İki Ayrı Derinleşme:**<br>• *Reels 1:* Teşhis & Zihniyet Paradoksu (Kime sesleniyorsunuz, kitle yanılgısı).<br>• *Reels 2:* Çözüm Mekanizması & Eylem Çerçevesi (A'dan B'ye köprü, dönüşüm). |
| **Uzun** (> 300 kelime) | 120 - 180+ sn | **3 REELS** | **Üç Bağımsız Başyapıt:**<br>• *Reels 1:* Hedef Kitle Yanılgısı & "Niş Sizsiniz" Felsefesi.<br>• *Reels 2:* Dönüşümün 3 Temel Sorusu & Stratejik Formül.<br>• *Reels 3:* İnsanların Önemsediği 3 Sütun (Sağlık, Kariyer, Servet) & Konfor Tuzağı. |

> [!NOTE]
> Metin 2 veya 3 videoya bölündüğünde her videonun başlığı bağımsız birer içerik gibi konumlandırılır (Örn: `Reels 1: Niş Neden Sizsiniz?`, `Reels 2: Pazarlamanın 3 Sorusu`, `Reels 3: İnsanlar Neden Umursasın?`).

---

## 4. DİKEY (9:16) GÖRSEL DİL & GÜVENLİ ALAN STANDARTLARI

* **Çözünürlük:** **1080 x 1920 px** (Dikey 9:16 @ 30 FPS).
* **Güvenli Alan (Safe Zones - Instagram/TikTok/Shorts UI Çakışma Koruması):**
  - **Üst 180 px:** Boş bırakılır (Profil, arama ve durum çubukları için).
  - **Alt 280 px:** Boş bırakılır (Kullanıcı adı, açıklama metni, ses dalgası için).
  - **Sağ 140 px:** Boş bırakılır (Beğeni, yorum, paylaşma butonları için).
  - **Aktif Görsel Tuval:** `width: 860px`, yatayda ortalanmış (`margin: 0 auto`), `height: 1460px`.
* **Görsel Dünya & Palet:**
  - Ana videoya bağlı Shorts serileri doğrudan bağlı oldukları ana videonun `style-brief.json` görsel dünyasını ve renk paletini miras alır (bağımsız tekil Shorts'larda `video-style-director` ile sıfırdan kutusuz görsel dünya kurulur). Eski sabit/numaralı stil kataloğu iptal edilmiştir.
  - Mobil Boyutlandırma: Ana başlıklar 56-80px, alt başlıklar 32-40px, rakamlar en az 120px. Küçük puntolu açıklama paragrafı ve madde listesi (O-1..O-3) kullanılmaz.
* **Sessiz Tek Cümle Kuralı (The Silent One-Sentence Test):**
  - Mobil izleyicilerin büyük çoğunluğu videoyu sessiz izler. Her sahne, sesi hiç duymayan birinin ekrandaki dev kontrast, hiyerarşi ve zıtlık kartından ana fikri 1 saniyede anlamasını sağlayacak şekilde görselleştirilir.
* **Swiss Motion & Tek Sinyal Rengi İlkesi:**
  - Makul kutu boyutu (ortalı, üst-alt boşluklu), E-1–E-6 kalıpları (beyaz başlık + sarı alt başlık, çerçeveli vurgu, alıntı ve rakam kartları), `uzman_rozeti` zorunlu, O-1..O-3 küçük puntolu açıklama paragrafı yasak, sahne başına tek bir sinyal rengi (`#10B981` yeşil, `#2563EB` mavi veya `#FFDE43` amber).
* **Gömülü Altyazı YASAĞI:**
  - Video görüntüsünün üstüne asla kalıcı altyazı basılmaz. Görüntü saf, nefes alan editoryal netliktedir.
  - Her Reels için ayrı bir senkron `.srt` dosyası oluşturulur.
* **Yazar Rozeti:** Dikey formatta güvenli alana uygun olarak alt sol veya orta-alt bölgede minimal `uzman_rozeti` konumlandırılır.

---

## 5. DİKEY HYPERFRAMES DİNAMİK HAREKET STANDARTLARI (GSAP)

Dikey ekranda izleyiciyi tutmak için 4 temel hareket prensibi uygulanır:

1. **Dikey Yığın ve Odak Akışı (Vertical Stack Flow):**
   Kartlar yatay değil, dikey eksende alt alta dizilir. Konuşma ilerledikçe sıradaki kart altın ışıma ile aktifleşir, önceki kartlar saydamlaşır (`opacity: 0.4`).
2. **Dikey Metrik Sütunları (Vertical Rising Pillars):**
   Sağlık, Kariyer, Servet gibi sütunlar dikey kartlar şeklinde yükselir ve değer sayacı dinamik olarak döner.
3. **Büyük Vuruşlu Kinetik Tipografi:**
   Kilit sorularda veya meydan okumalarda ekranın ortasında devasa, yüksek kontrastlı ve kelime kelime vuran editoryal tipografi (`fontSize: 52px`, `#FFDE43`).
4. **SVG Veri Hatları ve Nabız Akışı:**
   Yukarıdan aşağıya doğru süzülen ince altın bağlantı çizgileri ve parlayan veri nabızları.

---

## 6. HYPERFRAMES DİKEY KOD ŞABLONU (9:16 STANDARDI)

Her dikey sahne bağımsız bir HTML olarak kodlanır:

```html
<!doctype html>
<html lang="tr" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {
        --ground: #0F1115;
        --card-bg: rgba(22, 26, 36, 0.92);
        --gold: #FFDE43;
        --gold-glow: rgba(255, 222, 67, 0.45);
        --text: #FFFFFF;
        --subtext: #94A3B8;
      }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body {
        width: 1080px;
        height: 1920px;
        background: var(--ground);
        font-family: 'Segoe UI', -apple-system, Roboto, sans-serif;
        color: var(--text);
        overflow: hidden;
      }
      #root {
        width: 100%;
        height: 100%;
        position: relative;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        /* Safe zones padding: Top 180px, Bottom 280px, Right 140px, Left 80px */
        padding: 180px 140px 280px 80px;
      }
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="SURE_SANIYE"
      data-width="1080"
      data-height="1920"
      data-fps="30"
    >
      <!-- Dikey Kartlar, İnfografikler, Kinetik Tipografi -->
    </div>

    <script>
      const tl = gsap.timeline({ paused: true });
      // Sese göre milisaniyelik dikey animasyonlar...
      tl.to({}, { duration: 0.01 }, EXACT_DURATION);
      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
```

---

## 7. ÇALIŞMA İŞ AKIŞI (ADIM ADIM)

### Adım 1: Metin Analizi ve Bölümleme Kararı
* Metin kelime sayısı ve seslendirme temposuna göre incelenir.
* Sistem kullanıcıya net bir özet sunar:
  > *"Bu metin toplam 280 kelime (~105 sn ses). İçerik bütünlüğünü korumak için 2 bağımsız Reels videosu olarak planlandı:*
  > *1. Reels: 'Niş Neden Sizsiniz?' (44 sn)*
  > *2. Reels: 'Dönüşümün 3 Temel Sorusu' (46 sn)"*

### Adım 1B: Üretim Öncesi Başlık / Arama Köprüsü & Yayın Kontrol Kapısı
* Storyboard ve seslendirme metni onaylanmadan önce **3 başlık adayı** üretilir; en az biri yüksek hacimli arama köprüsü (`dijital pazarlama`, `içerik üretmek`, `sosyal medya yönetimi`, `kişisel marka` vb.) ile somut engel/sonuç vaadini taşır (gerektiğinde vidIQ ile skor/hacim kontrolü yapılır).
* Teslimatta kısa bir **Yayın Kontrol Notu** eklenir: önerilen **oynatma listesi** + varsa ilgili uzun videoya yönlendirme/tanıtım bağlantısı.
* **Seri Kapak Stili & Prompt Üretimi (`youtube-thumbnail-generator`):** Aynı ana videoya ait Shorts oynatma listesi için (Shorts sekmesinde diğer oynatma listelerinden anında ayırt edilecek şekilde) `youtube-thumbnail-generator` becerisinin `9:16` Seri Modu kullanılarak içeriğe özgü tek bir `Series Style Anchor` ve her Short için hazır ChatGPT Image / Google Flow Pro kapak promptları doğrudan bu çalışma alanında üretilir (videonun içine sahte kapak karesi basılmaz).

### Adım 2: Her Reels İçin Zorunlu V4 Storyboard Standardı (6 Sütunlu & Cümle Zamanlı) ve HİBRİT MİMARİ PROTOKOLÜ
Her video için bağımsız sahne tablosu **Zorunlu V4 Storyboard Formatında (`produksiyon-anayasasi.md` Bölüm 9)** oluşturulur:
- Her bölüm başlığında ses dosyasının adı, süresi ve **tam seslendirme metni** yer alır.
- Uzun cümleler **3–6 saniyelik** hızlı kesimlere (`r01_a1.mp4`, `r01_a2.mp4`) bölünür.
- Tablo **her seferinde değişmez şu 6 sütundan** oluşur:
  `| Süre (sn) | O Anda Okunan Seslendirme Metni | Tür (🎥/🖼️/🖥️/✏️ E-1–E-6) | Ne Bulacaksınız / İçerik | Dosya Adı | Ekrandaki Başlık & Sarı Alt Başlık |`
- Sonunda `<proje>/varliklar/` için işaretlenebilir (`- [ ]`) toplama kontrol listesi verilir.

**Hibrit Mimari Kuralı Gereğince:**
1. **Katalog Çekirdeği:** Senaryodaki görsel ihtiyaçlar önce HyperFrames Kataloğunda taranır (`npx hyperframes catalog --query "<ingilizce_terim>" --json`). İleri düzey grafikler, sayaçlar, kod blokları ve vitrinler doğrudan çekilir (`npx hyperframes add <isim>`):
   * **"Kod farkı / yazılım karşılaştırması"** ➔ `code-diff`
   * **"Yarışan çubuk grafik / borsa / büyüme"** ➔ `bar-chart-race` / `data-chart`
   * **"AI sohbet ekranı / mesajlaşma"** ➔ `ai-chat-reveal` / `chatgpt-exchange`
   * **"Öncesi / Sonrası karşılaştırması"** ➔ `before-after-wipe`
   * **"Para sayacı / gelir patlaması"** ➔ `apple-money-count`
   * **"Mobil uygulama vitrini"** ➔ `app-showcase`
   * **"Spot ışığı / imleç hareketi"** ➔ `yt-feather-highlight` / `agent-cursor`
2. **Özgün Marka Giydirmesi:** İndirilen bileşen dikey 9:16 güvenli alana (`y=170px` ile `y=1620px` arası) yerleştirilir; bağlı olduğu ana videonun görsel dünyasına (`style-brief.json`; bağımsız tekil Reels'ta `video-style-director` çıktısına) uygun şekilde, ilk 3 saniyede maksimum 2–5 kelime tek odak, sıfır kart kalabalığı ve sıfır O-1..O-3 detay paragrafıyla uyarlanır ve konuşma sesine milisaniyelik kilitlenir.
3. **Sıfırdan Kodlama:** Yalnızca katalogda birebir karşılığı olmayan saf editoryal yüzleşme ve kanca sahneleri (`✏️ E-2–E-6`) sıfırdan hafif dikey DOM olarak kodlanır.

### Adım 3: ElevenLabs Doğal Seslendirme Metni Teslimi (Yapay Etiketsiz, Temiz Türkçe)
* Yapay zeka, kullanıcıya asla "seslendirme sentezini arka planda yerel scriptle yapacağım" demez.
* Kullanıcıya ElevenLabs'a doğrudan yapıştırılmaya hazır, yapay parantezli etiketlerden arındırılmış, düşünce liderliği tonuna uygun sakin, akıcı ve temiz Türkçe seslendirme metni teslim edilir.
* Kullanıcı bu metni ElevenLabs'ta kendi klon sesiyle üretip çalışma alanına (`reels_ses.mp3` vb.) bırakır.

### Adım 4: Akıllı Jump-Cut, Ses Zarfı ve Faster-Whisper Kelime Mühürleme (`ses_analiz.py`)
* Kullanıcı sesi yükledikten sonra, sistem ilk olarak `python araclar\ses\ses_analiz.py <reels_ses.mp3> --hedef <proje_klasoru>` komutunu çalıştırır.
* Bu komut:
  1. `>= 0.25 sn` nefes boşluklarını `8 ms` crossfade ile çıtırtısız keser (`sessizlik_kes`),
  2. 30 FPS ses şiddeti zarfını (`zarf.json`) çıkarır,
  3. `faster-whisper` ile her kelimenin tam başlangıç ve bitiş saniyesini (`kelimeler.json`) ve harici `.srt` altyazısını (`altyazi.srt`) üretir.
* `python araclar\ses\ses_analiz.py --goster kelimeler.json` ile kelime zamanları okunur ve her sahnenin `visual_manifest.json` içindeki `zamanlar` / `vurgu_kelimeleri` adımları doğrudan konuşulan kelimenin milisaniyesine kilitlenir.

### Adım 5: Dikey HyperFrames Kodlama, Kontak Sayfası Denetimi (`_onizleme_sayfasi.png`) & Render
* Her sahne 1080x1920 olarak kodlanır; GSAP süreleri ve iç adımları (`window.__sceneBeats`) Adım 4'te çıkarılan gerçek kelime milisaniyelerine kilitlenir.
* HyperFrames ile render edilir ve ardından **zorunlu olarak** `python araclar\denetim\sahne_denetle.py <proje_klasoru>` çalıştırılarak kutu boyutu, merkezleme ve üst-alt boşluk denetlenir ve tüm sahnelerin tek bakışta görüldüğü **`_onizleme_sayfasi.png`** kontak sayfası oluşturulur.

### Adım 6: Çakışmasız 16-Motorlu SFX ve FFT Konuşma Oyuklu Master Montaj (`sfx_uret.py` & `master_miksaj.py`)
* **Otomatik Kareye Kilitli SFX (`0.22 sn` Çakışma Korumalı):** `python araclar\sfx\sfx_uret.py --manifest visual_manifest.json sfx_auto.wav` çalıştırılarak 16 prosedürel ses motorundan (`vurus`, `tik`, `whoosh`, `fis`, `kut`, `sayac`, `zil`, `pop`, `para`, `kasa`, `karalama`, `cizgi`, `yukselis`, `dusus`, `gum`, `pirilti`) oluşan temiz efekt kanalı üretilir.
* **Otomatik Sinematik Geçişler:** Sahne değişiminin dramaturjisine göre `gecis_yap.py` ile dinamik dikey geçişler uygulanır ve dikey yazar rozeti eklenir.
* **FFT Konuşma Oyuklu & Dinamik Ducking Master Miksaj:** `python araclar\ses\master_miksaj.py --konusma ses.wav --sfx sfx_auto.wav --zarf zarf.json --video birlesik_goruntu.mp4 --cikis Reels_01_Master.mp4` çalıştırılır. Arkaplan müziğinde `0.8–3 kHz` konuşma bandı FFT ile `-5.5 dB` oyulur (`konusma_oyugu`), konuşma sırasında müzik `-40.0 LUFS` fısıltı yatağına kısılır ve çıktı `-16.0 LUFS` EBU R128 standardında teslim edilir.
* **Render Sonrası Post-Render QA (`video_denetle.py`):** Teslim öncesi `python araclar\denetim\video_denetle.py Reels_01_Master.mp4 --sfx sfx_auto.wav --konusma ses.wav` ile EBU R128, donuk/aykırı kareler ve açılış zaman panosu (`goz_acilis.jpg`) doğrulanır.
* Çıktılar numaralandırılmış olarak üretilir:
  - `Reels_01_[Konu_Basligi].mp4` (+ `.srt`)
  - `Reels_02_[Konu_Basligi].mp4` (+ `.srt`)
  - `Reels_03_[Konu_Basligi].mp4` (+ `.srt`)

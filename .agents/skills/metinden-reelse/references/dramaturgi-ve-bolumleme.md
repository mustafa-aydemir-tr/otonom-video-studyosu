# Dikey Dramaturgi, Bölümleme Matrisi ve ElevenLabs Standardı

## 1. Sıfır Avatar Kuralı
* **Kesin Kural:** Reels/Shorts videolarında Uzman / konuşmacı doğrudan kameraya bakarak konuşma sahnesi (A-Roll avatar) **KESİNLİKLE YER ALMAZ**.
* **Gerekçe:** Mobil dikey tüketimde dikkat süresi kısadır; ilk saniyeden son saniyeye kadar dikkat editoryal hareketli grafikler, şemalar ve kinetik tipografi ile tutulur.
* **Üretim Motoru:** Videonun **%100'ü istisnasız HyperFrames** (HTML5 / CSS / GSAP), Python ve FFmpeg ile deterministik MP4 olarak render edilir.

---

## 2. Tam Anlamsal Bağımsızlık İlkesi (Autonomy Principle)
* Her Reels videosu, orijinal makaleyi hiç okumamış ve diğer videolardan habersiz bir izleyici için **kendi başına eksiksiz ve bütünlüklü** olmalıdır.
* **Yasaklar:**
  - ❌ *"Bir önceki videoda bahsettiğimiz gibi..."* diyerek başlamak.
  - ❌ Fikri yarıda kesip *"Devamı bir sonraki videoda"* demek.
  - ❌ Bağlamsız, havada kalan ara paragrafları video yapmak.
* **3'lü Mikro-Dramaturgi — İlk 3 Saniye Kırıcı Kuralı:**
  1. **Kanca ve Ters Köşe Önce (`0–3 sn`):** Eleştirilecek klişe/yanlış örnek asla `0.` saniyede söylenmez. İlk cümlede ters köşe veya izleyicinin deneyimini yakalayan gerilim verilir; klişe/yanlış örnek `4–6. saniyede` **kanıt** olarak gösterilir. Makale girizgâhı ve *"bugün şunu anlatacağım"* girişi yasaktır.
  2. **Gelişme & Gövde (`3–32 sn`):** Tek bir mekanizma, zıtlık veya somut örnekle meseleyi netleştirir.
  3. **Vuruş & Kapanış (`32–48 sn`):** İzleyicinin cebine koyacağı tek ve net bir ana fikirle biter.
  4. **Nedensellik Köprüsü ("Pat Diye Geçiş" Yasağı):** `35–48 sn`'lik hızlı kurgularda bile bir kanca veya durumdan yeni bir terime/istatistiğe doğrudan atlanmaz; arada mutlaka `5–10` kelimelik nedensellik köprüsü (*"Bunun nedeni..."*, *"Çünkü..."*, *"Bu yüzden..."*) kurulur.
* **İlk 3 Saniye Görsel Disiplini (Scroll-Stopper) & Süre Sınırı:**
  - İlk sahne **en fazla `2.5–3.5 saniye`** sürer (asla `10–13 sn` tek kare sabit kalmaz).
  - İlk karede **maksimum 2–5 kelime**, **tek odak noktası** yer alır; bildirim kartı yığını, mekanizma etiketi veya alt açıklama kalabalığı yasaktır.
  - **Ana Video Görsel Dünyası Mirası:** Ana YouTube videosundan kesilip/uyarlanıp üretilen Shorts, **ana videonun görsel dünyasını (`style-brief.json`) aynen korur** (bağımsız tekil Reels üretiliyorsa `video-style-director` ile konuya özgü kutusuz görsel dünya türetilir).
  - **İdeal Süre:** **`35–48 saniye`** (`60+` saniyeye sarkan "mini makale" anlatımları bölünür).

---

## 3. ElevenLabs Seslendirme Protokolü (Doğal ve Düz Metin)
* **Yerel TTS Yasağı:** Robotik yerel TTS araçları (`seslendir.py`, Edge-TTS vb.) kullanılmaz; kullanıcıya yerel ses sentezi önerilmez.
* **Kullanıcı Klon Sesi:** Seslendirme kullanıcının ElevenLabs'taki kendi ses klonu ile yapılır.
* **Doğal ve Düz Metin (Yapay Etiket Yasağı):** `[challenging]`, `[excited]`, `[confident]`, `[pause]` gibi etiketler ve SSML kodları kullanılmaz. Vurgular cümlenin anlam gücü, virgül ve nokta duraklamalarıyla sağlanır.
* **Fonetik Telaffuz Standardı:** Yabancı marka/teknik terimler `araclar/denetim/telaffuz_duzelt.py` sözlüğüyle ElevenLabs'a Türkçe fonetik okunuşuyla (Yutup, Ey Ay, Ey Pi Ay, İlevın Lebs, Klod) verilir; ekranda ve `.srt` altyazıda özgün yazılışlar korunur.
* **İş Akışı:** Temiz düz metin teslim edilir → Kullanıcı `reels_ses.mp3` olarak bırakır → Sistem sesi ölçüp animasyonları milisaniyelik kilitler.

---

## 4. Metin Uzunluğuna Göre Bölümleme Matrisi (1, 2 veya 3 Reels)

| Metin Uzunluğu | Ses Süresi | Reels Sayısı | Tematik Dağılım & Yapı |
| :--- | :--- | :---: | :--- |
| **Kısa** (< 150 kelime) | 35–48 sn (hedef) | **1 REELS** | **Tekil Vuruş:** Tek ana fikir, net problem-çözüm çerçevesi, güçlü kapanış. |
| **Orta** (150–300 kelime) | 60–120 sn | **2 REELS** | **İki Ayrı Derinleşme:** Reels 1 (Teşhis & Paradoks) + Reels 2 (Çözüm & Eylem Çerçevesi). |
| **Uzun** (> 300 kelime) | 120–180+ sn | **3 REELS** | **Üç Bağımsız Reels:** Her biri ayrı tema/soru altında tam bağımsız kurgu (ör. Niş Neden Sizsiniz / 3 Soru / 3 Sütun). |

> **Başlıklandırma:** 2–3 videoya bölündüğünde her video bağımsız içerik gibi başlıklandırılır.

---

## 5. Adım 1 & Adım 1B: Bölümleme Özeti ve Üretim Öncesi Yayın Kapısı
1. **Bölümleme Özeti:** Kelime sayısı, tahmini süre ve planlanan Reels başlıkları kullanıcıya kısa özet halinde sunulur.
2. **3 Başlık Adayı & Arama Köprüsü:** En az biri yüksek hacimli arama köprüsü (`dijital pazarlama`, `içerik üretmek`, `sosyal medya yönetimi`, `kişisel marka` vb.) ile somut engel/sonuç vaadini taşır (gerekirse vidIQ ile kontrol edilir).
3. **Yayın Kontrol Notu:** Önerilen **oynatma listesi** + varsa ilgili uzun videoya yönlendirme bağlantısı.
4. **Seri Kapak Stili (`youtube-thumbnail-generator`):** Oynatma listesi için `9:16` Seri Moduyla tek bir `Series Style Anchor` ve her Short için hazır ChatGPT Image / Google Flow Pro kapak promptu üretilir (**videonun içine sahte kapak karesi basılmaz**).

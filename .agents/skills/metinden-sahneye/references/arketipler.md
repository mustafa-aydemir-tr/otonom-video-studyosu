# HyperFrames Hareketli Sahne Arketipleri ve Kodlama Kılavuzu

Bu rehber, metin yazarlığı ve düşünce liderliği kavramlarını **100% HyperFrames (HTML5 / CSS / GSAP)** ile kodlayarak hareketli grafik sahnelerine dönüştürmek için kullanılır.

> [!IMPORTANT]
> **Zero-Box / `video-style-director` Uyarlama Notu:** Bu dosyadaki yapısal arketipler (zıtlık, dönüşüm akışı, matris, eşik dinamiği) korunur; ancak **görsel yüzey, renkler ve düzen** eski koyu kart paleti (`#0F1115`) veya eşit 3'lü kutular yerine her videonun `style-brief.json` **kutusuz dokulu tuvaline** giydirilir (`video-style-guard.md` uyarısınca `CARD_REPEAT` / `DARK_BOX` yasaktır). Yapay zeka görsel/video difüzyon araçları tamamen iptal edilmiştir.

---

### 1. Sözcüğün Eylemi & Kinetik Tipografi (Word Action & Typography)
* **Mantık:** Ekranda yazan metin, seslendirmenin o an söylediği kelimelerin birebir kinetik yansımasıdır.
* **Bilişsel Kural:** Sesten bağımsız uydurma özet metinler yasaktır. Göz ve kulak aynı kelimede buluşmalıdır.
* **Ne Zaman Tam Ekran Tipografi Yapılır?**
  - Videonun can alıcı vuruş sorularında: *"HERKESE Mİ, DÜNKÜ HALİNİZE Mİ?"*
  - Devasa zıtlıklarda veya tek kelimelik felsefi kırılmalarda.
* **Tasarım:** Siyah editoryal zemin (`#0F1115`), sıcak altın (`#FFDE43`) vurgu, büyük puntolu Swiss tipografi.
* **GSAP Kurgusu:** Kelimelerin sese senkron şekilde sırayla parlaması (`tl.to(".word", { opacity: 1, y: 0, stagger: 0.15 })`).

---

### 2. Kanıt, İnfografik ve Veri Kartları (Proof & Editorial Infographics)
* **Mantık:** İddiayı somutlaştırmak için analitik modeller, veriler, sütunlar ve büyüme eğrileri sunulur.
* **HyperFrames Bileşenleri:**
  - **3 Temel Sütun Mimarisi (Sağlık, Kariyer, Servet):** Üç bağımsız şık kart, ses ilgili alana geldiğinde yükselen barlar veya EKG dalgası.
  - **Pasta / Dağılım Grafiği (Örn: 80/20 Kuralı):** SVG daire diliminin konuşmayla eşzamanlı dönmesi ve açılması (`stroke-dasharray`, `stroke-dashoffset`).
  - **2x2 Zihin Matrisi (Quadrant Flow):** 4 bölgeli editoryal grid; kameranın konuşulan çeyreğe doğru yaklaşması (`scale: 1.15, transformOrigin`).
  - **Karşılaştırma Kartları (Eski Yol vs. Yeni Yol):** Sol sütun mat gri (`#64748B`), sağ sütun sıcak altın (`#FFDE43`) ışır.

---

### 3. Görsel Zıtlık & İkili Çarpışma (Dichotomy / Two Worlds)
* **Mantık:** İki zıt fikrin veya iki farklı insan durumunun aynı kadrajda çarpışması.
* **HyperFrames Tasarımı:**
  - Sol taraf: Herkese seslenen soğuk, soluk, gri kutu (`opacity: 0.35, filter: grayscale(100%)`).
  - Sağ taraf: Dünkü kendine hitap eden altın sarısı çerçeve (`box-shadow: 0 0 50px rgba(255, 222, 67, 0.45)`).

---

### 4. Stratejik Dönüşüm Çerçevesi (A Noktasından B Noktasına)
* **Mantık:** Bir zihinsel modeli veya dönüşüm hunisini adım adım göstermek.
* **HyperFrames Tasarımı:**
  - Yatay eksende sıralı 3 kart:
    1. *Nerede duruyor? (Mevcut Durum / Problem)*
    2. *Nereye ulaşmak istiyor? (Hedef / Vizyon)*
    3. *Onları hedefe yaklaştıracak şey ne? (Kaldıraç / Çözüm)*
  - Kartları birbirine bağlayan SVG hatları ve aralarından saniyeye göre akan sarı ışık partikülleri.

---

### 5. Sayaç ve Hiyerarşik Kartlar (Numbered Logic)
* **Mantık:** Sıralı kurallar (1. Soru, 2. Soru, 3. Soru) veya stratejik süzgeçler.
* **HyperFrames Tasarımı:**
  - Konuşmacı *"Birinci kural"* dediğinde 1. kartın numarası sıfırdan parlar, *"İkinci kural"* dediğinde 1. kart hafifçe kararırken 2. kart odak kutusuna girer.

---

### 6. Eylemsizlik Dinamiği ve Dönüşüm (Inertia & Threshold)
* **Mantık:** İnsanların neden harekete geçmediğini (Konfor Tuzağı) ve hangi eşikten sonra acı duyup adım attığını açıklayan psikolojik akış.
* **HyperFrames Tasarımı:**
  - Aşama 1: Konfor Alanı / Statüko (%0 Hareket).
  - Aşama 2: Acı Eşiği / Gizli Maliyetin Büyümesi.
  - Aşama 3: Çözüm Işığının Yanması / Asıl Göreviniz.

---

### Özel Sahne: A-Roll (Uzman / Konuşmacı Doğrudan Kameraya Hitap)
* **Ne Zaman:** Açılış Kancası (Hook) veya doğrudan güven inşa edilen kilit yüzleşme anları.
* **Kural:**
  - Uzman / konuşmacı doğrudan kameraya, izleyicinin göz hizasına bakar.
  - Konuşma süresi **ideal olarak 6-9 saniyedir, asla 10 saniyeyi geçemez**.
  - Net stüdyo aydınlatması, otoriter ve samimi tavır.
  - Video boyunca en fazla 1-2 kez kullanılır; videonun kalan tüm B-roll sahneleri HyperFrames ile üretilir.

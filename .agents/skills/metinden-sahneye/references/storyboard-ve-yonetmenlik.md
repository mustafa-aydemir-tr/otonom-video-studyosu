# Storyboard, Sahne Türleri ve Yönetmenlik Kuralları (V4 Standardı)

## 1. Yapay Zeka Görsel & Video Difüzyon Yasağı (Kesin ve Kalıcı)
* **İptal Edilenler:** Midjourney, Flux, Google Flow, Kling, Runway, Vibes.ai vb. yapay zeka görsel üretim ve Image-to-Video difüzyon araçları bu iş akışında **TAMAMEN İPTAL EDİLMİŞTİR**.
* **İptal Gerekçesi:**
  1. **Eriyen Harfler ve Uzaylı Alfabesi:** Video difüzyon modelleri grafik ve metinleri deforme eder, okunaksız hale getirir.
  2. **Karakter ve Yaş Tutarsızlığı:** Profesyonel dijital pazarlamacı yerine rastgele melankolik, yaşlı veya tutarsız figürler üretir.
  3. **Katı Süre Uyuşmazlığı:** AI video araçlarının sabit 5s/8s/10s süreleri gerçek konuşma sesinin dalga boylarına asla uymaz, senkronu bozar.
  4. **İstenmeyen Ses/Müzik Kirliliği:** AI video motorları arka plana istenmeyen müzik basar.
* **Sonuç:** Kullanıcıya kesinlikle görsel üretim promptu (Midjourney/Flux) veya video üretim promptu (Kling/Flow vb.) **VERİLMEZ**.

---

## 2. İki Meşru Sahne Türü

### Tür A: A-Roll (Uzman / Konuşmacı Doğrudan Kameraya Bakarak Konuşma Sahnesi)
* **Ne Zaman:** Yalnızca uygun yere: açılış kancasında (Hook) veya izleyiciyle derin bağ kurulan, doğrudan meydan okunan kilit güven/yüzleşme anlarında.
* **Karakter ve Duruş:** Doğrudan kameraya, izleyicinin göz hizasına bakan, otoriter, net, modern dijital pazarlama profesyoneli duruşu; senkron dudak hareketi ve temiz stüdyo ses kaydı.
* **Katı Süre Sınırı:** Konuşma süresi **ideal olarak 6-9 saniye** olmalı, **asla 10 saniyeyi geçmemelidir**.
* **Doğal Hız Kilidi:** A-Roll videoların oynatma hızıyla (`setpts != 1.0`) asla oynanmaz; `1.0x` doğal hızda oynatılır, J-cut/L-cut ile kesilir.
* **Sıklık:**
  - 0–3 dakikalık videolarda: Yalnızca 1 adet (genellikle Açılış Hook).
  - 3–10 dakikalık videolarda: En fazla 2 adet (Açılış + Kapanış/Zirve yüzleşmesi).
  - Doğal olarak 10 saniyenin altına bölünemiyorsa avatar kullanılmaz; o sahne de HyperFrames'e devredilir.

### Tür B: 100% HyperFrames Motion Graphics (Kod Güdümlü Dinamik Sahne)
* **Kapsam:** Avatar sahnesi hariç, videodaki **GERİYE KALAN TÜM SAHNELER** istisnasız HyperFrames ile üretilir.
* **Render Motoru:** `npx hyperframes` (Yerel Chrome & FFmpeg destekli, deterministik, HTML5/CSS/GSAP MP4 render).
* **Neleri İçerir:** Kavramsal modeller, zihin matrisleri (2x2 Quadrant), stratejik dönüşüm çerçeveleri (A→B köprüsü), çoklu sütun mimarisi, kitle modelleri, rezonans şemaları, yüzleşme sahneleri, kinetik tipografi, dinamik sayaçlar, yükselen grafik barları.
* **Teknik Standart:**
  - Çözünürlük: **1920x1080** (Landscape, 16:9), **30 FPS**.
  - Renk Paleti: Her video için `video-style-director` (`style-brief.json`) tarafından türetilen kutusuz açık/dokulu yüzey ve kontrollü tek sinyal rengi (varsayılan açık çalışma zemini `#F4F6F9` + mikro-grid). Asla yuvarlak köşeli koyu lacivert/siyah SaaS kartı (`#0F172A + border-radius`) veya çiğ mor/neon kullanılmaz.
  - Tipografi: Swiss / Editorial typography (`Segoe UI`, `-apple-system`, `Roboto`).
  - Dil: Doğrudan kusursuz Türkçe tipografi (`lang="tr"`, Latin-ext desteği).

---

## 3. Sinematik Görsel Bütünlük ve Altyazı Kuralları

### A. Gömülü Altyazı YASAĞI (No Burned-in Subtitles)
* **Kalıcı Kural:** Video görüntüsünün üzerine asla kalıcı (hardcoded/burned-in) altyazı basılmaz.
* **Gerekçe:** İzleyicinin zihinsel yorgunluğu sıfırlanır, odak doğrudan hareketli grafiklere ve sese verilir.
* **Harici Altyazı (.SRT):** Montaj sırasında ses dalga boylarıyla tam örtüşen harici `.srt` dosyası otomatik üretilir.
* **Yazar Rozeti:** Her sahnede (A-Roll hariç) sağ alt köşede minimalist yazar rozeti (`uzman_rozeti.png`) yer alır.

### B. Anti-Literal Kuralı (Mecaz Algılama)
* Fikir ve strateji kavramları fiziksel nesnelerle karıştırılamaz:
  - ❌ *"Dönüşüm köprüsü"* denilince halat köprü çizilmez; A ve B durumları arasındaki stratejik aşamalar kodlanır.
  - ❌ *"Dönüşüm çerçevesi"* denilince inşaat/bina çizilmez; editoryal analitik yapılar kodlanır.
  - ❌ *"Herkese seslenmek"* denilince dünya haritası çizilmez; tek odak vs. dağınık kalabalık zıtlığı kodlanır.

### C. AV Storyboard Kalite Anayasası: 5 Yönetmenlik İlkesi
1. **"Kelime Eşleme" Yasağı — "Çatışma ve Alt Metin" Kuralı:** Görsel, kelimenin kendisine değil; cümlenin altındaki iç çatışmaya ve dramaturjiye hizmet eder.
2. **"Parfüm / Borsa Reklamı" Testi:** Sahne bir banka, borsa veya parfüm reklamında sırıtmadan kullanılabiliyorsa derhal reddedilir.
3. **V4 Storyboard Tablosunda ZORUNLU "O Anda Okunan Seslendirme Metni" Sütunu ve 4–7 Saniye Klip Kuralı:** Her satırda birebir cümle yer alır; hiçbir klip 15–30 saniye sabit kalmaz.
4. **Retorik Sorularda ve Yüzleşmelerde Kamera Kuralı:** Yazar izleyiciye soru yönelttiğinde sahne iki zıt kutbu (dichotomy) karşılaştırır.
5. **Dört Somut Görsel Arketip:** Mikro-Eylem, Görsel Zıtlık (Dichotomy), Kavramsal Netlik (Diyagram/Şema), Psikolojik Yüzleşme.

---

## 4. Zorunlu V4 Storyboard Şablonu (6 Sütunlu & Cümle Zamanlı)

Ses dosyası geldiğinde ilk iş:
`python araclar\ses\ses_analiz.py <ses_dosyasi> --hedef <proje_klasoru> --en-az-sn 0.65`
(`ses.wav`, `zarf.json`, `kelimeler.json`, `transkript.txt` ve `altyazi.srt` üretilir; `--goster kelimeler.json` ile kelime zamanları okunur ve `visual_manifest.json` içindeki `zamanlar` / `vurgu_kelimeleri` dizisi doğrudan bu saniyelere kilitlenir.)

Değişmez V4 Storyboard kuralları:
1. **Mevcut Ses Dosyalarına Göre Bölümleme (`S01.mp4`, `S02.mp3` – `SXX.mp3`):** Yeniden seslendirme yaptırılmaz. Her sahne başlığının altında o ses dosyasının **tam seslendirme metni** yer alır (`> **Tam Seslendirme (S02.mp3):** "..."`).
2. **Hızlı Kurgu (Maksimum 4–7 Saniye Klip Süresi) & Çoklu Klip Desteği:** Uzun cümleler bile **4–7 saniyelik** alt kesimlere (`s02_a1.mp4`, `s02_a2.mp4`, `s02_a3.mp4`) bölünür. Tek satır için `s08_c1.mp4`, `s08_c2.mp4` bırakılırsa süre eşit bölünür.
3. **Özgün Görsel Dünya & Kutusuz Sahne Mimarisi:** Yuvarlak köşeli koyu lacivert/siyah SaaS kartları (`E-2..E-6` kutuları), kutu içinde çerçeveli kutular ve `01-02-03` eşit kart dizileri yasaktır. `video-style-director` + `style_ledger.py check` (`>= 0.55`) sonrası **yalnızca 2 anahtar kare** üretilip `frame_lint.py --seek-ratio 0.75` ile denetlenir. Hikâye/metafor anlarında (`story` grameri) jenerik stok insan klibi yerine konuya özel çizgi/illüstrasyon sahneleri kullanılır.
4. **Değişmez 6 Sütunlu Sahne Tablosu:**

| Süre (sn) | O Anda Okunan Seslendirme Metni | Tür | Ne Bulacaksınız / İçerik (Görsel / Klip) | Dosya Adı | Ekrandaki Başlık & Sarı Alt Başlık |
|---|---|---|---|---|---|
| **0.0 – 5.0** *(5.0s)* | *"Eğer bir şirkette gün boyunca e-postalar yazıyor, raporlar hazırlıyor..."* | 🎥 | Ofiste bilgisayarda hızlıca e-posta/rapor yazan kurumsal çalışan *(yalnızca kanıt/atmosfer amaçlı)* | `s02_a1.mp4` | — |
| **5.0 – 10.2** *(5.2s)* | *"...sunumlar kurguluyor ve yöneticilerinizi ikna etmeye çalışıyorsanız..."* | 🎥 | Toplantı odasında ekranda sunum yapan kişi | `s02_a2.mp4` | — |
| **15.3 – 19.8** *(4.5s)* | *"Tek eksik parça, o kelimelerin arkasına kaldıraç koymamış olmanızdır."* | ✏️ G1_DEV_YAZI | *(Kutusuz dokulu açık tuval üzerinde dev editoryal tipografi — Zero-Box)* | — | **Kelimelerin Arkasına Kaldıraç** / alt vurgu: *1x Efor ➔ 100x Etki* |

5. **Toplama Kontrol Listesi:** Storyboard'un sonunda `<proje>/varliklar/` klasörüne bırakılacak `🎥 Klipler`, `🖼️ Görseller` ve `🖥️ Ekran Kayıtları` işaretlenebilir (`- [ ]`) kontrol listesi olarak verilir.

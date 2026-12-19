# HyperFrames Blok Kataloğu, Hibrit Mimari ve HTML/GSAP Kodlama

> [!CAUTION]
> **Görsel Tekdüzelik ve Kutu Yasağı:**  
> Art arda gelen sahnelerde veya aynı videoda sürekli "yuvarlak köşeli kutu" şablonunu tekrar etmek kesinlikle yasaktır. **Eşit Ağırlık (Simetri) Kuralı:** Aşağıdaki blokların ve alternatif görsel düzenlerin her biri eşit uzunlukta tarif edilir; bir bloğa diğerlerinden fazla ağırlık verilerek tekdüzelik üretilmez. Seçim yalnızca sahnenin anlam yapısına göre yapılır.

---

## A. Sahne Türlerine Göre Resmi HyperFrames Blok Kataloğu

| Blok Adı | Ne İşe Yarar? | Hangi Sahnelerde Kullanılır? |
| :--- | :--- | :--- |
| **`code-typing`** | Terminalde kod ve komutların canlı yazıldığı IDE arayüzü. | Kurulum adımları, Python/Node komutları, kod mimarisi. |
| **`flowchart`** | Hareketli SVG hatları ve veri nabızlarıyla bağlı akış şeması. | Sistem mimarisi, veri aktarımı, süreç adımları. |
| **`decision-tree`** | Dallanan hiyerarşik ağaç yapısı ve karar noktaları. | Klasör düzeni, karar matrisleri, strateji ağaçları. |
| **`kinetic-type`** | Cesur, büyük ve dinamik tipografi. | Zıtlıklar (Dichotomy), açılış kancaları, büyük sorular. |
| **`data-chart` & `nyt-graph`** | NYT editoryal veri estetiği; SVG eğrileri ve grafikler. | Frekans/dalga formu analizleri, büyüme, istatistikler. |
| **`mk-specs-list`** | Minimalist teknik özellikler ve parametre listesi. | Sistem gereksinimleri, kurallar, dosya formatları. |
| **`mk-progress-stat`** | Dinamik canlı sayaçlar ve ilerleme çubukları. | Zaman damgaları (`0.00s -> 21.24s`), başarı yüzdeleri. |
| **`cinematic-zoom`** | Derinlikli kamera zumu ve optik odak kayması. | Detaydan bütüne geçişler, kilit anlara odaklanma. |

---

## B. Resmi Hareket & Tasarım Anayasası (`look.md` & `motion.md`)

1. **"Arrive Slow, Leave Clean":**
   - Girişler güçlü ve kararlı iner (`expo.out`, `power4.out`, `back.out(1.4)` — *dikkat: Zero-Box/Swiss Motion kuralında `bounce/elastic` yasaktır*).
   - Çıkışlar girişten %40-50 daha kısa ve temiz olur (`power3.in`).
   - Her nesnenin aynı hızda (`0.5s`) girip çıkması ("flat default") yasaktır.
2. **Kelime Bazlı Tipografi Odaklanması:** Kelimeler konuşmanın ritmine göre `blur(6px) -> 0` ve opaklık `0 -> 1` ile netleşir (`mk-callout-highlight`).
3. **Deterministik Kodlama Kuralı:** Asla unseeded `Math.random()`, `Date.now()`, CSS transition veya `setTimeout` kullanılmaz. Her kare timeline zamanının (`t`) deterministik fonksiyonudur.
4. **Dört Temel Dinamik Hareket Unsuru:**
   - *Sonsuz Tuvalde Akıcı Kamera Hareketi:* Açık gri (`#F4F6F9`) mikro-grid dokulu veya `style-brief.json` dokulu uzayda yumuşak kayma/ölçeklenme (`gsap.to(..., { scale, x, y })`).
   - *Akan Enerji ve Bağlantı Hatları:* SVG hatları üzerinde saniyeye göre çizilen konturlar (`strokeDashoffset: 0`) ve veri akışları.
   - *Öğe Vurgulama ve Dinamik Odak:* Konuşulan kavramın sinyal rengi / altın ışıma (`box-shadow: 0 0 45px rgba(255, 222, 67, 0.45)`) ile öne çıkması.
   - *Dinamik Sayaçlar ve Kinetik Grafikler:* Konuşmayla senkron sayan rakamlar ve yükselen grafik barları.

---

## C. Hibrit Mimari Protokolü (Katalog Çekirdeği + Özgün Marka Giydirmesi)

1. **Katalog Çekirdeği:** Matematiksel hesaplamalar, yarışan grafikler, kod farkları, 3D mock-up ve geçişler için tekerlek yeniden icat edilmez (`npx hyperframes add <isim>`).
2. **Özgün Marka Giydirmesi (Zorunlu):** İndirilen bileşen yabancı/koyu şablon haliyle bırakılmaz; videonun `style-brief.json` görsel dünyasına (kutusuz dokulu açık yüzey, kontrollü sinyal rengi, editoryal tipografi, konuşma ritmine kilitli GSAP timeline) giydirilir.
3. **Sıfırdan Kodlama:** Yalnızca katalogda karşılığı olmayan soru-cevap, diyalog ve editoryal anlatım sahneleri hafif DOM olarak sıfırdan yazılır.

### Otomatik Tetikleme & Eşleştirme Tablosu
| Kullanıcı / Senaryo İfadesi | Tetiklenen HyperFrames Yapıtaşı | Tür | Açıklama |
| :--- | :--- | :---: | :--- |
| **"Kod farkı", "kod değişimi"** | `code-diff` | Block | İki kod bloğu arasındaki farkları satır satır gösterir. |
| **"Yarışan çubuk grafik", "zaman serisi"** | `bar-chart-race` | Block | Zamanla sıralaması değişen dinamik çubuk grafik. |
| **"Veri grafiği", "istatistik", "çizgi grafik"** | `data-chart` / `mk-line-graph` | Block | NYT tarzı tipografi ve animasyonlu veri eğrileri. |
| **"AI sohbet ekranı", "chat akışı"** | `ai-chat-reveal` / `chatgpt-exchange` | Block | Kelime kelime akan yapay zeka mesajlaşma simülasyonu. |
| **"Öncesi ve sonrası", "karşılaştırma sürgüsü"** | `before-after-wipe` | Component | İki görsel/arayüz arasında silme/karşılaştırma efekti. |
| **"Para sayacı", "finansal artış"** | `apple-money-count` | Block | $0'dan hedef rakama Apple tarzı dinamik sayaç. |
| **"Mobil uygulama", "3D telefon ekranı"** | `app-showcase` | Block | 3B süzülen telefon ekranlarında uygulama gösterimi. |
| **"Film greni", "CRT / retro doku"** | `grain-overlay` / `yt-screen-warp` | Component | Analog ekran ve doku derinliği katan katman. |
| **"Spot ışığı", "belirli yeri aydınlat"** | `yt-feather-highlight` | Component | Odak dışı alanı karartıp hedefe yumuşak ışık düşürür. |
| **"Kartın içine dalış", "derinlikli geçiş"** | `zoom-through-transition` | Component | Odak alanın içine zoom yaparak dikişsiz geçer. |

### Protokol İş Akışı
1. **Arama:** `npx hyperframes catalog --query "<ingilizce_terim>" --json`
2. **Ekleme:** `npx hyperframes add <bilesen_adi>`
3. **Uyarlama:** Renk değişkenleri `style-brief.json` paletine (`#F4F6F9` açık tema veya seçili dünya) bağlanır ve sahne süresine kilitlenir.
4. **Sıfırdan Kodlama:** Yalnızca katalogda karşılığı olmayan özgün editoryal sahneler sıfırdan HTML/GSAP yazılır.

---

## D. HyperFrames HTML5/CSS/GSAP Kodlama Şablonu (16:9)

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
  <!-- Kutusuz dokulu tuval, SVG şemalar, sayaçlar -->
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

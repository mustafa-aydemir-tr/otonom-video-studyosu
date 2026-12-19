# Dikey (9:16) Görsel Dil, Güvenli Alan ve HTML/GSAP Kod Şablonu

## 1. Dikey Görsel Dil ve Güvenli Alan (Safe Zones)
* **Çözünürlük:** **1080 × 1920 px** (Dikey 9:16 @ 30 FPS).
* **Güvenli Alan (Instagram / TikTok / Shorts UI Çakışma Koruması):**
  - **Üst `180 px`:** Boş bırakılır (profil, arama, durum çubuğu).
  - **Alt `280 px`:** Boş bırakılır (kullanıcı adı, açıklama, ses dalgası).
  - **Sağ `140 px`:** Boş bırakılır (beğeni, yorum, paylaşma butonları).
  - **Aktif Görsel Tuval:** `width: 860px`, yatayda ortalanmış (`margin: 0 auto`), `height: 1460px` (`y=170px` ile `y=1620px` arası güvenli yerleşim).
* **Görsel Dünya & Palet:**
  - Ana videoya bağlı Shorts serileri doğrudan bağlı oldukları ana videonun `style-brief.json` görsel dünyasını ve renk paletini miras alır (bağımsız tekil Shorts'larda `video-style-director` çalışır). Eski numaralı stil kataloğu iptal edilmiştir.
  - **Mobil Boyutlandırma:** Ana başlıklar `56–80px`, alt başlıklar `32–40px`, rakamlar en az `120px`. Küçük puntolu açıklama paragrafı ve madde listesi (`O-1..O-3`) kullanılmaz.
* **Sessiz Tek Cümle Kuralı:** Sesi kapalı mobil izleyici ekrandaki dev kontrast, hiyerarşi ve zıtlıktan ana fikri 1 saniyede anlamalıdır.
* **Swiss Motion & Tek Sinyal Rengi:** Kutusuz açık/dokulu yüzey (`style-brief.json`), başlık + alt vurgu hiyerarşisi, `uzman_rozeti` zorunlu, yuvarlak köşeli koyu SaaS kartı yasak, sahne başına tek sinyal rengi.
* **Gömülü Altyazı YASAĞI:** Görüntü üzerine kalıcı altyazı basılmaz; her Reels için ayrı senkron `.srt` üretilir.
* **Yazar Rozeti:** Güvenli alana uygun olarak alt sol veya orta-alt bölgede minimal `uzman_rozeti` konumlandırılır.

---

## 2. Dikey HyperFrames Dinamik Hareket Standartları (GSAP)
1. **Dikey Yığın ve Odak Akışı:** Öğeler yatay değil, dikey eksende alt alta akar; konuşma ilerledikçe aktif öğe sinyal rengiyle öne çıkar, önceki öğeler saydamlaşır (`opacity: 0.4`).
2. **Dikey Metrik Sütunları:** Çoklu sütun kavramları dikey yükselir ve değer sayaçları dinamik döner.
3. **Büyük Vuruşlu Kinetik Tipografi:** Kilit sorularda ve meydan okumalarda ekran ortasında yüksek kontrastlı, kelime kelime vuran editoryal tipografi (`fontSize: 52px+`).
4. **SVG Veri Hatları ve Nabız Akışı:** Yukarıdan aşağıya süzülen ince bağlantı çizgileri (`strokeDashoffset`) ve veri nabızları.

---

## 3. HyperFrames Dikey HTML/CSS/GSAP Şablonu (9:16)

> **Not:** Aşağıdaki `:root` renk değişkenleri sabit koyu şablon değildir; her videoda **`style-brief.json` kutusuz görsel dünya paletinden** doldurulur.

```html
<!doctype html>
<html lang="tr" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {
        /* style-brief.json paletinden doldurulur (kutusuz acik/dokulu yuzey + tek sinyal rengi) */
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
      <!-- Dikey Kutusuz Tipografi, SVG Diyagramlar, Kinetik Sayaclar -->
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

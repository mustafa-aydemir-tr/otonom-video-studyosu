# Kodlanabilir Malzeme & Hareket Reçeteleri (`material-recipes.md`)

> **Kullanım İlkesi:** Bu dosya hazır bir şablon menüsü **değildir**. Önce senaryonun `vernacular_world` nesnelerinden görsel dünya çıkarılır; ardından o dünyayı ekranda gerçekten farklı kılacak **en fazla 1 ana malzeme/yüzey reçetesi** ve **1 ana hareket mekaniği** seçilir.
> **Tek Malzeme Disiplini:** Tek bir videoda tek bir baskı/doku dili fikri taşısın. Üç farklı efekti aynı videoda karıştırmak tasarım değil moodboard çorbasıdır. Tüm SVG/CSS filtreleri deterministik (sabit `seed`) olmalıdır; `Math.random()` yasaktır.

---

## 1. On Kodlanabilir Yüzey & Malzeme Reçetesi (HyperFrames HTML/CSS/SVG/GSAP)

Her reçete kutusuz tuval ilkesine uyar ve YouTube sıkıştırmasına dayanıklı (`>= 2px` çizgi kalınlığı) olarak tasarlanmıştır.

| Reçete ID | `ground_polarity` | Örnek Palet | Deterministik CSS / SVG / GSAP Tekniği | Uygun İçerik Alanları |
|---|---|---|---|---|
| `blueprint-ozalit` | `blueprint-deep` | Zemin `#0B3D91`, çizgi `#CFE8FF`, vurgu `#38BDF8` | Çift katman `repeating-linear-gradient` (ince `24px` / kalın `120px` ızgara), `>= 2.5px` vektör çizim, `stroke-dasharray` çizim açılışı, leader ölçü çizgileri, köşede `01/04` sayan teknik pafta bilgi bloğu | Sistem mimarisi, SEO/altyapı, süreç mühendisliği, teknik çerçeveler |
| `risograph-overprint` | `light-warm` / `light-cool` | Kâğıt `#F2EEE3` veya `#EEF2F5`, mürekkep A `#E11D74`, mürekkep B `#0F766E` | Yalnızca 2 zıt mürekkep; üst üste binen şekillerde `mix-blend-mode: multiply`; aynı öğenin `3–4px` ofsetle çift basılması (misregistration); sabit `seed="7"` SVG `feTurbulence` greni | Araştırma özetleri, karşılaştırma, pazarlama deneyleri, editöryal analiz |
| `cyanotype-negatif` | `blueprint-deep` | Prusya `#0D3B66`, kâğıt beyazı `#F4F1E8`, vurgulu açık `#9CC5E8` | Koyu Prusya mavisi tuval üzerinde negatif kemik-beyaz çizim; arşiv/portre fotoğraflarına `feColorMatrix` ile cyanotype duotone filtresi | Tarihsel vaka, bilim/keşif, derin strateji kökenleri, belgeli hikâyeler |
| `kara-tahta-tebesir` | `dark-ink` | Tahta `#21362B`, tebeşir `#F5F3EC`, sarı vurgu `#F5E663` | Mat koyu yeşil zemin üzerine çok düşük opaklıklı `feTurbulence` tebeşir tozu; `stroke-linecap: round` el çizimi daire/alt çizgi vurguları, `Caveat` veya el yazısı kısa not | Eğitim/ders, zihinsel model, formül, kavramsal çözümleme |
| `kinetik-siyah-tipografi` | `dark-ink` | Siyah `#0A0A0A`, beyaz `#FAF9F6`, tek sinyal `#D9481E` veya `#FFDE43` | Sıfır ikon, sıfır kutu; `220–560px` dev sıkıştırılmış display tipografi, vuruşa kilitli `clip-path` ve sert ölçek kesmeleri | Sert açılış kancası (ilk 3–10 sn), uyarı bölümleri, manifesto ve Shorts vurucu sahneler |
| `tek-bit-masaustu` | `monochrome-1bit` | Saf siyah `#111111`, saf beyaz `#F8F8F5` | `repeating-conic-gradient` veya 4x4 SVG pattern dither zemini; sıfır-blur sert `6px 6px 0` gölge, piksel imleç ve adımlı (`steps()`) pencere açılımları | Otomasyon, yazılım araçları, bilgi mimarisi, eski-yeni arayüz kıyaslaması |
| `fosfor-terminal` | `dark-ink` | Mat siyah-yeşil `#041008`, fosfor `#4ADE80`, soluk `#1B4332` | Monospace satır akışı, blok imleç yanıp sönmesi (deterministik GSAP), ASCII ilerleme çubuğu, çok hafif `repeating-linear-gradient` yatay scanline (`opacity <= 0.08`) | Yapay zeka iş akışları, veri hattı, komut/API mantığı, teknik teşhis |
| `gece-harita-agi` | `dark-ink` | Gece `#0B1020`, yol ağı `#1E293B`, rota `#38BDF8`, odak `#F59E0B` | Karanlık harita/düğüm zemini; merkezden büyüyen `scan-ring` halkası, `strokeDashoffset` ile çizilen rota hattı, kontrollü kamera push-pan | Rekabet haritası, dağıtım kanalları, büyüme rotası, B2B pazar analizi |
| `katmanli-kesik-kagit` | `saturated-color` / `light-warm` | Doygun mat zemin (ör. `#1F5F5B` veya `#C96F4B`) + katmanlı nötr kâğıt | Çok katmanlı organik SVG kenarlı düzlemler, yumuşak yönlü `drop-shadow`, katmanlar arası `transform: translate` paralaksı ve kapakçık açılımı | Hikâye/metafor, çok aşamalı dönüşüm, psikoloji ve karar süreçleri |
| `grenli-renk-alani` | `saturated-color` / `dark-ink` | Tek cesur doygun renk (ör. `#1B3B2F`, `#5C1D24`, `#1D3557`) + kırık beyaz | Pürüzsüz gradyan yerine üzerine sabit-seed `feTurbulence` + `overlay` (`opacity: 0.12`) binen yumuşak renk alanı; knockout outline (`-webkit-text-stroke`) başlık + tek dolu vurgu kelimesi | Düşünce liderliği denemeleri, marka/konumlandırma, yüksek etkili bölüm açılışları |

**Yapısal varyant notları (gerektiğinde):**
* `kat-izli-gazete`: Kat izli ve grenli gazete kâğıdı, `masthead` + değişen manşet + kırmızı mühür damgası (güncel haber, basın, vaka analizi).
* `bauhaus-geometri`: Yalnızca temel şekiller (daire, yarım daire, üçgen, çubuk) birleşerek kavramı kurar (soyut denge ve strateji sistemleri).

---

## 2. Altı Alternatif Hareket Mekaniği (`fade-and-slide-up` Tekrarına Karşı)

Her videoda konunun fiziksel nesnesine uyan tek bir ana mekanik seçilir (`motion_personality` ekseniyle uyumlu):

1. **`one-line-continuous`:** Kalem hiç kalkmadan tek kesintisiz SVG `path` (`strokeDashoffset`) ile birinci kavramdan ikincisine akar.
2. **`invert-snap`:** Kritik karar veya ters köşe anında öğenin veya sahnenin zemin/mürekkep rengi 1 karede sertçe ters döner (`power4.out`).
3. **`panel-zoom-pan`:** 2x2 çizim/vaka paneli üzerinde kamera tek tek panellere zoom-pan yapar ve finalde tam sayfaya çekilir.
4. **`bauhaus-regroup`:** Temel geometrik parçalar sahne dışından gelir, birinci diyagramı kurar ve sonraki adımda aynı parçalar yeni bir şekle/rakama dizilir.
5. **`scan-ring`:** Tetik anında odaktan dışa genişleyen keskin bir tarama halkası bilgiyi/rotayı açar.
6. **`line-stream`:** Satır satır terminal/pafta/kütük kaydı gibi yukarıdan aşağı mekanik akışla bilgi belirir.

---

## 3. Türkçe Glif Doğrulanmış Tipografi Çifti Havuzu

`Inter + JetBrains Mono` döngüsünü kırmak için videodan videoya döndür. Her seçilen font `frame_lint.py` ile **`ı İ ğ Ğ ş Ş ç Ç ö Ö ü Ü`** glif kontrolünden geçirilmelidir (sistemde veya yerel dosyada yoksa Latin-ext destekli alternatif çift seç):

1. `Fraunces` (display) + `Plus Jakarta Sans` (body) — sıcak editoryal otorite
2. `Playfair Display` (display) + `Source Serif 4` (body) — klasik basın / deneme
3. `Newsreader` (display) + `Caveat` (kısa marj notu) — yazar masası / vaka notu
4. `Oswald` (display) + `Space Mono` (veri/etiket) — sert istatistik ve teknik şema
5. `Barlow Condensed` (display) + `DM Sans` (body) — yüksek kontrastlı afiş / Shorts
6. `Space Grotesk` (display) + `IBM Plex Sans` (body) — mühendislik ve sistem mimarisi
7. `Syne` (display) + `IBM Plex Mono` (etiket) — cesur deneysel / stratejik konumlandırma
8. `Bricolage Grotesque` (display) + `IBM Plex Sans` (body) — karakterli modern düşünce liderliği

*Not:* Display ve gövde fontu belirgin bir karakter farkına sahip olmalıdır; tek aile kullanılacaksa ağırlık/ölçek kontrastı güçlü tutulmalıdır.

---

## 4. Kanal Kimliği Dışı / Elenen Malzemeler

Aşağıdaki görünümler editöryal düşünce liderliği ağırlığını veya kutusuz tuval kuralını ihlal ettiği için **kullanılmaz**:

* `Frosted Glass UI` / `Aurora SaaS` / `Liquid Glass` (yuvarlak cam kartlar, parlak gradyan blob'lar)
* `Vaporwave Sunset` / `Neon Night` / `Y2K Chrome` (nostaljik neon ve krom)
* `8-Bit Quest` / `Soft Clay 3D` (oyunsu piksel ve şişkin pastel kil)
* Yanık/ateş kenar efektleri ve `ransom-note` karışık kesik harf kolajları
* Eşit 3'lü yuvarlak köşeli kart şablonları ve 1px altı görünmez çizgiler

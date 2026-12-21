# Tasarım uzayı

Stil hazır bir etiket değil, aşağıdaki eksenlerin bir kombinasyonudur. Eksen değerleri `scripts/style_ledger.py` içindeki listelerle aynı olmalıdır; ledger mesafeyi bunlar üzerinden ölçer. Listede olmayan değer gerekirse önce oraya ekle.

## Eksenler
- ground_polarity: light-warm, light-cool, dark-ink, saturated-color, blueprint-deep, monochrome-1bit
- world_family: paper-craft, print-press, technical-drawing, cartography, lab-specimen, architectural-model, stage-theatre, broadcast-tv, textile-stitch, archive-logbook, darkroom-photo, music-notation, wayfinding-signage, packaging-label, comic-panel, courtroom-legal, editorial-illustration, typography-poster
- layout_system: swiss-grid, radial-orbital, timeline-axis, asymmetric-collage, stacked-strips, map-with-pins, split-duality, long-canvas-pan, layered-parallax, node-edge-diagram, full-bleed-type, frame-in-frame, table-ledger, single-object-stage
- type_class: neo-grotesque-heavy, high-contrast-serif, slab, mono, handwritten, condensed-display, rounded, stencil, ornamental, geometric-sans, typewriter, brush
- palette_logic: mono-plus-signal, complementary-duo, analogous-glow, paper-ink-spot, dark-neon, muted-pastel, primary-chroma, duotone, earth-natural, high-key-white
- motion_personality: stepped-low-fps, smooth-camera, crisp-snap, mechanical-linear, drawn-on-stroke, typographic-slam, liquid-morph, beat-cut, stamp-impact, tear-and-reveal, one-line-continuous, invert-snap, panel-zoom-pan, scan-ring
- texture: flat-clean, paper-grain, halftone, photocopy-noise, film-grain, cloth-wood, ink-bleed, cyanotype, risograph-overprint, grainy-gradient, chalk-dust, dither-1bit
- depth_model: flat-2d, parallax-layers, isometric, 3d-orbit, perspective-floor, tilt-shift, cutout-stack
- iconography: type-only, pictogram-line, flat-illustration, photo-cutout, geometric-abstract, hand-doodle, data-glyph, object-render

Kodlanabilir yüzey, hareket mekaniği ve Türkçe font çifti reçeteleri için `references/material-recipes.md` dosyasına bak.

## İçerikten dünya çıkarma
1. `vernacular_world` listesinden 3 nesne seç.
2. Her nesne için sor: bu nesne ekranda bir yüzey, bir yapı veya bir hareket olabilir mi? (defter sayfası, etiket, makas kesiği, harita, form, damga, terazi)
3. Nesneyi bir world_family ile eşleştir; eşleşmiyorsa yeni değer ekle.
4. Metaforu yalnızca ekran diline değil hareket diline de uygula: damga vuran, kesen, çizen, kaydıran, tartan.

Aşağıdaki liste mantığı göstermek içindir, sonuç değildir. Bu cevaplar da varsayılan olabilir; ledger'da son 5 videoda kullanılan world_family yasaktır.
- Para ve gelir: defter, makbuz, fiyat etiketi, kasa fişi
- Yazılı ikna: düzeltme işaretleri, makas ve yapıştırma, matbaa provası, daktilo, kenar notu
- Yol ve kariyer: harita, tabela, merdiven, hat şeması
- 30 günlük plan: yırtılır takvim, kontrol listesi, damga
- Risk ve uyarı: şeritler, uyarı levhası, kırmızı kalem

## Varsayılan ve klişe listesi (yalnızca içerik zorunlu kılarsa)
- Eşit boyutlu yuvarlak köşeli kartlar, her kartta aynı gölge
- Üç adım = üç eşit kutu, üstünde 01/02/03
- Koyu lacivert zemin ve sarı ya da turkuaz vurgu
- Her başlıkta tek kelimeyi farklı renge boyama
- Her başlığın üstünde aralıklı BÜYÜK HARF etiket
- Mor-mavi gradyan, parlayan devre ve ağ çizgileri (yapay zekâ konusunun klişesi)
- Aynı kamera itmesini her planda tekrarlama
- Cam efekti, yüzen kartlar ve blur-in üçlüsü
- Her bölümde aynı giriş animasyonu (fade-and-slide-up)
- Üst üste iki videoda aynı zemin polaritesi (özellikle sıcak krem kâğıt `#EFE9DC / #F5F1E8` tekrarı)
- Her videoda varsayılan olarak `Inter + JetBrains Mono` font çiftine dönmek
- Birden fazla baskı/doku efektini tek videoda karıştırmak (moodboard çorbası)

## Fontlar
Latin-ext destekli olmalı (ı İ ğ ş ç ö ü). Brief'te `turkish_glyph_check` ile test edilmiş olarak işaretle. Display ve gövde fontu belirgin farklı olsun ya da tek aile kullan.

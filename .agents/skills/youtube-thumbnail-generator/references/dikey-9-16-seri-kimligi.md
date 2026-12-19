# Dikey `9:16` Shorts Oynatma Listesi Seri Kimliği ve Güvenli Alan

## 1. Merkezi Güvenli Alan (*Center-Weighted Safe Zone*)
- Shorts akışında **üst `%15`**, **alt `%25`** (video başlığı, kanal adı, ses çubuğu) ve **sağ kenar** arayüz tarafından kapatılır.
- Profil ızgarasındaki `1:1` / `3:4` kırpmalarda kritik yazılar **merkez `1080×1350` güvenli bölgenin içinde** kalmalıdır.
- Üst `%15`, alt `%25` ve sağ kenar pozitif dille **açık, sakin ve sade zemin** olarak tarif edilir.

---

## 2. Seri Bazlı Görsel Ayrışma (*Series-Distinct Shorts Covers*)
1. `16:9` ana videolardaki tekil koyu stüdyo kimliğinin aksine, her ana videodan üretilen Shorts oynatma listesi Shorts sekmesinde diğer serilerden 1 saniyede ayırt edilebilmek için **ana videonun `style-brief.json` görsel dünyasından (veya serinin ana konusundan) türetilmiş özgün bir `Series Style Anchor`** kullanır.
2. Her yeni `9:16` Shorts oynatma listesi kapağı tasarlarken **önce `referanslar\KAPAK_STIL_HAFIZASI.md` defterini kontrol et**; daha önce kullanılan seri stilini tekrar etme, yeni bir `Series Style Anchor` belirle ve onaylandığında deftere işle.
3. Aynı oynatma listesindeki tüm Shorts kapakları aynı renk paleti, tipografi karakteri ve imza görsel motifini (`signature_move`) paylaşır; farklı oynatma listeleri zemin rengi, vurgu rengi ve fiziksel doku/motif bakımından bilinçli olarak ayrışır.

---

## 3. Sunucu Katılımı ve Sabit Kanal Yerleşim İskeleti
- **Sunucu Katılımı (`9:16`):** Hızlı seri ayrımı için varsayılan olarak **Sunucusuz Editoryal/Tipografik Seri Kapağı** tercih edilebilir; kullanıcı isterse aynı `Series Style Anchor` çerçevesine alt-orta güvenli bölgede sunucu portresi eklenir (`ogrenimler.md`'deki yüzlü/yüzsüz Shorts testiyle paralel değerlendirilir).
- **Sabit Kanal Yerleşim İskeleti:**
  1. Üst güvenli bölgede küçük seri rozeti (`SERİ ADI · 01`),
  2. Merkezde `2–4` kelimelik dev Türkçe başlık + tek imza görsel motifi,
  3. Alt güvenli sınırın hemen üzerinde küçük `Uzman Yazar` imzası,
  4. Üst `%15`, alt `%25` ve sağ kenar sakin/açık zemin.
- **Not:** Videonun içine sahte kapak karesi basılmaz; ayrı `JPG/PNG` (`1080×1920 px`, `< 2 MB`) kapak dosyası üretilir.

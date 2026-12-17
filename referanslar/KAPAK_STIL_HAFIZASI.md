# YouTube Kapak Stil Hafızası (`16:9` Kanal Çapası & `9:16` Shorts Seri Havuzu)

Bu dosya, 150–160 px mobil okunabilirlik testini geçmiş kapak referanslarını ve hangi Shorts oynatma listesinde hangi stilin kullanıldığını tutar. Amaç: `16:9` kanal bütünlüğünü korumak ve her `9:16` Shorts oynatma listesinin Shorts sekmesinde diğerlerinden 1 saniyede ayrışmasını sağlamaktır.

---

## 1. `16:9` Ana Kanal Çapası (`referanslar/kapak-stilleri/16x9_kanal_capasi.jpeg`)

* **Referans Dosya:** Kendi sunucu referans fotoğrafınızı veya kanal stüdyo şablonunuzu `referanslar/kapak-stilleri/` klasörüne ekleyebilirsiniz.
* **Görsel Kimlik:** Koyu gece laciverti / kömür sinematik stüdyo (`#0B1628`), arka plandan soğuk mavi ortam ışığı + sunucu kenarlarından sıcak kehribar kenar ışığı, sağ `%35–40`'ta sunucu portresi (sağ alt süre etiketi koyu kumaş/gövde üzerinde temiz kalır), sol `%55–60`'ta altın sarısı (`#F5B82E`) ve saf beyaz (`#FFFFFF`) blok başlık + isteğe bağlı üst/alt rozet.
* **Kullanım Kuralı:** Yatay `16:9` kapak üretilirken ChatGPT Image ve Google Flow Pro'da varsa sunucu referans fotoğrafıyla birlikte **sabit stil referansı** olarak kullanılır.

---

## 2. Aktif Kullanılan Shorts Oynatma Listesi Defteri (Tekrar Önleme Kaydı)

Yeni bir Shorts oynatma listesi açıldığında önce bu listeye bakılır; burada kayıtlı bir stil başka oynatma listesinde tekrar edilmez:

| Seri / Oynatma Listesi | Bağlı Proje / Kaynak | Kullanılan Kapak Stili | Durum |
| :--- | :--- | :--- | :--- |
| *(Henüz aktif seri kaydı yok — ilk oynatma listesi üretildiğinde buraya eklenir)* | — | — | — |

---

## 3. Seçkin `9:16` Shorts Seri Stilleri Havuzu (150 px Testini Geçen 6 Hazır Yön)

Yeni bir ana video / oynatma listesi için kapak stili seçerken, önce ana videonun `style-brief.json` dünyasına bakılır; uyumluysa veya güçlü bir görsel ayrım gerekiyorsa aşağıdaki ayıklanmış 6 stilden henüz kullanılmamış bir yön seçilir:

| Stil Kodu | Görsel Kimlik & Palet | En Uygun Konu Ailesi | İngilizce `Series Style Anchor` Çekirdeği (EN) |
| :--- | :--- | :--- | :--- |
| **`S-01`** | Mat siyah zemin (`#0C0C0C`) + sıcak altın tipografi (`#E6B34C`) + altın kenar ışıklı tek koyu tablet/obje | Finans, fırsat maliyeti, gelir kaldıracı, B2B strateji | `Minimal dark-luxury vertical 9:16 editorial cover on matte obsidian-black background with warm brushed-gold serif display lettering and a single softly rim-lit dark glass object in the center-lower frame.` |
| **`S-02`** | Dokulu sıcak hardal-sarı akrilik zemin (`#DFA228`) + şeffaf maskeleme bantlı gazete kesiği kırık beyaz kâğıt şeritler + koyu mürekkep blok tipografi | Kayıptan kaçınma, karar psikolojisi, ikna edici metin yazarlığı | `High-contrast vertical 9:16 cover on textured warm mustard-ochre palette-knife painted canvas with translucent masking-taped off-white newsprint cutout strips, ultra-heavy ink-textured black condensed uppercase sans-serif display lettering, and one crisp high-contrast proof icon.` |
| **`S-03`** | Koyu gece mavisi + sol üstten sıcak kehribar ışık huzmesi, ortada dev sarı/beyaz başlık, altta tek somut sahne objesi | Gündem kancası, gizli içgörü, hikâye anlatımı, vaka keşfi | `Cinematic moody vertical 9:16 cover set in deep midnight navy lit by a warm golden-amber beam from the upper left, featuring bold white and golden-yellow display lettering above one sharply focused focal object.` |
| **`S-04`** | Kırık beyaz baskı kağıdı (`#F7F5F0`) + siyah-beyaz fotoğrafik/halftone kesim kolaj + tek cesur boya fırça darbesi (kırmızı/sarı/mavi) | Dağıtım, marka eleştirisi, ters köşe manifesto, sektör tabuları | `Bold modern editorial collage vertical 9:16 cover on warm off-white textured paper featuring a high-contrast black-and-white halftone cutout, vibrant primary-color paint streaks, and ultra-heavy condensed black display lettering.` |
| **`S-05`** | Saf kırık beyaz kâğıt (`#FAF7F0`) + ince koyu mürekkep el çizimi illüstrasyon + üstte siyah bant içinde parlak sarı başlık | Yapay zekâ araçları, üretim sistemleri, teknik rehberler, adım adım öğreticiler | `Clean tactile editorial vertical 9:16 cover on crisp off-white cotton paper featuring fine charcoal-ink line illustration below a bold black headline banner with bright golden-yellow Turkish display lettering.` |
| **`S-06`** | Kobalt-mavi monokrom riso baskı dokusu (`#1649A8`) + koyu zemin üzerinde beyaz keskin blok tipografi | Yapay zekâ çağı, otomasyon, sistem kurulumu, dijital mühendislik | `Striking monochrome cobalt-blue risograph vertical 9:16 cover with tactile print grain, crisp dark ink line illustration, and bold white-on-deep-blue high-contrast headline typography.` |

---

## 4. Elenen Görsel Tuzaklar (`150 px` Mobil Red Listesi)

* **Çok küçük konuşma baloncuklu çizgi roman kareleri:** Telefon akışında konuşma balonları okunmaz ve gürültü yaratır.
* **Kalabalık çok panelli pop-art grafikleri:** Küçük tablo satırları + birden fazla rozet odağı böler.
* **Mikro etiketli teknik şemalar:** Gövde içindeki ince etiketler `150–160 px` önizlemede silinir.

---

## 5. Aynı Seri Tutarlılık Protokolü (`1. Kapak = Seri Çapası`)

1. Bir Shorts oynatma listesi için yalnızca **`1. kapak`** metin promptuyla üretilir ve onaylanır.
2. Serideki **`2..N` kapaklar** için onaylanan **`1. kapak PNG`'si görsel referans olarak yüklenir** (promptun başına `"Match the exact layout, typography, paper texture, and color palette of the reference cover, changing only the text:"` eklenir).
3. **Yeni bir oynatma listesine geçildiğinde** eski serinin kapağı referans olarak taşınmaz; bu dosyadaki **Bölüm 2** kontrol edilerek farklı bir stil seçilir ve onaylanan yeni stil Bölüm 2'ye işlenir.

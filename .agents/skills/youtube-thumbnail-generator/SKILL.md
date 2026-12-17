---
name: youtube-thumbnail-generator
description: YouTube yatay (16:9 standart video) ve dikey (9:16 Shorts) videoları için yüksek tıklama oranı (CTR) ve 150–160 px mobil okunabilirlik odaklı; 16:9'da koyu sinematik stüdyo + sunucu referans fotoğrafı + altın sarısı/beyaz blok tipografi kanal kimliğini koruyan, 9:16 Shorts'ta ise oynatma listesi/seri bazında ana videonun görsel dünyasından (style-brief.json) türetilmiş ayırt edici kapak konseptleri ve ChatGPT Image / Google Flow Pro doğal dil görsel promptları üreten beceri.
---

# YouTube Kapak Görseli (Thumbnail) Prompt Üretici (16:9 Kanal Otoritesi & 9:16 Seri Kimliği)

Bu yetenek (skill), verilen bir video konusunu, başlığını, açıklamasını, senaryosunu, `.srt` transkriptini veya `style-brief.json` dosyasını analiz ederek:
* **Yatay `16:9` YouTube videoları için** koyu sinematik stüdyo atmosferi, sunucunun gerçek referans fotoğrafı ve yüksek kontrastlı altın sarısı/beyaz blok tipografi kanal kimliğini (`3'lü A/B/C konsept paketi`),
* **Dikey `9:16` Shorts videoları için** ise oynatma listesinin Shorts sekmesinde diğer serilerden 1 saniyede ayrışmasını sağlayan **seri bazlı özgün kapak stili** (`Series Style Anchor`) ile ChatGPT Image ve Google Flow Pro (Nano Banana Pro) görsel promptlarını üretir.

---

## 1. Temel Thumbnail Felsefesi (150 px / 0.5 Saniye Kuralı & İçerik Tutarlılığı)

- **YAPMA (Kesinlikle Yasak):**
  - `16:9` ana YouTube kapaklarında düz krem/beyaz kâğıt eskizleri veya akışta zayıf kalan düşük kontrastlı kitap/makale illüstrasyonları üretme (yatay akışta koyu sinematik stüdyo + sunucu otoritesi esastır).
  - Küçük puntolu yazılar, uzun cümleler, 3'ten fazla dağınık arka plan öğesi (*clutter*) veya karmaşık infografik tabloları ekleme (kapak görseli bir infografik değil, tek bakışlık görsel kancadır).
  - Jenerik stok pozları, plastik pürüzsüz yapay zekâ cildi, sunucunun yüzünü/kimliğini bozan karikatürize stilizasyonlar veya kelimenin düz anlamlı klişe clipart'ları kullanma.
  - Sağ alt köşedeki YouTube süre etiketi (`16:9`) ya da Shorts arayüz kör noktalarının (`9:16` üst %15 / alt %25 / sağ kenar) üzerine metin, el veya kritik obje yerleştirme.
  - **Sahte Clickbait / Kanıtsız Vaat:** Videoda karşılığı olmayan bir sonucu vaat etme veya doğrulanamaz abartılar kurma; sahte vaat izlenme süresini ve izleyici güvenini zedeler.
  - **Görsel Promptuna Ham Video Açıklaması Yazma:** Video açıklaması veya özetini doğrudan görsel üretim aracına giden İngilizce promptun içine yapıştırma; açıklama yalnızca kavramsal analiz ve `Proof` çıkarımı için kullanılır.

- **YAP (Zorunlu):**
  - **Yatay `16:9` Varsayılan Ana Çapası (Sunucu Fotoğrafı + Koyu Sinematik Stüdyo):** Kullanıcı aksi yönde açık talimat vermedikçe her `16:9` kapakta sunucunun gerçek referans fotoğrafı yer alır (`sağ %35–40` alan, kamerayla doğrudan ve güven veren göz teması, doğal cilt dokusu, tutarlı kıyafet/gözlük, sahneye uygun somut el/vücut dili).
  - **Dikey `9:16` Seri Ayrışması (Oynatma Listesi Kimliği):** Aynı ana videodan kesilen/üretilen her Shorts oynatma listesi, Shorts sekmesinde diğer serilerden anında ayırt edilebilsin diye kendi `style-brief.json` görsel dünyasından veya serinin ana konusundan türetilmiş **tek bir tutarlı seri stili** taşır (seri içinde tüm kapaklar aynı görsel dili kullanır, seriler arası renk/motif değişir).
  - **150–160 px Mobil Küçültme / 0.5 Saniye Kuralı:** Telefon akışı boyutunda (150–160 px genişlik) yarım saniyede okunan devasa, ultra-kalın, yüksek kontrastlı Türkçe başlık (`2–4 kelime`) ve tek odak noktası. Video başlığını birebir tekrarlamak yerine başlığı tamamlar.
  - **Tek Bağlamsal Arka Plan İpucu / İmza Motif:** Başlığın önüne geçmeden, videonun konusunu tek bakışta destekleyen en fazla 1 atmosferik veya somut görsel ipucu kullan.
  - **Gerçek İçerik Vaadi (`Proof` Çapası):** Her kapak konsepti videoda savunulabilir gerçek bir kanıta, deneyime veya çatışmaya dayanmalıdır.

---

## 2. Yatay (`16:9`) İki Eksenli Tasarım Matrisi (Kanal Stüdyo Varyasyonu × Kompozisyon Arketipi)

Yatay `16:9` YouTube kapakları için prompt yazmadan önce videoyu iki eksende konumlandır: önce konunun ruhuna uygun **Sinematik Stüdyo Alt Yönünü** seç (Eksen 1), ardından her konsept için en yüksek tıklamayı getirecek **Kompozisyon Arketipini** belirle (Eksen 2).

### Eksen 1 — 3 Sinematik Stüdyo Alt Yönü + Sabit İngilizce `Style Anchor` Cümleleri

Tümü aynı koyu sinematik sunuculu kanal kimliği içindedir; seçilen alt yöne ait sabit `Style Anchor` cümlesini promptlarda koru:

1. **Sinematik Çalışma Stüdyosu & Sıcak Lamba Atmosferi (*Warm Desk Studio Authority — Varsayılan*):**
   - *Ne Zaman Kullanılır:* Rehber, geçiş planı, strateji, metin yazarlığı, üretkenlik ve kişisel marka videoları.
   - *Görsel Dil:* Koyu gece mavisi stüdyo ortamında ahşap çalışma masası, sıcak masa lambası bokeh'i, masada defter/kalem/dizüstü bilgisayar, sağda doğrudan kameraya bakan sunucu ve solda dev altın sarısı/beyaz blok başlık.
   - *Sabit `Style Anchor` (EN):* `Photorealistic high-CTR YouTube thumbnail set in a dark cinematic navy studio (#0B1628) with warm desk-lamp bokeh, crisp cool blue ambient fill, warm golden rim lighting separating the host from a softly blurred background, and massive bold golden-yellow (#F5B82E) and crisp white (#FFFFFF) Turkish display typography with heavy dark drop shadows.`
2. **Dramatik Konsept & Işıklı Görsel İpucu Stüdyosu (*Dramatic Concept & Illuminated Cue*):**
   - *Ne Zaman Kullanılır:* Kavram, kanca (hook), psikoloji, dönüşüm, büyüme ve strateji sırları videoları.
   - *Görsel Dil:* Derin gece mavisi stüdyoda sığ alan derinliğiyle arka planda konuyu tek bakışta hissettiren ışıklı tek bir görsel ipucu, ön planda çift yönlü ışıkla ayrılan sunucu portresi ve solda yüksek kontrastlı tipografi.
   - *Sabit `Style Anchor` (EN):* `Photorealistic high-CTR YouTube thumbnail in a deep midnight-navy cinematic studio (#0B1628) blending a softly illuminated contextual background cue with a razor-sharp foreground host portrait lit by cool blue studio backlight and warm golden-amber rim light, paired with massive bold golden-yellow (#F5B82E) and white (#FFFFFF) Turkish typography with crisp dark drop shadows.`
3. **Bölünmüş Işık & Zıtlık Stüdyosu (*Split-Lighting Contrast Studio*):**
   - *Ne Zaman Kullanılır:* "Herkes vs. Tek Kişi", "Eski vs. Yeni", karşılaştırma, vaka analizi ve manifesto videoları.
   - *Görsel Dil:* Soğuk koyu arduvaz-mavi gölgelerle sıcak altın-kehribar odak ışığı arasında net atmosferik ayrım, ön planda keskin sunucu portresi ve solda vurucu karşıtlık başlığı.
   - *Sabit `Style Anchor` (EN):* `Photorealistic high-CTR YouTube thumbnail featuring dramatic split studio lighting from cool muted slate-blue shadows into a rich warm golden-amber focal highlight, with a razor-sharp foreground host portrait, shallow depth of field, and massive bold golden-yellow (#F5B82E) and white (#FFFFFF) Turkish typography with heavy dark drop shadows.`

### Eksen 2 — 6 Sunuculu Kompozisyon Arketipi (`16:9`)

Aynı video için yapısal olarak farklı tıklama açıları üretmek üzere aşağıdaki 6 kompozisyon yapısından uygun olanları seç:

1. **Klasik Otorite & Stüdyo Masası *(Sol Metin / Sağ Sunucu — Varsayılan)*:** Sol `%55–60`'ta üst rozet + 2–3 satırlık dev sarı/beyaz başlık + isteğe bağlı alt rozet; sağ `%40`'ta masada veya stüdyoda güven veren sunucu.
2. **Sunucu + Işıklı Konsept İpucu *(Kavram & Strateji)*:** Sağda sunucu, sol/orta arka planda konuyu hissettiren tek bir sinematik görsel ipucu, solda yüksek kontrastlı blok tipografi.
3. **İkili Zıtlık / Çatışma (`A vs B`):** Arka planda soğuk/soluk kalabalık veya eski durum ile sıcak altın ışıkla ayrılan tek hedef/yeni durum kontrastı; sağda sunucu, solda vurucu tezat başlığı.
4. **Büyük Sayı & Sunucu Otoritesi *(Liste / Çerçeve / 3 Soru vb.)*:** Sol alanda devasa altın sarısı/beyaz sayı + 2–3 kelimelik başlık; sağda sunucunun doğal sayı/anlatım jesti (ör. 3 parmak veya açık avuç).
5. **Gizem & Merak Boşluğu *(Sorgulama / Kırılma Anı)*:** Daha derin gölgeli stüdyo, belirgin kenar ışığı, sunucuda hafif öne eğilen merak uyandırıcı duruş ve tek vurucu soru/tez başlığı.
6. **Sunucusuz Saf Sinematik Konsept *(Opsiyonel — Yalnızca Kullanıcı Özellikle İsterse)*:** Sunucu olmadan aynı koyu sinematik stüdyo, altın sarısı/beyaz tipografi ve tek fiziksel obje dili korunur.

---

## 3. Kanal Renk Paleti, Tipografi Hiyerarşisi, Işık & Sunucu Referans Disiplini

### `16:9` Kanal Renk Paleti (Varsayılan)
- **Koyu Stüdyo Zemini:** `#0B1628` (Derin Gece Laciverti) / `#111827` (Koyu Stüdyo Kömürü)
- **Birincil Vurgu & Ana Başlık:** `#F5B82E` / `#FACC15` (Sıcak Altın Sarısı, hafif parlak geçiş + koyu dış gölge)
- **İkincil Yüksek Kontrast Başlık:** `#FFFFFF` (Saf Beyaz)
- **Üst/Alt Rozet (*Pill Badge*):** Altın sarısı (`#F5B82E`) dolgu üzerinde koyu lacivert (`#0B1628`) kalın yazı **veya** koyu lacivert (`#0F223D`) ince sarı çerçeveli şerit üzerinde beyaz/sarı yazı; yüksek aciliyet bandı için kırmızı (`#D93829`) üzerinde beyaz yazı. **Sarı/kehribar zemin üzerine asla beyaz yazı yazılmaz.**
- **Stüdyo Işık Aksanları:** Soğuk mavi arka ışık (`#1E5AA8` / `#2563EB`) + sıcak kehribar kenar/lamba ışığı (`#F59E0B`).

### Tipografi Hiyerarşisi & Kelime Eşiği
- Tipografi alanında en fazla 3 görsel katman bulunur:
  1. Opsiyonel kısa üst rozet (`2–3 kelime`)
  2. Devasa 2 satırlık ana başlık (`2–4 kelime`, yüksek kontrastlı renk dönüşümü)
  3. Opsiyonel kompakt alt rozet veya damga (`2–3 kelime`)
- Kapak metni her zaman **Türkçe**, çift tırnak içinde, yazım hatasız ve mobil ekranda anında okunacak kadar devasa ve keskin olmalıdır (*massive, ultra-bold, razor-sharp display typography with heavy dark drop shadow*).
- **Kullanıcı Tanımlı Başlık & Opsiyonel Alt Başlık Hiyerarşisi:** Kullanıcı kendi **Ana Başlık** ve/veya **Alt Başlık** metnini verirse skill bunları **değiştirmeden birebir korur**.
- **6 Kelime Mobil Eşiği Uyarısı:** Kullanıcının verdiği başlık + alt başlık toplamda 6 kelimeyi aşarsa metin yine birebir korunur; ancak 150–160 px mobil okunabilirlik riskine karşı kısa bir uyarı ve isteğe bağlı daha kısa bir alternatif sunulur.

### Işık & Derinlik Kuralı (`16:9` ve Sunuculu `9:16`)
- Her sunuculu sahnede özneyi arka plandan 150 px genişlikte keskin biçimde koparmak için **çift yönlü stüdyo ışığı** kullanılır: arka plandan soğuk mavi ortam/dolgu ışığı (`cool blue studio ambient backlight`), sunucu omuzları, saç ve yanak kenarlarından sıcak altın-kehribar kenar ışığı (`warm golden-amber rim lighting`) ve sığ alan derinliği (`shallow depth of field with softly blurred studio background`).

### Sunucu Referans Fotoğrafı & Mimik Disiplini *(16:9 Varsayılanı)*
- Sunuculu tüm kapaklarda referans fotoğrafa sadakat prompta açıkça yazılır:
  `featuring the host from the uploaded reference photo, preserving the host's exact facial features, hair, and natural skin texture`
- Soyut duygu sıfatları ("samimi", "heyecanlı", "kararlı") yerine uzaktan okunabilen **somut fiziksel mimikler ve el dili** yazılır:
  - `direct confident eye contact with the camera, warm slight smile, open-palm explaining gesture`
  - `leaning slightly forward at a wooden desk holding a pen over an open notebook, looking directly into the lens`
  - `naturally holding up three fingers at chest height while maintaining direct confident eye contact with the camera`
- Kıyafet tutarlılığı korunur (aksi belirtilmedikçe referans fotoğraftaki referans fotoğraftaki koyu stüdyo kıyafeti: `wearing clean dark studio attire matching the reference photo`).

---

## 4. Format ve Güvenli Alan (Safe Zone) Mimarisi

### A. Yatay Kapak (`16:9` — Standart YouTube Videosu)
- **Asimetrik Denge (`Sol %55–60 Tipografi / Sağ %35–40 Sunucu`):** Dev blok başlık ve rozetler sol tarafa; sunucu portresi sağ tarafa yerleşir. Arka plandaki bağlamsal ipucu başlığın arkasına veya sol-orta derinliğe sığ alan derinliğiyle gömülür.
- **Sağ Alt Köşe Koruması (*Timestamp Safe Zone*):** Sağ alt köşede YouTube süre etiketi yer aldığı için sunucunun koyu omuz/gövde altı sağ alt köşeye konumlandırılır (`positioning the host's dark charcoal blazer in the bottom-right corner so the video timestamp sits cleanly over dark fabric without covering hands, face, or text`).

### B. Dikey Kapak (`9:16` — YouTube Shorts / Oynatma Listesi Seri Kimliği)
- **Merkezi Odak (*Center-Weighted Safe Zone*):** Shorts akışında üst `%15`, alt `%25` (video başlığı, kanal adı, ses çubuğu) ve sağ kenar arayüz tarafından kapatılır; profil ızgarasındaki `1:1` / `3:4` kırpmalarda da kritik yazılar **merkez `1080×1350` güvenli bölgenin içinde** kalır.
- **Seri Bazlı Görsel Ayrışma (*Series-Distinct Shorts Covers*):**
  - `16:9` ana videolardaki tekil stüdyo kimliğinin aksine, her ana videodan üretilen Shorts oynatma listesi, Shorts sekmesinde diğer serilerden 1 saniyede ayırt edilebilmek için **ana videonun `style-brief.json` görsel dünyasından (veya serinin ana konusundan) türetilmiş özgün bir `Series Style Anchor`** kullanır.
  - Her yeni `9:16` Shorts oynatma listesi kapağı tasarlarken önce `referanslar\KAPAK_STIL_HAFIZASI.md` defterini kontrol et; daha önce kullanılan seri stilini tekrar etme, ana videonun `style-brief.json` dünyasına veya seçkin havuza göre ayrışan yeni bir `Series Style Anchor` belirle ve onaylandığında deftere işle.
  - Aynı oynatma listesindeki tüm Shorts kapakları aynı renk paleti, tipografi karakteri ve imza görsel motifini (`signature_move`) paylaşır; farklı oynatma listeleri zemin rengi, vurgu rengi ve fiziksel doku/motif bakımından birbirinden bilinçli olarak ayrışır.
  - **Sunucu Katılımı (`9:16`):** Hızlı seri ayrımı için varsayılan olarak **Sunucusuz Editoryal/Tipografik Seri Kapağı** tercih edilebilir; kullanıcı isterse aynı `Series Style Anchor` çerçevesine alt-orta güvenli bölgede sunucu portresi eklenir.
  - **Sabit Kanal Yerleşim İskeleti:** Üst güvenli bölgede küçük seri rozeti (`SERİ ADI · 01`), merkezde `2–4` kelimelik dev Türkçe başlık + tek imza görsel motifi, alt güvenli sınırın hemen üzerinde küçük `UZMAN / KANAL İMZASI` imzası; üst `%15`, alt `%25` ve sağ kenar ise açık ve sakin zemin olarak tarif edilir.

---

## 5. Çift Üretim Modu & Prompt Mimarisi (Pembe Fil Temizliği)

Hem **ChatGPT Free (GPT Image)** hem de **Google Flow Pro (Nano Banana / Nano Banana Pro)** derin muhakemeli doğal dil modelleridir. Bu nedenle eski tip negatif yasak listeleri ve virgüllü etiket çorbaları kullanılmaz.

### İki Çıktı Modu (İş Akışında Duruma Göre Seçilir)
- **Mod B — Tek Seferde Gömülü Tipografi (`Baked-in Text` — Varsayılan):**
  - Kullanıcı aksini belirtmedikçe varsayılan hızlı üretim modudur.
  - Dev yüksek kontrastlı Türkçe blok başlık ile varsa üst/alt rozetler çift tırnak içinde doğrudan prompta yazılır.
- **Mod A — Metinsiz Temiz Taban (`Clean Base` — Canva/Photoshop & A/B Test Modu):**
  - Kullanıcı "Canva/Photoshop'ta yazı ekleyeceğim", "metinsiz temiz taban" veya "A/B başlık testi" istediğinde seçilir.
  - Görsel **`%100 metinsiz`** (`completely textless`) üretilir; başlığın oturacağı alan pozitif dille temiz, sakin, bulanık veya dokulu açık alan olarak tarif edilir.
  - Çıktıda Canva/Photoshop'ta eklenecek Türkçe kanca metin + renk ve rozet yerleşim brifi ayrıca verilir.

### ChatGPT Image & Google Flow Pro Doğal Dil Brifi Kuralları
- **Doğal Dil Brifi (3–4 Cümle / 65–105 Kelime):** Virgülle ayrılmış etiket yığınları (`8k, hyperdetailed, cinematic`) ve Midjourney parametreleri (`--ar`, `--no`) yerine, bir sanat yönetmeninin prodüksiyon ekibine yazdığı **3–4 akıcı İngilizce cümleden** oluşan pozitif bir brif yazılır.
- **Pembe Fil Temizliği (Kesin Kural):** Klişe ve istenmeyen stil yasakları (düşük kontrast, plastik AI cilt, kalabalık metin, sağ alt köşe engeli) **yalnızca düşünme/planlama aşamasında** uygulanır. Son İngilizce promptun içine `"Strictly no..."`, `"Do not include..."`, `"no cluttered..."`, `"no text..."` gibi negatif ifadeler **ASLA** yazılmaz; bunun yerine istenen görünüm tamamen **pozitif fiziksel dille** tarif edilir (`clean dark navy studio space`, `completely textless`, `natural skin texture`, `sharp foreground host portrait against a softly blurred dark background`).
- **Video Açıklaması Ayrımı (Analiz Girdisi ≠ Görsel Promptu):** Kullanıcının verdiği video açıklaması, senaryo veya transkript yalnızca **kavramsal analiz, `Proof` çıkarımı ve arka plan ipucu/mimik seçimi** için kullanılır. Görsel üretim aracına giden İngilizce prompta ham video açıklaması değil, o açıklamadan damıtılmış **somut fiziksel sahne, ışık, jest ve metin** yazılır.

### Opsiyonel Alternatif Araç Uyarlama Kuralları *(Yalnızca Kullanıcı Açıkça İsterse)*
- **Midjourney V7:** Kullanıcı açıkça Midjourney çıktısı isterse, doğal dil brifinin sonuna `--ar 16:9` (veya `--ar 9:16`), sunucu referansı için `--oref [URL] --ow 150` ve yalnızca en sona `--no text, watermark` eklenir. Bu sözdizimi ChatGPT Image veya Nano Banana Pro promptlarına **asla** karıştırılmaz.
- **Ideogram 4.5 / 4.6:** `Magic Prompt: Off`, `High Quality`, `16:9` veya `9:16` ayarları önerilir; metin çift tırnak içinde yazılır ve sonradan düzenlemek için *Ideogram Studio → Layerize Text* önerilir.

---

## 6. Temel İş Akışı (5 Adım)

1. **Videoyu, Gerçek Kanıtı (`Proof`) ve Çatışmayı Analiz Et:** Videonun başlığına ek olarak verilen açıklama, özet, `.srt` transkript veya `style-brief.json` dosyasından en çarpıcı gerilimi ve videoda gerçekten savunulabilir olan somut kanıtı (`Proof`) çıkar. Kullanıcı kendi başlık metnini verdiyse birebir kilitle; vermediyse video başlığını birebir tekrarlamayan **2–4 kelimelik vurucu kapak başlıkları + opsiyonel kısa üst/alt rozetler** belirle.
2. **Format, Konsept Sayısı, Sunucu Katılımı & Modu Belirle:**
   - **Yatay `16:9`:** Kullanıcı "tek kapak" istemedikçe, YouTube *Test & Compare* için **yapısal olarak farklı 3 konsept açısı** (A/B/C Paketi — farklı kompozisyon arketipleri) kurgula; sunucu referans fotoğrafı entegreli ve Mod B ile çalış.
   - **Dikey `9:16` Shorts Serisi:** Önce `referanslar\KAPAK_STIL_HAFIZASI.md` defterini kontrol ederek önceki serilerden ayrışan **tek bir sabit `Series Style Anchor`** kilitle (ana videonun `style-brief.json` dünyasından veya seçkin havuzdan türet; onaylandığında deftere işle) ve listedeki her Short için bu sabit stili koruyan bireysel kapak promptlarını çıkar.
3. **Eksen / Seri Eşleştirmesi Yap:** `16:9` için Eksen 1 Stüdyo Alt Yönü + Eksen 2 Kompozisyon Arketipini; `9:16` için seri renk paleti + tipografi + imza görsel motifini kilitle.
4. **Klişe & Görsel Kalabalığı Ele:** İlk akla gelen dağınık veya düşük kontrastlı öğeleri düşünme aşamasında eleyip 150 px ekranda yarım saniyede ayrışacak tek bağlamsal ipucu/motif + yüksek kontrastlı tipografi dengesini kur.
5. **Doğal Dil Brifini Yaz & Seri Tutarlılığı Notu Ekle:** Pozitif fiziksel tarif ve Pembe Fil temizliği kurallarına sadık kalarak yerleşimi, metni/sunucuyu, sabit `Style Anchor` / `Series Style Anchor` cümlesini ve güvenli alanları **3–4 akıcı İngilizce cümle (65–105 kelime)** halinde yaz; en alta araç/referans görsel yükleme notunu ekle.

---

## 7. Çıktı Şablonu

### A. Yatay `16:9` Çıktı Şablonu (Varsayılan 3'lü A/B/C Paketi)
1. **Video Özeti, Kanıt Çapası & Kanal Sanat Yönü:** Temel çatışma & `Proof`, seçilen koyu stüdyo alt yönü + sabit `Style Anchor` (EN), üretim modu (Mod B / Mod A).
2. **Konsept Paketi (Konsept A / B / C):** Kompozisyon arketipi, elenen ilk refleks klişesi, bağlamsal ipucu + sunucu jesti + CTR kancası, kapak Türkçe metni, `16:9` 3–4 cümlelik İngilizce prompt (65–105 kelime).
3. **Seri Tutarlılığı & Referans Fotoğraf Yükleme Notu.**

### B. Dikey `9:16` Shorts Serisi Çıktı Şablonu
1. **Oynatma Listesi Sanat Yönü & Sabit `Series Style Anchor` (EN):** Önceki serilerden nasıl ayrıştığı, renk paleti, tipografi, imza görsel motifi ve serinin tüm kapaklarında birebir kullanılacak sabit `Series Style Anchor` (EN).
2. **Her Short İçin Kapak Kartı & Prompt:**
   - **Dosya / Başlık & Kapak Metni:** Üst Rozet | Üstü Çizili / İkincil Metin *(varsa)* | Dev Ana Başlık (`2–4 kelime`) | Alt Damga/Etiket
   - **`9:16` Kapak Promptu (ChatGPT Image & Google Flow Pro):** `3–4` akıcı İngilizce cümle (65–105 kelime), merkez `1080×1350` güvenli alan yerleşimi, sabit `Series Style Anchor` ve üst `%15` / alt `%25` / sağ kenar pozitif açık zemin tarifi.
3. **Seri Tutarlılığı Notu:** İlk üretilen ve onaylanan kapak PNG'sinin Google Flow Pro ve ChatGPT Image'da serinin geri kalanı için görsel referans olarak yüklenmesi.

---

## 8. İki Aşamalı Öz-Denetim ve Yayın Öncesi Kontrol Listesi

### A. Prompt Öz-Denetimi *(Yanıtı Sunmadan Önce Doğrula)*
1. ChatGPT Image / Nano Banana Pro promptlarının hiçbirinde `"Strictly no..."`, `"Do not include..."`, `"no X, no Y"` Pembe Fil bloğu, virgüllü etiket yığını veya Midjourney `--` parametresi yok.
2. Promptlar 3–4 akıcı İngilizce cümleden (65–105 kelime) oluşuyor ve seçilen `Style Anchor` / `Series Style Anchor` cümlesini koruyor.
3. `16:9` kapaklarda sunucu referans fotoğrafı entegrasyonu (yüz hatları, doğal cilt dokusu, referans fotoğrafa uygun koyu stüdyo kıyafeti ve somut jest) eksiksiz yazılmış.
4. Kapak iddiası videodaki gerçek kanıtla (`Proof`) tutarlı; sahte clickbait veya doğrulanamaz abartı yok.
5. Mod B'de kapak metni (kullanıcı tanımlı metin varsa birebir korunmuş, toplam 6 kelimeyi aşıyorsa 150 px uyarısı eklenmiş) yazım hatasız ve çift tırnak içinde; Mod A'da ise görsel `%100 metinsiz` (`completely textless`) ve ayrı Canva/Photoshop tipografi brifi ekli.
6. Güvenli alanlar (`16:9` sağ alt koyu ceket alanı / `9:16` üst %15, alt %25, sağ kenar açık alan) pozitif dille tarif edilmiş; ham video açıklaması İngilizce prompta sızmamış.

### B. Yayın Öncesi 150–160 px & Teknik Teslim Kontrolü *(Üretilen Görsel İçin Kullanıcı Kontrolü)*
1. **150–160 px Küçültme Testi:** Üretilen görseli telefon akışı boyutuna (~150–160 px genişlik) küçültüp incele; yüz ifadesi/motif ve başlık yarım saniyede seçilmiyorsa arka planı sadeleştirip metni büyüt.
2. **Harf Harf Yazım & Türkçe Karakter Kontrolü:** Gömülü metinde (`ş, ğ, ü, ö, ç, ı, İ`) tek bir harf hatası olmadığından emin ol; model harf bozuyorsa Mod A (metinsiz taban + Canva/Photoshop) akışına geç.
3. **Arayüz Çakışma & Yüz Sadakati Kontrolü:** `16:9` sağ alt süre rozetinin (ve varsa Nano Banana filigranının) ya da `9:16` Shorts arayüzünün kritik metni/eli kapatmadığını doğrula.
4. **Teknik Yükleme Standartları:** `16:9` (`1280×720` veya `3840×2160` px) ya da `9:16` (`1080×1920` px), `JPG` veya `PNG` formatında ve `2 MB` dosya sınırının altında dışa aktar.

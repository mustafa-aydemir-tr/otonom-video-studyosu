# Çift Üretim Modu, Doğal Dil Prompt Mimarisi ve Araç Kuralları

Hem **ChatGPT Free (GPT Image)** hem de **Google Flow Pro (Nano Banana / Nano Banana Pro)** derin muhakemeli doğal dil modelleridir; eski tip negatif yasak listeleri ve virgüllü etiket çorbaları kullanılmaz.

---

## 1. İki Çıktı Modu
- **Mod B — Tek Seferde Gömülü Tipografi (`Baked-in Text` — Varsayılan):**
  - Kullanıcı aksini belirtmedikçe hızlı üretim modudur.
  - Dev yüksek kontrastlı Türkçe blok başlık ile varsa üst/alt rozetler çift tırnak içinde doğrudan prompta yazılır.
- **Mod A — Metinsiz Temiz Taban (`Clean Base` — Canva/Photoshop & A/B Test Modu):**
  - Kullanıcı "Canva/Photoshop'ta yazı ekleyeceğim", "metinsiz temiz taban" veya "A/B başlık testi" istediğinde seçilir.
  - Görsel **`%100 metinsiz`** (`completely textless`) üretilir; başlığın oturacağı alan pozitif dille temiz, sakin, bulanık veya dokulu açık alan olarak tarif edilir.
  - Çıktıda Canva/Photoshop'ta eklenecek Türkçe kanca metin + renk ve rozet yerleşim brifi ayrıca verilir.

---

## 2. ChatGPT Image & Google Flow Pro Doğal Dil Brifi Kuralları
- **Uzunluk ve Biçim (`3–4 cümle / 65–105 kelime`):** Virgülle ayrılmış etiket yığınları (`8k, hyperdetailed, cinematic`) ve Midjourney parametreleri (`--ar`, `--no`) yerine, bir sanat yönetmeninin prodüksiyon ekibine yazdığı **3–4 akıcı İngilizce cümleden** oluşan pozitif bir brif yazılır.
- **Pembe Fil Temizliği (Kesin Kural):** İstenmeyen öğeler (düşük kontrast, plastik AI cilt, kalabalık metin, sağ alt köşe engeli) **yalnızca planlama aşamasında** elenir. Son İngilizce promptun içine `"Strictly no..."`, `"Do not include..."`, `"no cluttered..."`, `"no text..."` gibi negatif ifadeler **ASLA** yazılmaz; istenen görünüm tamamen pozitif fiziksel dille tarif edilir (`clean dark navy studio space`, `completely textless`, `natural skin texture`, `sharp foreground host portrait against a softly blurred dark background`).
- **Video Açıklaması Ayrımı:** Kullanıcının verdiği açıklama/senaryo/transkript yalnızca kavramsal analiz, `Proof` çıkarımı ve arka plan ipucu/mimik seçimi için kullanılır. İngilizce prompta ham açıklama değil, damıtılmış **somut fiziksel sahne, ışık, jest ve metin** yazılır.

---

## 3. Opsiyonel Alternatif Araç Uyarlama Kuralları *(Yalnızca Kullanıcı Açıkça İsterse)*
- **Midjourney V7:** Doğal dil brifinin sonuna `--ar 16:9` (veya `--ar 9:16`), sunucu referansı için `--oref [URL] --ow 150` ve yalnızca en sona `--no text, watermark` eklenir. Bu sözdizimi ChatGPT Image veya Nano Banana Pro promptlarına **asla** karıştırılmaz.
- **Ideogram 4.5 / 4.6:** `Magic Prompt: Off`, `High Quality`, `16:9` veya `9:16` ayarları önerilir; metin çift tırnak içinde yazılır ve düzenleme için *Ideogram Studio → Layerize Text* önerilir.

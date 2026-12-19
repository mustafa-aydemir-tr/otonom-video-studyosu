---
name: youtube-thumbnail-generator
description: >-
  YouTube yatay 16:9 (koyu sinematik stüdyo + sunucu fotoğrafı) ve dikey 9:16 Shorts (seri bazlı özgün stil) kapak konseptleri ile ChatGPT Image / Google Flow Pro doğal dil promptları üretir. "Hangi kapak açısı daha çok tıklar, 150px mobilde okunur mu, metin çok mu uzun, sahte clickbait mi, A/B/C adaylarından hangisini seçmeliyim, kapak promptu yaz" gibi yargı ve üretim sorularında kullan.
---

# YouTube Kapak Görseli (Thumbnail) Prompt Üretici (`16:9` & `9:16`)

Konu, başlık, açıklama, senaryo, `.srt` transkript veya `style-brief.json` dosyasını analiz ederek:
* **Yatay `16:9`** için koyu sinematik stüdyo + sunucu referans fotoğrafı + altın sarısı/beyaz blok tipografi kanal kimliğini (`3'lü A/B/C` paketi),
* **Dikey `9:16` Shorts** için oynatma listesi bazlı özgün `Series Style Anchor` kapak konseptlerini ve ChatGPT Image / Google Flow Pro doğal dil promptlarını üretir.

---

## Referans Yönlendirme (Reference Routing)

| Kullanıcı Sorusu / Aşama | Yerel Referans |
|---|---|
| `16:9` stüdyo alt yönleri (`Style Anchor`), 6 kompozisyon arketipi, kanal renk paleti, 6 kelime eşiği, sunucu referans/mimik disiplini ve sağ alt güvenli alan nedir? | [Yatay 16:9 matris](references/yatay-16-9-matris.md) |
| `9:16` Shorts oynatma listesi seri ayrışması, `KAPAK_STIL_HAFIZASI.md` kontrolü, `1080×1350` güvenli alan ve sabit yerleşim iskeleti nedir? | [Dikey 9:16 seri kimliği](references/dikey-9-16-seri-kimligi.md) |
| Mod B vs Mod A (metinsiz temiz taban), 3–4 cümle / 65–105 kelime doğal dil brifi, Pembe Fil temizliği ve opsiyonel Midjourney/Ideogram kuralları nedir? | [Prompt mimarisi ve araçlar](references/prompt-mimarisi-ve-araclar.md) |
| `16:9` ve `9:16` çıktı şablonları, iki aşamalı öz-denetim, `150–160 px` teslim kontrolü ve `__V07-K1` / `__V07-S01-K1` kodlaması nasıl? | [Şablonlar ve öz-denetim](references/sablonlar-ve-oz-denetim.md) |
| A/B/C kapaklarından hangisini seçmeliyim, yazı çok mu uzun, `150 px` mobilde okunur mu, sahte clickbait mi? | [Muhalif kapak jürisi](references/muhalif-kapak-juri.md) |

> **Yerel bütünlük kuralı:** Yukarıdaki dosyaları yalnızca yerel skill klasöründen oku; uzak URL uydurma. Eksik dosya varsa eksikliğini belirtip çekirdek akışla devam et.

---

## Temel Felsefe (`150 px / 0.5 sn` & `Proof` Çapası)

- **YAPMA:**
  - `16:9` ana YouTube kapaklarında düz krem/beyaz kâğıt eskizleri veya düşük kontrastlı illüstrasyonlar üretme.
  - Küçük puntolu yazı, uzun cümle, `3+` dağınık arka plan öğesi, jenerik stok poz, plastik AI cilt veya sahte clickbait kullanma.
  - Sağ alt YouTube süre etiketine (`16:9`) veya Shorts arayüz kör noktalarına (`9:16` üst `%15` / alt `%25` / sağ kenar) metin/el koyma.
  - İngilizce görsel promptuna ham video açıklaması yapıştırma veya `"Strictly no..."` / `"Do not include..."` Pembe Fil yasağı yazma.
- **YAP:**
  - **`16:9` Ana Çapa:** Aksi söylenmedikçe sunucunun gerçek referans fotoğrafı (`sağ %35–40`) + koyu sinematik stüdyo.
  - **`9:16` Seri Ayrışması:** Her oynatma listesi `style-brief.json` dünyasından türetilmiş tek bir özgün `Series Style Anchor` taşır.
  - **150–160 px Mobil Okunabilirlik:** `2–4` kelimelik dev, ultra-kalın Türkçe başlık (video başlığını tekrarlamaz, tamamlar) + tek bağlamsal ipucu/motif.
  - **Analitik Ön-Okuma:** Konsept seçmeden önce `analitik\ogrenimler.md` içindeki `active` (`KANITLANDI`) ve `watch` (`TEST EDİLİYOR`) kapak bulgularını kontrol et.
  - **Eşit Ağırlık (Simetri):** A/B/C adaylarını ve arketipleri eşit uzunluk ve detayda sun.

---

## Çekirdek İş Akışı (5 Adım)

1. **Analiz & `Proof` Çıkarımı:** Başlık, açıklama, `.srt` veya `style-brief.json`'dan temel gerilimi ve videoda savunulabilir kanıtı (`Proof`) çıkar; kullanıcı başlığı varsa birebir koru (6+ kelimeyse `150 px` uyarısı ekle).
2. **Format, Mod & Sayı Seçimi:** `16:9`'da varsayılan **3'lü A/B/C paketi** (Mod B / Mod A); `9:16`'da önce `referanslar\KAPAK_STIL_HAFIZASI.md` kontrolü yapıp tek sabit `Series Style Anchor` kilitle.
3. **Eksen / Seri Eşleştirmesi:** [yatay-16-9-matris.md](references/yatay-16-9-matris.md) veya [dikey-9-16-seri-kimligi.md](references/dikey-9-16-seri-kimligi.md) ile yapısal açı ve güvenli alanları belirle.
4. **Muhalif Jüri & Klişe Eleme:** İlk refleks kalabalığını ele; karar/seçim sorusu varsa [muhalif-kapak-juri.md](references/muhalif-kapak-juri.md) ile 3 mercekli anlaşmazlık özetini üret.
5. **Doğal Dil Brifi & Öz-Denetim:** [prompt-mimarisi-ve-araclar.md](references/prompt-mimarisi-ve-araclar.md) kurallarıyla `3–4` İngilizce cümle (`65–105 kelime`) yaz; [sablonlar-ve-oz-denetim.md](references/sablonlar-ve-oz-denetim.md) iki aşamalı kontrolü ve `__V07-K1/K2/K3` (`__V07-S01-K1`) kodlamasıyla teslim et.

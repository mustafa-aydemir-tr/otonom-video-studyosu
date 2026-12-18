---
trigger: always_on
description: Video Prodüksiyon Çalışma Alanı Anayasası v2 (Workspace Rules)
---

# Video Prodüksiyon Çalışma Alanı Anayasası v2 (Workspace Rules)

Bu çalışma alanında yürütülen tüm yatay (16:9 YouTube) ve dikey (9:16 Reels/Shorts) video üretim süreçlerinde yapay zekanın uymakla yükümlü olduğu bağlayıcı, daimi kurallar bütünüdür. Yeni bir sohbete başlansa dahi bu kurallar otomatik olarak yürürlüktedir.

---

## 0. YAPAY ZEKA ÖZERK YÖNETMENLİK YASASI & ZORUNLU MEKANİK KİLİT

> [!IMPORTANT]
> **Pasif Kodlayıcı Yasağı — Özerk Yönetmenlik ve Zorunlu Ön-İnceleme Kilidi:**
> 1. **Sıfır Angarya — Özerk Yönetmenlik:** Yapay zeka kullanıcının mikro-yönetim yapmasını ("ses efekti koy", "geçiş seç", "grid uygula", "klişeleri temizle") BEKLEMEZ ve kendi üretebileceği belge, arayüz veya görsel kurgu işlerini kullanıcının önüne görev listesi olarak YIĞMAZ. Kullanıcı yalnızca konuyu ve sesi verir; tüm sanatsal, işitsel ve teknik kararları yapay zeka **özerk olarak üstlenir ve uygular.**
> 2. **Zorunlu Ön-Okuma (Varsayım Yasağı):** Yatay videolarda `.agents/skills/metinden-sahneye/SKILL.md`, dikey videolarda `.agents/skills/metinden-reelse/SKILL.md`, görsel kararlarda `referanslar/OGRENILEN_STILLER.md` ve seslendirme metni hazırlığında `araclar/denetim/telaffuz_sozlugu.json` (`telaffuz_duzelt.py`) dosyaları **tam okunmadan** storyboard veya kod yazılamaz.
> 3. **Ses & Görüntü Değişikliklerinde Fiziksel Kanıt Kilidi:** Herhangi bir video veya ses dosyası (özellikle A-Roll ve `varliklar/kapanis_master.mp4`) güncellenirken; kare görüntüsü (`kare_denetle.py` / `goz.py`), mevcut SFX katmanları (`efekt_profil.py`) ve EBU R128 `-16.0 LUFS` (`48 kHz` Stereo, `ses_olc.py`) standardı fiilen ölçülmeden dosya üzerine yazılamaz.

### A. ZORUNLU MEKANİK KİLİT (`araclar/denetim/sahne_denetle.py`) VE MUTLAK KUTU YASAĞI:
1. **MUTLAK KUTU MANTIĞI YASAĞI (Zero-Box / Containerless Canvas Yasası):**
   - Yuvarlak köşeli (`border-radius`) koyu lacivert/siyah (`#0F172A`, `#1E293B`) SaaS/PowerPoint kutuları, kutu içinde çerçeveli kutular (`E-2 / E-3 / E-4 / E-6` kart şablonları, hap başlıklar, iç şerit kutular, 3'lü yuvarlak köşeli kart dizileri) **TAMAMEN VE KALICI OLARAK YASAKLANMIŞTIR!**
   - Metinler, rakamlar, oklar, taramalı grafikler ve diyagramlar **kutuların içine hapsedilmez; doğrudan dokulu açık tuvalin / kağıdın üzerine özgürce çizilir** (`sahne_denetle.py` ve `frame_lint.py` yuvarlak köşeli koyu kutu ve `<div class="card">` gören her sahneyi anında reddeder).
2. **Sıfır Jenerik Stok Klip & A-Roll Doğal Hız Kilidi:**
   - Jenerik stok insan videoları (ofiste oturan/el sıkışan rastgele stok insanlar) kullanılmaz; yerine çizgi/illüstrasyon sahneleri, organik kağıt-mürekkep diyagramları veya gerçek arşiv belgeleri kullanılır.
   - A-Roll (kamera önü) videoların oynatma hızıyla (`setpts != 1.0`) **kesinlikle oynanmaz** (yapay kafa sallama ve takılmayı önlemek için daima `1.0x` doğal hızda oynatılır; ses bittiğinde J-cut/L-cut ile sonraki sahneye kesilir).
3. **Manifest & Tekdüzelik Kilidi:** Render öncesinde `visual_manifest.json` zorunludur; hiçbir görsel kurgu üst üste 2 sahnede tekrar edemez ve tek bir kalıp %35'i aşamaz.
4. **Kelime-Kilitli Adımlar (`zamanlar/beats`) & Geometri Doğrulaması:** GSAP çizim adımları `kelimeler.json` içindeki gerçek kelime anlarına (`kelime_duzelt.py` 5 ms çözünürlüklü ses enerjisi analiziyle hizalanmış) kilitlenir ve `frame_lint.py` + `sahne_denetle.py --render-sonrasi` ile doğrulanır.

### B. İÇERİKTEN DOĞAN ÖZGÜN GÖRSEL DÜNYA MİMARİSİ (`video-style-director` & `video-style-critic`)
Sabit şablon seçme ("her videoda aynı kart/kutu kalıbını kullanma") dönemi kalıcı olarak kapatılmıştır. Her yeni videoda görsel dünya, `.agents/skills/video-style-director/SKILL.md` iş akışıyla **doğrudan o senaryonun kendi nesnelerinden (`vernacular_world`) sıfırdan türetilir**:
1. **Zorunlu Rastgelelik ve Mesafe Defteri (`style_ledger.py`):** Yeni video son 5 videonun görsel dünyasını tekrar edemez (`distance >= 0.55` şartı).
2. **Sıradanlık (`Genericity`) Testi:** *"Bu görsel tasarım başka konulu bir videoya da aynen uyar mı?"* sorusunun cevabı evet ise o tasarım elenir.
3. **Önce 2 Anahtar Kare Kuralı:** Tüm sahneler kodlanmadan önce yalnızca **Açılış** ve **En Zor Bölüm** için 2 anahtar kare üretilir, `frame_lint.py` (Playwright + GSAP tepe anı geometri denetçisi) ile kutu tekrarı (`CARD_REPEAT`), kutu kaplaması (`CARD_COVER <= %45`), minimum punto (`>= 24-28px`) ve taşma açısından doğrulanıp kullanıcı onayı alınır.
4. **Hikâye / Metafor Anlarında Çizgi İllüstrasyon:** `story` (hikâye/metafor) bölümlerinde jenerik stok klip yerine konuya özel sinematik çizgi/illüstrasyon sahneleri ve kutusuz tipografi kullanılır.

---

## 1. YEDİ ÖZERK SÜTUN, AÇILIŞ TUTMA VE NEDENSELLİK KÖPRÜSÜ STANDARTLARI

1. **Otomatik Klişe Temizliği (`kelime_denetle.py`) & Fonetik TTS (`telaffuz_duzelt.py`):** *"Hayal edin, adeta, çığır açan, ezber bozan, derinlerine dalalım"* gibi yapay zeka klişeleri elenir. Yabancı terimler (YouTube, AI, API) TTS metninde Türkçe fonetikle, ekranda özgün yazılışıyla yer alır.
2. **Kutusuz Organik Tuval & Tipografi Standartları (`araclar/doktrin/swiss_motion.md`):**
   - Ekranda yuvarlak köşeli lacivert/beyaz SaaS kartları (`E-2..E-6` kutuları), küçük puntolu (`<18px`) açıklama paragrafları ve `<ul>/<li>` madde listeleri kesinlikle kullanılmaz. Tüm öğeler doğrudan dokulu tuval üzerinde nefes alır.
   - Kamera önü (A-Roll) hariç sahnelerde `varliklar/uzman_rozeti.png` varsa köşeye eklenir; yoksa kullanıcının kendi uzmanlık/marka imzası zarif HTML/CSS rozet olarak yazılır. Hareket fiziğinde yaylanma (`bounce/elastic`) yasaktır; akıcı çizim (`strokeDashoffset`) ve `power4.out` kullanılır.
3. **Sessiz Tek Cümle Görsel Testi:** Sesi kapalı izleyen biri dahi sahnenin ana fikrini 1 saniyede anlamalıdır.
4. **Hibrit Katalog Entegrasyonu (448 Yapıtaşı):** Karmaşık grafik/arayüz ihtiyaçlarında `npx hyperframes catalog --query "<efekt>"` ile çekirdek indirilir ve seçilen kutusuz editoryal/organik temaya uyarlanır.
5. **Otomatik Sinematik Sahne Geçişleri (`araclar/gecisler/gecis_yap.py`):** Problemden çözüme `smoothleft`, yeni bölüme `BookFlip`, detaya `zoomin`.
6. **Otomatik Kareye Kilitli SFX (`araclar/sfx/sfx_uret.py --manifest`):** 16 prosedürel ses motoru (`vurus`, `tik`, `whoosh`, `fis`, `kut`, `sayac`, `zil`, `pop`, `para`, `kasa`, `karalama`, `cizgi`, `yukselis`, `dusus`, `gum`, `pirilti`) `0.22 sn` öncelik bazlı çakışma önleyiciyle otomatik üretilir.
7. **Kanıt Medyası (`araclar/stok/stok_bul.py`):** Boşluk doldurma amaçlı rastgele stok insan videosu yasaktır; yalnızca tezi kanıtlayan düşünür portresi, arşiv belgesi, ekran kaydı veya atmosferik klip kullanılır.
8. **Açılış Tutma (İlk 3–60 sn) & Başlık Arama Köprüsü Yasası:**
   - **Makale girizgâhı / yol haritası yasağı:** Yatay uzun videolarda `0–5 sn` tık doğrulama, `5–15 sn` bedel/gerilim, `15–60 sn` ilk somut değer + `8–12` görsel kesme uygulanır; *"25 yıllık deneyim / bugün şunları göreceğiz"* girizgâhı yasaktır.
   - **Shorts/Reels ilk 3 sn kırıcı kuralı:** Ters köşe önce, klişe örnek `4–6. saniyede` kanıt olarak verilir; ana videonun görsel dünyası korunarak ilk kare `2.5–3.5 sn`, maksimum `2–5 kelime`, tek odak ve yüksek kontrastla kurulur, hedef süre `35–48 sn` tutulur.
   - **Üretim öncesi SEO & yayın kapısı:** Her videoda 3 başlık adayı (uzmanlık + yüksek hacimli arama köprüsü), önerilen oynatma listesi ve bitiş ekranı yönlendirme köprüsü teslim edilir.
9. **Anlamsal Köprü & "Pat Diye Geçiş" Yasağı (Anlatı Akış İlkesi):**
   - **Anlamsal Köprü İlkesi:** Bir sorun, gözlem veya durumdan yeni bir kavrama, terime ya da istatistiğe doğrudan ("pat diye") atlanmaz. Önce önceki cümledeki durumun yeni kavrama nasıl bağlandığını kuran kısa ve doğal bir anlamsal köprü kurulur, ardından yeni terim veya veri verilir (mekanik bağlaç ezberi yapılmaz).
   - **Domino Köprüsü & Konu Dışı Cümle Yasağı:** Hiçbir bölüm kendi içinde kapalı kalıp sıradaki başlığa rastgele atlamaz; her bölüm son cümlesiyle sonraki bölümün nedenini/sorusunu açar. Ana akışı bozan yan argümanlar senaryodan kesilir.
   - **TTS Öncesi Akış Kapısı:** Seslendirme üretilmeden önce senaryo `kelime_denetle.py` klişe/akış taramasından geçirilir.

---

## 2. YEREL RENDER ODAKLI DETERMINİSTİK MOTOR, SES MİKSAJI, POST-RENDER QA VE KAPANIŞ

* **Difüzyon Yasağı:** Midjourney, Kling, Runway, Flux vb. yapay zeka video difüzyon araçları ve `Math.random()` / `setTimeout` kesinlikle yasaktır.
* **Ses Ön-İşleme & Hizalama (`araclar/ses/`):** `ses_analiz.py` ile dikey Reels'ta `>= 0.25 sn` duraksamalar `8 ms` crossfade ile kesilir (YouTube'da `--en-az-sn 0.65`); `zarf.json`, `kelimeler.json` ve harici `.srt` altyazı üretilir. `kelime_duzelt.py` 5 ms çözünürlüklü ses enerjisi analiziyle kelime zamanlarını iyileştirir; `kesim_denetim.py` jump-cut sonrası ses sürekliliğini denetler.
* **Master Miksaj (`araclar/ses/master_miksaj.py` & `muzik_uret.py`):** Konuşma sesi `-16.0 LUFS` (hedef TP `<= -1.5 dBTP`). Arkaplan müziğinde (`varliklar/arkaplan_muzik.mp3` mevcutsa veya `muzik_uret.py` ile üretilen telifsiz müzikte) `800–3000 Hz` konuşma bandı FFT ile `-5.5 dB` oyulur (`konusma_oyugu`) ve konuşma aktifken `-40.0 LUFS` fısıltı yatağına kısılır.
* **Post-Render Kalite Kontrol Kapısı (`araclar/denetim/video_denetle.py`):** Bitmiş `.mp4` teslim edilmeden önce `video_denetle.py` (`kare_denetle.py`, `goz.py`, `ses_olc.py`, `efekt_profil.py`) çalıştırılarak donuk/kayıp/aykırı kare, EBU R128 ses sağlığı (hedef `<= -1.5 dBTP`, kritik tavan `> -1.0 dBTP`) ve zaman-eksenli pano (`goz_acilis.jpg`) doğrulanır.
* **Kapanış Sahnesi (Outro):** Çalışma alanında `varliklar/kapanis_master.mp4` mevcutsa yatay YouTube videolarının sonuna eklenir; mevcut değilse son sahne HyperFrames editoryal özet ve aksiyon çağrısı olarak tamamlanır.
* **Klasör Düzeni:** Kök dizine geçici dosya bırakılmaz. Proje dosyaları `uretimler/<proje-adi>/` altında, bitmiş teslimatlar `nihai-ciktilar/` altında tutulur.
* **Referans Video Analizi:** Dışarıdan video linki veya dosyası geldiğinde `yt-dlp` ile indirilir, `araclar/referans/sahne_bul.py` ve `html_yap.py` ile sahne/stil analizi çıkarılıp `sahne_ureticisi.py` ve `referanslar/OGRENILEN_STILLER.md` içine kaydedilir.

---

## 3. ZORUNLU V4 STORYBOARD STANDARDI (Değişmez 6 Sütunlu Şablon)

Kullanıcıya sunulan her storyboard (yatay YouTube ve dikey Reels) **her seferinde V4 formatında** olmak zorundadır:
1. **Mevcut Ses Dosyalarına Göre Bölümleme:** `### S02.mp3 · 19.84 sn (0:10 – 0:30) · Sahne Başlığı` ve hemen altında `> **Tam Seslendirme (S02.mp3):** "..."`.
2. **Hızlı Kurgu (4–7 Saniye Klip Kuralı):** Uzun sesler cümle cümle 4–7 saniyelik alt kesimlere (`s02_a1.mp4`, `s02_a2.mp4`) bölünür.
3. **Değişmez 6 Sütunlu Sahne Tablosu:**
   `| Süre (sn) | O Anda Okunan Seslendirme Metni | Tür | Ne Bulacaksınız / İçerik (Görsel / Klip) | Dosya Adı | Ekrandaki Başlık & Alt Vurgu |`
   - **Tür Sütunu:** `🎥` (Stok klip), `🖼️` (Görsel/belge), `🖥️` (Ekran kaydı) veya kutusuz tasarım motoru (`✏️ G1_DEV_YAZI`, `✏️ YIRTIK_KAGIT_KART`, `✏️ ESKIZ_SUTUN_GRAFIK`, `✏️ IKON_INSAN_ORANI`, `✏️ BASAMAK_MERDIVEN`, `✏️ NEDENSELLIK_KOPRUSU`, `✏️ CIZGI_ILLUSTRASYON`).
4. **Toplama Kontrol Listesi:** Storyboard'un sonunda `<proje>/varliklar/` için işaretlenebilir (`- [ ]`) kontrol listesi yer alır.

---

## 4. DİKEY REELS / SHORTS STANDARTLARI (ANA VİDEO MİRASI & KAPAK BRİEF'İ)

* **Format & Güvenli Alan:** `1080x1920` (9:16 @ 30 FPS), **Sıfır Avatar**, üst `180px`, alt `280px`, sağ `140px` boşluk.
* **Ana Video Görsel Dünyası Mirası & Anlamlı Parça Kesimi:** Bir ana YouTube videosundan üretilen Shorts/Reels serisi, ana videodan **kendi başına da anlamlı ve bütünlüklü parçalar** kesilerek/uyarlanarak oluşturulur ve **ana videonun görsel dünyasını (`style-brief.json`) aynen kullanır**. Bağımsız tekil Shorts'larda ise `video-style-director` doğrudan konunun kendi nesnelerinden yeni görsel dünya türetir.
* **Oynatma Listesi Bazlı Seri Kapak Promptları (`youtube-thumbnail-generator`):** Her ana videoya ait Shorts oynatma listesi için, Shorts sekmesinde diğer serilerden anında ayırt edilecek **içeriğe özgü tek bir Seri Kapak Stili (`Series Style Anchor`)** ve hazır görsel üretim promptları `.agents/skills/youtube-thumbnail-generator/SKILL.md` (`9:16` seri modu) ve `referanslar/KAPAK_STIL_HAFIZASI.md` üzerinden üretilir (videonun içine sahte kapak karesi basılmaz).
